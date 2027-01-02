"""Bounded read-only access to Tempo's search and trace APIs."""
import asyncio
import os
import time

import httpx

from faultline.graph import build_graph, identifier, ServiceGraph


class TelemetryUnavailable(Exception):
    """Tempo could not supply a usable search result."""


def search_traces(payload: object) -> list:
    """Decode Tempo 2.8.2's SearchResponse, whose empty traces may be omitted."""
    if not isinstance(payload, dict) or not payload or set(payload) - {"traces", "metrics"}:
        raise ValueError("Invalid search response")
    if "metrics" in payload:
        metrics = payload["metrics"]
        fields = {"inspectedTraces", "inspectedBytes", "totalBlocks", "completedJobs",
                  "totalJobs", "totalBlockBytes", "inspectedSpans"}
        if (not isinstance(metrics, dict) or set(metrics) - fields
                or any(not (type(value) is int and value >= 0
                            or isinstance(value, str) and value.isascii() and value.isdigit())
                       for value in metrics.values())):
            raise ValueError("Invalid search metrics")
    traces = payload.get("traces", [])
    if not isinstance(traces, list):
        raise ValueError("Invalid search traces")
    return traces


class TempoTraceSource:
    def __init__(self, base_url: str | None = None):
        self.base_url = (base_url or os.getenv("FAULTLINE_TEMPO_URL", "http://127.0.0.1:3200")).rstrip("/")

    async def graph(self, window_minutes: int, limit: int) -> ServiceGraph:
        end = int(time.time())
        start = end - window_minutes * 60
        warnings = set()
        try:
            async with httpx.AsyncClient(base_url=self.base_url, timeout=8.0) as client:
                response = await client.get("/api/search", params={"start": start, "end": end, "limit": limit})
                response.raise_for_status()
                results = search_traces(response.json())
                if len(results) >= limit:
                    warnings.add("Tempo search reached the trace limit; the graph may be incomplete.")
                ids = []
                for result in results[:limit]:
                    tid = identifier(result.get("traceID"), 16) if isinstance(result, dict) else None
                    if tid and tid not in ids:
                        ids.append(tid)
                    elif not tid:
                        warnings.add("Tempo returned an invalid trace identifier.")
                semaphore = asyncio.Semaphore(8)

                async def fetch(tid):
                    async with semaphore:
                        try:
                            result = await client.get("/api/traces/" + tid, headers={"Accept": "application/json"})
                            result.raise_for_status()
                            return tid, result.json()
                        except (httpx.HTTPError, ValueError):
                            return tid, None

                traces = await asyncio.gather(*(fetch(tid) for tid in ids))
        except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
            raise TelemetryUnavailable from exc
        available = [(tid, data) for tid, data in traces if data is not None]
        if traces and not available:
            raise TelemetryUnavailable
        if len(available) < len(traces):
            warnings.add("Some traces could not be retrieved from Tempo.")
        return build_graph(available, sorted(warnings), start * 1_000_000_000, end * 1_000_000_000)
