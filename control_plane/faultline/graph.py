"""Build a deterministic service graph from direct trace evidence."""
import base64
import binascii
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import networkx as nx
from pydantic import BaseModel


class Position(BaseModel):
    x: int
    y: int


class GraphNode(BaseModel):
    id: str
    data: dict[str, str]
    position: Position


class GraphEdge(BaseModel):
    id: str
    source: str
    target: str
    observation_count: int
    operations: list[str]
    trace_ids: list[str]
    first_observed: datetime
    last_observed: datetime
    evidence: str = "observed"


class ServiceGraph(BaseModel):
    nodes: list[GraphNode]
    edges: list[GraphEdge]
    state: str
    warnings: list[str]
    window_start: datetime | None = None
    window_end: datetime | None = None


class ImpactResult(BaseModel):
    service: str
    upstream_services: list[str]
    state: str
    warnings: list[str]


@dataclass(frozen=True)
class Span:
    id: str
    parent: str | None
    service: str
    operation: str
    kind: object
    start_ns: int


def identifier(value: object, size: int) -> str | None:
    if not isinstance(value, str):
        return None
    try:
        raw = bytes.fromhex(value) if len(value) == size * 2 else base64.b64decode(value, validate=True)
    except (ValueError, binascii.Error):
        return None
    return raw.hex() if len(raw) == size and any(raw) else None


def normalize_trace(trace_id: str, payload: object) -> tuple[list[Span], bool]:
    """Accept Tempo's OTLP JSON and flag malformed or incomplete records."""
    if not isinstance(payload, dict):
        return [], True
    batches = payload.get("batches", payload.get("resourceSpans"))
    if not isinstance(batches, list):
        return [], True
    spans = []
    incomplete = False
    for batch in batches:
        if not isinstance(batch, dict):
            incomplete = True
            continue
        resource = batch.get("resource") or {}
        attrs = resource.get("attributes", []) if isinstance(resource, dict) else []
        service = next((a.get("value", {}).get("stringValue") for a in attrs
                        if isinstance(a, dict) and a.get("key") == "service.name"
                        and isinstance(a.get("value"), dict)), None) if isinstance(attrs, list) else None
        scopes = batch.get("scopeSpans", batch.get("instrumentationLibrarySpans", []))
        if not isinstance(service, str) or not service or not isinstance(scopes, list):
            incomplete = True
            continue
        for scope in scopes:
            items = scope.get("spans", []) if isinstance(scope, dict) else None
            if not isinstance(items, list):
                incomplete = True
                continue
            for item in items:
                if not isinstance(item, dict):
                    incomplete = True
                    continue
                sid = identifier(item.get("spanId"), 8)
                parent_raw = item.get("parentSpanId")
                parent = identifier(parent_raw, 8) if parent_raw else None
                tid = identifier(item.get("traceId"), 16) if item.get("traceId") else trace_id
                try:
                    start = int(item["startTimeUnixNano"])
                except (KeyError, ValueError, TypeError):
                    start = 0
                if not sid or tid != trace_id or not 0 < start < 253402300799000000000 or (parent_raw and not parent):
                    incomplete = True
                    continue
                name = item.get("name")
                spans.append(Span(sid, parent, service, name if isinstance(name, str) else "", item.get("kind"), start))
    return spans, incomplete


def timestamp(ns: int) -> datetime:
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(microseconds=ns // 1000)


def build_graph(traces: list[tuple[str, object]], warnings: list[str] | None = None,
                start_ns: int | None = None, end_ns: int | None = None) -> ServiceGraph:
    graph = nx.DiGraph()
    issues = set(warnings or [])
    seen_traces = set()
    for trace_id, payload in traces:
        if trace_id in seen_traces:
            continue
        seen_traces.add(trace_id)
        spans, incomplete = normalize_trace(trace_id, payload)
        if incomplete:
            issues.add("Some trace spans were malformed or incomplete.")
        by_id = {}
        ambiguous = set()
        for span in spans:
            if span.id in by_id and by_id[span.id] != span:
                ambiguous.add(span.id)
            else:
                by_id[span.id] = span
        for sid in ambiguous:
            by_id.pop(sid, None)
        if ambiguous:
            issues.add("Conflicting span identifiers were omitted.")
        for span in by_id.values():
            if (start_ns is not None and span.start_ns < start_ns) or (end_ns is not None and span.start_ns > end_ns):
                continue
            graph.add_node(span.service)
            if span.kind not in (2, "SPAN_KIND_SERVER", "SERVER") or not span.parent:
                continue
            parent = by_id.get(span.parent)
            if parent is None:
                issues.add("Some server spans have missing parents.")
                continue
            if parent.service == span.service:
                continue
            # The parent may predate the window while the child is in it.
            graph.add_node(parent.service)
            if not graph.has_edge(parent.service, span.service):
                graph.add_edge(parent.service, span.service, observations=0, operations=set(),
                               traces=set(), first=span.start_ns, last=span.start_ns)
            edge = graph[parent.service][span.service]
            edge["observations"] += 1
            edge["operations"].add(span.operation)
            edge["traces"].add(trace_id)
            edge["first"] = min(edge["first"], span.start_ns)
            edge["last"] = max(edge["last"], span.start_ns)
    nodes = [GraphNode(id=n, data={"label": n}, position=Position(x=0, y=i * 100))
             for i, n in enumerate(sorted(graph.nodes))]
    edges = []
    for source, target, data in sorted(graph.edges(data=True)):
        edges.append(GraphEdge(id=f"{len(source)}:{source}{target}", source=source, target=target,
                               observation_count=data["observations"], operations=sorted(data["operations"] - {""}),
                               trace_ids=sorted(data["traces"]), first_observed=timestamp(data["first"]),
                               last_observed=timestamp(data["last"])))
    return ServiceGraph(nodes=nodes, edges=edges, state="partial" if issues else "observed" if nodes else "empty",
                        warnings=sorted(issues), window_start=timestamp(start_ns) if start_ns is not None else None,
                        window_end=timestamp(end_ns) if end_ns is not None else None)


def upstream_impact(graph: ServiceGraph, service: str) -> ImpactResult | None:
    """Return services that can reach the selected service through observed edges."""
    dependencies = nx.DiGraph()
    dependencies.add_nodes_from(node.id for node in graph.nodes)
    dependencies.add_edges_from((edge.source, edge.target) for edge in graph.edges)
    if service not in dependencies:
        return None
    return ImpactResult(service=service, upstream_services=sorted(nx.ancestors(dependencies, service)),
                        state=graph.state, warnings=graph.warnings)
