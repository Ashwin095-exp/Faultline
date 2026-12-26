from uuid import UUID, uuid4

import httpx
import pytest
from fastapi.testclient import TestClient

from common import (
    AppError, OrderInput, OrderResult, PaymentInput, PaymentResult,
    ReservationInput, ReservationResult,
)
from gateway.main import create_app as gateway_app
from inventory.main import create_app as inventory_app
from inventory.repository import InventoryItem
from orders.main import create_app as orders_app
from orders.repository import canonical_payload
from payment.main import create_app as payment_app


class MemoryInventory:
    def __init__(self):
        self.stock = {"DEMO-001": 5}
        self.reservations = {}

    def find(self, sku):
        return InventoryItem(sku, "Notebook", self.stock[sku]) if sku in self.stock else None

    def ready(self):
        return True

    def reserve(self, request: ReservationInput):
        lines = sorted((line.model_dump() for line in request.lines), key=lambda x: x["sku"])
        if request.order_id in self.reservations:
            previous, result = self.reservations[request.order_id]
            if previous != lines:
                raise AppError(409, "IDEMPOTENCY_CONFLICT", "Different lines.")
            return result
        if any(self.stock.get(line["sku"], 0) < line["quantity"] for line in lines):
            raise AppError(409, "INSUFFICIENT_INVENTORY", "Insufficient inventory.")
        for line in lines:
            self.stock[line["sku"]] -= line["quantity"]
        result = ReservationResult(order_id=request.order_id, state="reserved",
                                   total_cents=sum(line["quantity"] * 1200 for line in lines))
        self.reservations[request.order_id] = (lines, result)
        return result

    def transition(self, order_id, state):
        lines, result = self.reservations[order_id]
        if result.state != state:
            if result.state != "reserved":
                raise AppError(409, "STATE_CONFLICT", "Already ended.")
            if state == "released":
                for line in lines:
                    self.stock[line["sku"]] += line["quantity"]
            result = result.model_copy(update={"state": state})
            self.reservations[order_id] = (lines, result)
        return result


class MemoryPayments:
    def __init__(self):
        self.records = {}
        self.unavailable = False

    def ready(self):
        return not self.unavailable

    def pay(self, request: PaymentInput):
        if self.unavailable:
            raise AppError(503, "SERVICE_UNAVAILABLE", "Unavailable.")
        if request.order_id in self.records and self.records[request.order_id] != request:
            raise AppError(409, "IDEMPOTENCY_CONFLICT", "Different payment.")
        self.records[request.order_id] = request
        return PaymentResult(order_id=request.order_id, state=request.method)


class MemoryOrders:
    def __init__(self):
        self.keys = {}
        self.records = {}

    def ready(self):
        return True

    def create(self, key, request):
        if key in self.keys:
            identifier, payload = self.keys[key]
            if payload != canonical_payload(request):
                raise AppError(409, "IDEMPOTENCY_CONFLICT", "Different order.")
            return identifier
        identifier = uuid4()
        self.keys[key] = identifier, canonical_payload(request)
        return identifier

    def process(self, identifier, coordinate):
        if identifier not in self.records:
            payload = next(payload for key, payload in self.keys.values() if key == identifier)
            self.records[identifier] = coordinate(identifier, OrderInput.model_validate(payload))
        return self.records[identifier]

    def find(self, identifier):
        return self.records[identifier]


@pytest.fixture
def journey():
    inventory, payments, orders = MemoryInventory(), MemoryPayments(), MemoryOrders()
    with TestClient(inventory_app(inventory, inventory)) as inventory_http, \
            TestClient(payment_app(payments)) as payment_http:
        with TestClient(orders_app(orders, inventory_http, payment_http)) as order_http:
            with TestClient(gateway_app(order_http)) as gateway:
                yield gateway, inventory, payments, orders


def submit(client, key, quantity=1, method="approved", **headers):
    return client.post("/api/v1/orders",
                       headers={"Idempotency-Key": key, **headers},
                       json={"lines": [{"sku": "DEMO-001", "quantity": quantity}],
                             "payment_method": method})


