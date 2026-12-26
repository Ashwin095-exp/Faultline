import json
import socket
import threading
import time
from contextlib import contextmanager

import httpx
import uvicorn
from opentelemetry.sdk.logs.export import InMemoryLogRecordExporter
from opentelemetry.sdk.metrics.export import InMemoryMetricReader
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, StatusCode

from gateway.main import create_app as gateway_app
from inventory.main import create_app as inventory_app
from orders.main import create_app as orders_app
from payment.main import create_app as payment_app
from telemetry import Telemetry
from test_journey import MemoryInventory, MemoryOrders, MemoryPayments, submit


def wait_for(check, timeout=5):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        result = check()
        if result:
            return result
        time.sleep(0.02)
    raise AssertionError("Telemetry was not emitted before the deadline")


@contextmanager
def serve(app):
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    sock.listen(128)
    address = f"http://127.0.0.1:{sock.getsockname()[1]}"
    server = uvicorn.Server(uvicorn.Config(app, log_level="error", access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError("Test server did not start")
            time.sleep(0.01)
        yield address
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        sock.close()


def test_correlated_service_spans_logs_and_metrics(capsys):
    spans = InMemorySpanExporter()
    logs = InMemoryLogRecordExporter()
    readers = {name: InMemoryMetricReader() for name in ("gateway", "orders", "inventory", "payment")}
    runtime = {
        name: Telemetry(name, span_exporter=spans, metric_reader=reader, log_exporter=logs)
        for name, reader in readers.items()
    }
    inventory, payments, orders = MemoryInventory(), MemoryPayments(), MemoryOrders()
    with serve(inventory_app(inventory, inventory, runtime["inventory"])) as inventory_url, \
            serve(payment_app(payments, runtime["payment"])) as payment_url:
        with httpx.Client(base_url=inventory_url) as inventory_http, \
                httpx.Client(base_url=payment_url) as payment_http, \
                serve(orders_app(orders, inventory_http, payment_http, runtime["orders"])) as orders_url:
            with httpx.Client(base_url=orders_url) as orders_http, \
                    serve(gateway_app(orders_http, runtime["gateway"])) as gateway_url, \
                    httpx.Client(base_url=gateway_url) as gateway:
                assert submit(gateway, "trace", 2).status_code == 200
                def complete_trace():
                    finished = [s for s in spans.get_finished_spans() if s.kind == SpanKind.SERVER]
                    return finished if {s.resource.attributes["service.name"] for s in finished} == set(readers) else None

                server_spans = wait_for(complete_trace)
                assert {s.resource.attributes["service.name"] for s in server_spans} == set(readers)
                assert len({s.context.trace_id for s in server_spans}) == 1
                trace_id = server_spans[0].context.trace_id
                records = logs.get_finished_logs()
                assert len(records) >= 4
                assert all(record.log_record.trace_id == trace_id for record in records)
                assert all(record.log_record.span_id for record in records)

                payments.unavailable = True
                assert submit(gateway, "error").status_code == 503
                wait_for(lambda: any(s.status.status_code == StatusCode.ERROR for s in spans.get_finished_spans()))
                metrics = readers["gateway"].get_metrics_data()
                instruments = {
                    metric.name: metric for resource in metrics.resource_metrics
                    for scope in resource.scope_metrics for metric in scope.metrics
                }
                counts = instruments["faultline.http.server.requests"].data.data_points
                assert sum(point.value for point in counts) == 2
                assert any(point.attributes["http.response.status_code"] == 503 for point in counts)
                durations = instruments["faultline.http.server.duration"].data.data_points
                assert sum(point.count for point in durations) == 2
                assert all(point.sum > 0 for point in durations)
                assert all(set(point.attributes) == {
                    "http.request.method", "http.route", "http.response.status_code"
                } for point in counts)
    events = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert all(event["message"] == "HTTP request completed" for event in events)
    assert all(len(event["trace_id"]) == 32 and len(event["span_id"]) == 16 for event in events)
