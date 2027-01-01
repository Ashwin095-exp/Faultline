"""Faultline's modular control-plane API."""
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query

from faultline.graph import ImpactResult, ServiceGraph, upstream_impact
from faultline.tempo import TempoTraceSource, TelemetryUnavailable


def create_app(trace_source=None) -> FastAPI:
    app = FastAPI(title="Faultline control plane", version="0.1.0")
    source = trace_source if trace_source is not None else TempoTraceSource()

    @app.get("/health/live")
    async def live():
        return {"status": "ok"}

    @app.get("/api/v1/service-graph", response_model=ServiceGraph)
    async def service_graph(
        window_minutes: Annotated[int, Query(ge=1, le=1440)] = 60,
        limit: Annotated[int, Query(ge=1, le=100)] = 50,
    ):
        try:
            return await source.graph(window_minutes, limit)
        except TelemetryUnavailable:
            raise HTTPException(status_code=503, detail="Tempo telemetry is unavailable") from None

    @app.get("/api/v1/service-graph/impact", response_model=ImpactResult)
    async def impact(
        service: Annotated[str, Query(min_length=1, max_length=200)],
        window_minutes: Annotated[int, Query(ge=1, le=1440)] = 60,
        limit: Annotated[int, Query(ge=1, le=100)] = 50,
    ):
        try:
            graph = await source.graph(window_minutes, limit)
        except TelemetryUnavailable:
            raise HTTPException(status_code=503, detail="Tempo telemetry is unavailable") from None
        result = upstream_impact(graph, service)
        if result is None:
            raise HTTPException(status_code=404, detail="Service not observed in this window")
        return result

    return app


app = create_app()
