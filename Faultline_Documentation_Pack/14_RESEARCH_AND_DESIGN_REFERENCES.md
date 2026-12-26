# 14 — Research and Design References

This document records reference material used to shape Faultline. External products are references for patterns and workflows, not templates to copy.

## 1. Product and design references

### Linear
https://linear.app

Study:
- Product-led storytelling.
- Information hierarchy.
- Dense but calm application UI.
- Intentional micro-interactions and motion.
- Consistency between marketing site and product.

### Stripe
https://stripe.com

Study:
- Explaining complex infrastructure.
- Technical documentation as part of product experience.
- Strong product visuals and clear information architecture.
- Trust-building through precise language.

### Grafana
https://grafana.com

Study:
- Observability concepts and dashboard conventions.
- Metrics, logs and traces workflows.
- Query context and visualization states.

### incident.io
https://incident.io

Study:
- Incident lifecycle.
- Timeline, ownership and collaboration.
- Operational workflow design.

### Vercel
https://vercel.com

Study:
- Developer-focused product navigation.
- Documentation and technical storytelling.
- Clear product taxonomy.

## 2. Engineering and security references

### OpenTelemetry — What is OpenTelemetry?
https://opentelemetry.io/docs/what-is-opentelemetry/

Use for:
- Understanding the role of instrumentation, collection and export.
- Keeping telemetry vendor-neutral.
- Avoiding the misconception that OpenTelemetry itself is a telemetry backend.

### OpenTelemetry architecture
https://opentelemetry.io/docs/collector/architecture/

Use for:
- Collector pipelines and component roles.
- Receivers, processors and exporters.

### OWASP Application Security Verification Standard
https://owasp.org/www-project-application-security-verification-standard/

Use for:
- Testable application security requirements.
- Authentication, access control, validation, session and API controls.

### OWASP Secure by Design
https://owasp.org/www-project-secure-by-design-framework/

Use for:
- Least privilege.
- Defense in depth.
- Secure defaults.
- Trust boundaries and architecture-level controls.

### NIST Secure Software Development Framework
https://csrc.nist.gov/Projects/ssdf

Use for:
- Integrating secure practices across the development lifecycle.
- Protecting software and responding to vulnerabilities.

### OWASP Web Security Testing Guide
https://owasp.org/www-project-web-security-testing-guide/

Use for:
- Security testing methodology and test coverage.

## 3. Reliability and chaos engineering references

### Gremlin — Chaos Engineering
https://www.gremlin.com/chaos-engineering/

Use for:
- Hypothesis-driven experiments.
- Limiting blast radius.
- Observing system behaviour.
- Repeating experiments safely.

### OpenTelemetry Demo
https://github.com/open-telemetry/opentelemetry-demo

Potential reference for:
- A multi-service application that emits telemetry.
- Service interactions and instrumentation patterns.

Before reusing any code or assets, inspect the repository's current license, version, dependencies and suitability. Do not assume code reuse is permitted solely because a repository is public.

## 4. Design implementation guidance

Do not copy:
- Exact page layouts.
- Brand marks or logos.
- Proprietary illustrations.
- Product screenshots presented as Faultline.
- Exact color palettes or typography combinations.

Instead extract design principles and create original:
- Brand identity.
- Service topology visualization.
- Incident timeline.
- Evidence inspection experience.
- Experiment lifecycle interaction.
- Evaluation report presentation.

## 5. Research hygiene

- Prefer official documentation for technical behaviour and security requirements.
- Record access date and version when selecting a dependency or standard.
- Recheck docs before implementation because APIs and versions change.
- Separate observed product behaviour from design interpretation.
- Validate licensing before reusing code, fonts, icons, screenshots or illustrations.
