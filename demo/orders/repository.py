from uuid import UUID, uuid4

import psycopg
from psycopg.types.json import Jsonb

from common import AppError, OrderInput, OrderResult


def canonical_payload(request: OrderInput) -> dict:
    payload = request.model_dump(mode="json")
    payload["lines"] = sorted(payload["lines"], key=lambda line: line["sku"])
    return payload


class OrderRepository:
    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def ready(self) -> bool:
        try:
            with psycopg.connect(self.database_url, connect_timeout=3) as connection:
                connection.execute("SELECT order_id FROM orders.records LIMIT 1")
            return True
        except psycopg.Error:
            return False

    def create(self, key: str, request: OrderInput) -> UUID:
        payload = canonical_payload(request)
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            connection.execute(
                "INSERT INTO orders.records (order_id, idempotency_key, payload, state) "
                "VALUES (%s, %s, %s, 'pending') ON CONFLICT (idempotency_key) DO NOTHING",
                (uuid4(), key, Jsonb(payload)),
            )
            row = connection.execute(
                "SELECT order_id, payload FROM orders.records WHERE idempotency_key = %s", (key,),
            ).fetchone()
            if row[1] != payload:
                raise AppError(409, "IDEMPOTENCY_CONFLICT", "Order payload differs.")
            return row[0]

    def process(self, order_id: UUID, coordinate) -> OrderResult:
        # Serialize retries for this order. Remote operations are idempotent so an
        # interrupted transaction can be resumed by repeating the same request.
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            row = connection.execute(
                "SELECT payload, state, total_cents FROM orders.records WHERE order_id = %s FOR UPDATE",
                (order_id,),
            ).fetchone()
            if not row:
                raise AppError(404, "NOT_FOUND", "Order not found.")
            if row[1] != "pending":
                return OrderResult(order_id=order_id, state=row[1], total_cents=row[2])
            result = coordinate(order_id, OrderInput.model_validate(row[0]))
            connection.execute(
                "UPDATE orders.records SET state = %s, total_cents = %s WHERE order_id = %s",
                (result.state, result.total_cents, order_id),
            )
            return result

    def find(self, order_id: UUID) -> OrderResult:
        with psycopg.connect(self.database_url, connect_timeout=3) as connection:
            row = connection.execute(
                "SELECT state, total_cents FROM orders.records WHERE order_id = %s", (order_id,),
            ).fetchone()
            if not row:
                raise AppError(404, "NOT_FOUND", "Order not found.")
            return OrderResult(order_id=order_id, state=row[0], total_cents=row[1])
