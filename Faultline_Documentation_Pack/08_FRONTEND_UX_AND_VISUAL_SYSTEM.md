# 08 — Frontend UX and Visual System

## 1. Design ambition

Faultline should feel like a premium engineering instrument: precise, calm under pressure, information-rich and trustworthy. It should not look like a generic AI SaaS template.

The visual language should communicate:
- Systems and dependencies.
- Time and causality.
- Evidence and confidence.
- Operational state.
- Controlled experimentation.

The product interface and marketing website are separate design surfaces with shared typography, color tokens and brand assets.

## 2. Reference study — learn, do not copy

### Linear — https://linear.app
Study:
- Dense information without visual clutter.
- Consistent spacing and typography.
- Small, intentional transitions.
- Clear hierarchy between primary and secondary actions.
- Product UI shown as the proof of the product.

Do not copy its exact layout, palette or component composition.

### Stripe — https://stripe.com
Study:
- How complex technical products are explained.
- Clear section storytelling.
- Technical credibility and documentation quality.
- Strong product visuals rather than generic stock imagery.

Do not copy its gradient identity or page structure.

### Grafana — https://grafana.com
Study:
- Observability information architecture.
- How metrics, logs and traces are represented.
- Dashboard density and query context.
- Clear distinction between visualization and source data.

### incident.io — https://incident.io
Study:
- Incident lifecycle and collaboration workflows.
- Incident status, ownership and timeline clarity.
- How operational actions are presented under pressure.

### Vercel — https://vercel.com
Study:
- Developer-oriented documentation and product navigation.
- Clean technical storytelling.
- Clear hierarchy for complex platform capabilities.

Reference sites are inspiration for design decisions, not source code or pixel-level templates.

## 3. Brand direction

Proposed direction:
- Dark-first engineering workspace.
- Deep graphite/near-black base rather than pure black everywhere.
- Neutral surfaces with carefully controlled contrast.
- One primary accent (electric cyan, cool violet or a similarly restrained hue; decide after a visual exploration).
- Semantic colors for success, warning, critical and unknown states.
- Monospaced type only for identifiers, timestamps, code and telemetry values.
- Strong readable sans-serif for interface text.
- Avoid excessive gradients, glowing borders, glassmorphism and decorative blobs.

The visual identity must remain legible and professional, not resemble a gaming dashboard.

## 4. Information architecture

Primary application navigation:
1. Overview
2. Incidents
3. Services / Topology
4. Experiments
5. Evaluations
6. Settings / Integrations

Suggested overview:
- Environment health summary.
- Active incidents.
- Service health and dependency changes.
- Recent deployments/changes.
- Recent experiment outcomes.
- Telemetry freshness.
- Clear action to open an incident or run a safe demo scenario.

Incident workspace:
- Header: title, severity, status, start time, affected services.
- Main timeline: symptoms, changes, alerts and experiment events.
- Service topology: affected path highlighted.
- Candidate causes: ranked, evidence-backed and uncertainty-labelled.
- Evidence drawer: trace/log/metric source, timestamp and context.
- Investigation notes and state transitions.

Experiment workspace:
- Scenario catalogue.
- Target and scope.
- Parameter constraints.
- Impact warning.
- Explicit confirmation.
- Live status, countdown and stop control.
- Outcome and cleanup report.

Evaluation workspace:
- Suite and version.
- Run history.
- Detection latency.
- Root-cause ranking metrics.
- False positives and inconclusive cases.
- Per-scenario detail and ground-truth comparison.

## 5. Signature interaction moments

These are intended product moments, not decorative animation requirements.

### A. Live topology activation
When telemetry begins arriving, services appear with subtle staged transitions; observed edges draw between nodes. A newly observed dependency should animate once and then settle.

### B. Incident emergence
A new incident enters the timeline with a restrained state transition. Affected nodes highlight and the impact path becomes visible. Do not flash or pulse continuously.

### C. Evidence reveal
Selecting a candidate cause opens an evidence panel. Supporting and contradicting evidence should be visually distinct and individually inspectable.

### D. Experiment lifecycle
A controlled experiment has a clear sequence: validated → awaiting confirmation → running → stopping/cleanup → completed/failed. Use motion to make state transitions understandable.

### E. Investigation progression
A candidate can move from unreviewed to accepted/rejected by a human. Preserve who changed it and when.

## 6. Motion principles

- Motion communicates state, hierarchy, spatial relationships or feedback.
- Prefer short, purposeful transitions; tune duration after usability testing.
- Avoid animation that delays access to information.
- Do not animate every card on every render.
- Respect `prefers-reduced-motion`.
- Provide non-motion equivalents for state changes.
- Avoid flashing, rapid pulsing and parallax that harms readability.
- Use layout transitions carefully to avoid disorienting users.
- Keep charts stable; animate only meaningful updates.
- Do not animate critical status changes in a way that obscures the final state.

## 7. Component system

Build reusable components with explicit variants:
- App shell and navigation.
- Page header.
- Status badge.
- Metric summary.
- Service node and dependency edge.
- Incident row and incident header.
- Timeline event.
- Evidence item.
- Candidate cause card.
- Confidence/uncertainty indicator.
- Empty/loading/error/stale state.
- Confirmation dialog.
- Experiment progress and stop control.
- Data table and pagination.
- Chart container with accessible summary.

Avoid building one giant page component. Define component ownership and props clearly.

## 8. UI state requirements

Every data-driven component must handle:
- Initial loading.
- Empty result.
- Partial result.
- Stale result.
- Refreshing.
- Error.
- Permission denied.
- Not configured.
- Backend unavailable.

Never display zero when the real value is unknown. Never display green/healthy merely because data failed to load.

## 9. Accessibility and responsive behaviour

- Semantic HTML and accessible names.
- Keyboard-accessible navigation and dialogs.
- Visible focus indicators.
- Proper chart summaries or tabular alternatives.
- Color is never the only status indicator.
- Respect reduced motion.
- Support common laptop widths first, then tablet/mobile layouts.
- Critical actions remain usable on narrow screens.
- Test zoom and text scaling.

## 10. Marketing website

The public site should answer:
1. What is Faultline?
2. Who is it for?
3. What problem does it solve?
4. How does its investigation workflow work?
5. What does the actual product look like?
6. How is it different from a generic observability dashboard?
7. What can a visitor try or inspect?

Use real product UI and a short interactive demo when available. Do not invent customer logos, testimonials, benchmark numbers or enterprise claims.