def test_success_duplicate_and_request_id(journey):
    gateway, inventory, payments, orders = journey
    identifier = str(uuid4())
    first = submit(gateway, "one", 2, **{"X-Request-ID": identifier})
    assert first.status_code == 200
    assert first.headers["X-Request-ID"] == identifier
    assert first.json()["state"] == "completed"
    assert first.json()["total_cents"] == 2400
    assert submit(gateway, "one", 2).json() == first.json()
    assert submit(gateway, "one", 3).status_code == 409
    assert gateway.get("/api/v1/orders/" + first.json()["order_id"]).json() == first.json()
    assert inventory.stock["DEMO-001"] == 3
    assert len(payments.records) == 1


def test_insufficient_inventory(journey):
    gateway, inventory, payments, orders = journey
    response = submit(gateway, "too-many", 6)
    assert response.json()["state"] == "insufficient_inventory"
    assert inventory.stock["DEMO-001"] == 5
    assert not payments.records


def test_payment_decline_releases_stock(journey):
    gateway, inventory, payments, orders = journey
    response = submit(gateway, "declined", 2, "declined")
    assert response.json()["state"] == "payment_declined"
    assert submit(gateway, "declined", 2, "declined").json() == response.json()
    assert inventory.stock["DEMO-001"] == 5
    assert len(payments.records) == 1


def test_unavailable_payment_can_resume(journey):
    gateway, inventory, payments, orders = journey
    payments.unavailable = True
    assert gateway.get("/health/ready").status_code == 503
    assert submit(gateway, "retry", 2).status_code == 503
    assert inventory.stock["DEMO-001"] == 3
    payments.unavailable = False
    assert submit(gateway, "retry", 2).json()["state"] == "completed"
    assert inventory.stock["DEMO-001"] == 3
    assert len(payments.records) == 1


def test_lost_payment_response_can_resume():
    inventory, payments, orders = MemoryInventory(), MemoryPayments(), MemoryOrders()
    with TestClient(inventory_app(inventory, inventory)) as inventory_http, \
            TestClient(payment_app(payments)) as payment_http:
        class LostResponse:
            lost = False

            def request(self, *args, **kwargs):
                response = payment_http.request(*args, **kwargs)
                if not self.lost:
                    self.lost = True
                    raise httpx.ReadTimeout("Response lost")
                return response

        with TestClient(orders_app(orders, inventory_http, LostResponse())) as order_http:
            with TestClient(gateway_app(order_http)) as gateway:
                assert submit(gateway, "lost", 2).status_code == 503
                assert len(payments.records) == 1
                assert submit(gateway, "lost", 2).json()["state"] == "completed"
                assert len(payments.records) == 1
                assert inventory.stock["DEMO-001"] == 3


def test_gateway_reports_unavailable_order_service():
    def unavailable(request):
        raise httpx.ConnectError("Unavailable", request=request)

    with httpx.Client(transport=httpx.MockTransport(unavailable), base_url="http://orders") as orders:
        with TestClient(gateway_app(orders)) as gateway:
            assert gateway.get("/health/live").status_code == 200
            assert gateway.get("/health/ready").status_code == 503
            response = submit(gateway, "unavailable")
            assert response.status_code == 503
            assert response.json()["error"]["code"] == "SERVICE_UNAVAILABLE"


def test_inventory_unavailable_does_not_create_payment():
    inventory, payments, orders = MemoryInventory(), MemoryPayments(), MemoryOrders()

    def unavailable(request):
        raise httpx.ConnectError("Unavailable", request=request)

    with httpx.Client(transport=httpx.MockTransport(unavailable), base_url="http://inventory") as inventory_http:
        with TestClient(payment_app(payments)) as payment_http:
            with TestClient(orders_app(orders, inventory_http, payment_http)) as order_http:
                with TestClient(gateway_app(order_http)) as gateway:
                    assert submit(gateway, "unavailable").status_code == 503
                    assert not payments.records
                    assert inventory.stock["DEMO-001"] == 5
