"""OpenTelemetry integration for the local demo services."""
import json
import logging
import os
import sys
import time
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from opentelemetry import trace
from opentelemetry.logs import SeverityNumber
from opentelemetry.exporter.otlp.proto.grpc.log_exporter import OTLPLogExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.psycopg import PsycopgInstrumentor
from opentelemetry.sdk.logs import LoggerProvider
from opentelemetry.sdk.logs.export import BatchLogRecordProcessor, SimpleLogRecordProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, SimpleSpanProcessor


class JsonFormatter(logging.Formatter):
    def __init__(self, service: str, environment: str):
        super().__init__()
        self.service = service
        self.environment = environment

    def format(self, record: logging.LogRecord) -> str:
        context = trace.get_current_span().get_span_context()
        event = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "severity": record.levelname,
            "service_name": self.service,
            "environment": self.environment,
            "message": record.getMessage(),
        }
        if context.is_valid:
            event.update(trace_id=f"{context.trace_id:032x}", span_id=f"{context.span_id:016x}")
        for key in ("operation", "http_status_code", "duration_seconds"):
            if hasattr(record, key):
                event[key] = getattr(record, key)
        return json.dumps(event, separators=(",", ":"))


class Telemetry:
    def __init__(self, service: str, endpoint: str | None = None, *,
                 span_exporter=None, metric_reader=None, log_exporter=None):
        self.service = service
        self.environment = os.getenv("FAULTLINE_ENVIRONMENT", "local-demo")
        resource = Resource.create({
            "service.name": service,
            "service.version": "0.1.0",
            "deployment.environment.name": self.environment,
        })
        self.traces = TracerProvider(resource=resource)
        self.metrics = MeterProvider(
            resource=resource,
            metric_readers=[metric_reader] if metric_reader else (
                [PeriodicExportingMetricReader(OTLPMetricExporter(endpoint=endpoint, insecure=True),
                                               export_interval_millis=5000, export_timeout_millis=3000)]
                if endpoint else []
            ),
        )
        self.logs = LoggerProvider(resource=resource)
        if span_exporter:
            self.traces.add_span_processor(SimpleSpanProcessor(span_exporter))
        elif endpoint:
            self.traces.add_span_processor(BatchSpanProcessor(
                OTLPSpanExporter(endpoint=endpoint, insecure=True, timeout=3),
                max_queue_size=512, max_export_batch_size=128, schedule_delay_millis=1000,
            ))
        if log_exporter:
            self.logs.add_log_record_processor(SimpleLogRecordProcessor(log_exporter))
        elif endpoint:
            self.logs.add_log_record_processor(BatchLogRecordProcessor(
                OTLPLogExporter(endpoint=endpoint, insecure=True, timeout=3),
                max_queue_size=512, max_export_batch_size=128, schedule_delay_millis=1000,
            ))
        self.log = self.logs.get_logger("faultline.demo")
        self.console = logging.Logger("faultline." + service, level=logging.INFO)
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(JsonFormatter(service, self.environment))
        self.console.addHandler(handler)
        meter = self.metrics.get_meter("faultline.demo.http", "0.1.0")
        self.requests = meter.create_counter("faultline.http.server.requests", unit="{request}")
        self.duration = meter.create_histogram("faultline.http.server.duration", unit="s")
        self.active = meter.create_up_down_counter("faultline.http.server.active_requests", unit="{request}")
        self.outcomes = meter.create_counter("faultline.orders.responses", unit="{response}")

    def request_log(self, operation: str, status: int, elapsed: float):
        attributes = {"operation": operation, "http_status_code": status,
                      "duration_seconds": round(elapsed, 6)}
        level = logging.ERROR if status >= 500 else logging.INFO
        record = self.console.makeRecord(self.console.name, level, "", 0,
                                         "HTTP request completed", (), None, extra=attributes)
        body = self.console.handlers[0].formatter.format(record)
        self.console.handle(record)
        self.log.emit(body=body, attributes=attributes,
                      severity_number=SeverityNumber.ERROR if status >= 500 else SeverityNumber.INFO,
                      severity_text="ERROR" if status >= 500 else "INFO")

    def shutdown(self):
        self.traces.shutdown()
        self.metrics.shutdown()
        self.logs.shutdown()


def configure_telemetry(app: FastAPI, service: str, clients=(), telemetry: Telemetry | None = None):
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    explicit = telemetry is not None
    runtime = telemetry or Telemetry(service, endpoint)
    app.state.telemetry = runtime

    @app.middleware("http")
    async def observe(request: Request, call_next):
        if request.url.path in {"/health/live", "/health/ready"}:
            return await call_next(request)
        method = request.method if request.method in {"GET", "POST", "PATCH", "PUT", "DELETE", "HEAD", "OPTIONS"} else "OTHER"
        active_attributes = {"http.request.method": method}
        runtime.active.add(1, active_attributes)
        start = time.monotonic()
        status = 500
        try:
            response = await call_next(request)
            status = response.status_code
            return response
        finally:
            elapsed = time.monotonic() - start
            route = getattr(request.scope.get("route"), "path", "unmatched")
            attributes = {"http.request.method": method, "http.route": route,
                          "http.response.status_code": status}
            runtime.requests.add(1, attributes)
            runtime.duration.record(elapsed, attributes)
            runtime.active.add(-1, active_attributes)
            runtime.request_log(route, status, elapsed)

    if endpoint or explicit:
        for client in clients:
            HTTPXClientInstrumentor.instrument_client(client, tracer_provider=runtime.traces)
        FastAPIInstrumentor.instrument_app(app, tracer_provider=runtime.traces,
                                           meter_provider=runtime.metrics, exclude_spans=["receive", "send"],
                                           excluded_urls="/health/live,/health/ready")
        if endpoint and not PsycopgInstrumentor().is_instrumented_by_opentelemetry:
            PsycopgInstrumentor().instrument(tracer_provider=runtime.traces)
    app.router.on_shutdown.append(runtime.shutdown)
    return runtime
