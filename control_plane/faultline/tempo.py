"""Bounded read-only access to Tempo's search and trace APIs."""
import asyncio
import os
import time

import httpx

from faultline.graph import build_graph, identifier, ServiceGraph


class TelemetryUnavailable(Exception):
    """Tempo could not supply a usable search result."""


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
                results = response.json()["traces"]
                if not isinstance(results, list):
                    raise ValueError("Invalid search response")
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
