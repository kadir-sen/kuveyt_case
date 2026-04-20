# Assumptions

## Product assumptions

- The inventory entity is `solution`, not `model`, because the banking AI lab reuses workflows, agents, automations, OCR pipelines, scorecards, and platform capabilities in addition to ML models.
- The system’s goal is intake and reuse recommendation, not end-to-end delivery workflow orchestration.
- The reject flow should require user-entered missing capability text for explainability and control.

## Technical assumptions

- SQLite is sufficient as the transactional source of truth for a case-study demo.
- Qdrant is the semantic retrieval layer because vector search is central to the product’s value.
- The app must still be runnable without external secrets, so local-compatible embeddings are the default.
- Optional LLM calls may enhance explanations, but they must not be required for core operation.

## Scope assumptions

- No authentication, RBAC, approval chains, or external ticketing integrations are implemented.
- No production-grade migration workflow is added; schema is initialized on startup for demo simplicity.
- Feedback-driven enrichment is explicit and auditable rather than automatic “self-learning.”

## UX assumptions

- Users should be able to see the score breakdown and understand why a solution was recommended.
- The primary path is “reuse first”; new development should be shown only when current inventory coverage is insufficient.
