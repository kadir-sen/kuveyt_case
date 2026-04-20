# AI Solution Intake, Reuse, and Extension Recommendation Platform

This repository contains a Dockerized case-study demo for a banking AI lab. The product is intentionally broader than a model finder: it treats an organizational `solution` as the reusable unit, whether that solution is an LLM app, RAG system, OCR pipeline, workflow, n8n automation, scorecard, classifier, analytics asset, or internal AI platform capability.

## Problem framing

AI labs often receive requests that sound new but are actually close to something that already exists. The real intake question is not just “what model should we use?” It is:

- do we already have a reusable solution,
- can an existing solution be extended,
- is another solution complementary,
- should two teams collaborate,
- or is this truly a new development candidate.

This project implements that decision flow explicitly and transparently.

## What the application does

- Stores a rich inventory of AI and analytics solutions
- Accepts new solution requests from business or technical users
- Generates a normalized request profile
- Runs first-pass semantic retrieval over solution profiles
- Applies deterministic weighted reranking with score explainability
- Lets the user accept the best match
- If rejected, requires the user to enter the missing capability explicitly
- Runs a second-pass search using that missing capability
- Recommends one of:
  - reuse existing solution
  - extend existing solution
  - collaborate across teams/solutions
  - create a new solution

## Why “solution” instead of “model”

The inventory is intentionally broader than pure ML models. Seeded examples include:

- on-prem LLM deployment kit
- RAG assistant
- OCR extraction pipeline
- fraud scorecard
- customer segmentation analytics
- support ticket classifier
- n8n reporting automation
- coding assistant setup
- compliance reviewer
- summarization assistant
- agentic workflow assistant

That framing is closer to how a banking AI lab really operates.

## Architecture

### SQLite = transactional source of truth

SQLite stores:

- solutions
- requests
- recommendation runs
- recommendation candidates
- feedback events
- gap analysis results
- request-solution links
- departments
- teams
- solution tags
- solution profile versions

The current seeded database is not empty. In this workspace it contains 25 solution cards plus historically accepted requests, and the startup enrichment layer derives additional retrieval-ready references such as departments, teams, tags, and profile-version records.

### Qdrant = vector retrieval layer

Qdrant stores:

- solution embeddings
- minimal payload metadata for retrieval

The backend generates a `matching_profile_text` for each solution and a `request_profile_text` for each request. Solution vectors are indexed into Qdrant. Retrieval returns the semantic candidate set. Final ranking still happens in the backend with deterministic weights.

## Database design

The database is deliberately split into three information layers:

- semantic fields, which feed deterministic profile generation and vector indexing
- structured reranking fields, which remain queryable for weighted scoring
- audit fields, which store recommendation history, accept/reject events, and profile evolution

Key retrieval-ready additions in the strengthened schema:

- `output_family`
- `data_source_categories`
- `infrastructure_requirement_class`
- `department_id`
- `owner_team_id`
- `served_request_count`
- `feedback_event_count`
- `reindex_needed`
- `profile_version`

The app also stores `solution_profile_versions` so a solution’s profile text can be regenerated, compared, and defended during a case-study walkthrough.

### Local-compatible embedding strategy

The demo does not require secrets to run. It ships with a deterministic local embedding fallback based on hashed text vectors. If `sentence-transformers` is installed separately, the embedding abstraction can use it, but the core demo remains runnable without it.

## Matching and reranking

The ranking pipeline has two steps:

1. Semantic retrieval from Qdrant
2. Structured reranking with explicit weights

Final score formula:

```text
final_score =
  (semantic_similarity * 0.55) +
  (output_compatibility * 0.10) +
  (data_source_overlap * 0.10) +
  (deployment_fit * 0.10) +
  (sensitivity_fit * 0.10) +
  (department_fit * 0.05)
```

All component scores are normalized between `0` and `1`, and the full breakdown is stored per recommendation candidate so the UI can explain why a solution matched.

## Reject flow

The reject path is intentionally explicit:

1. User rejects the primary recommendation
2. User writes the missing capability
3. System stores the rejection event
4. System creates a missing-capability profile
5. System runs a second-pass semantic retrieval
6. System determines whether to reuse, extend, collaborate, or build new

This keeps the reasoning auditable and avoids opaque “AI magic.”

## Repository structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
├── data/
├── docker-compose.yml
└── .env.example
```

## Environment variables

Copy `.env.example` to `.env` when needed.

| Variable | Purpose |
| --- | --- |
| `APP_ENV` | Environment label |
| `API_HOST` | Backend host |
| `API_PORT` | Backend port |
| `DATABASE_URL` | SQLite connection string |
| `QDRANT_URL` | Qdrant endpoint |
| `QDRANT_COLLECTION_NAME` | Solution vector collection name |
| `EMBEDDING_MODEL_NAME` | Optional embedding model name |
| `LLM_PROVIDER` | Optional explanation provider |
| `LLM_BASE_URL` | Optional explanation endpoint |
| `LLM_API_KEY` | Optional explanation API key |
| `LLM_MODEL_NAME` | Optional explanation model |
| `FRONTEND_API_BASE_URL` | Frontend API base URL for non-proxied setups |
| `CORS_ALLOWED_ORIGINS` | Allowed browser origins |

## Docker run

```bash
docker compose up --build
```

Services:

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- Qdrant: `http://localhost:6333`
- OpenAPI docs: `http://localhost:8000/docs`

Docker compose brings up:

- `backend`
- `frontend`
- `qdrant`

SQLite is stored in a named Docker volume, while Qdrant has its own persistent storage volume.

## Local verification completed

Validated in this workspace:

- `pytest backend/tests -q`
- `python3 -m compileall backend/app`
- `npm run build` in `frontend/`
- `python backend/scripts/regenerate_profiles.py`
- `python backend/scripts/inspect_db.py`

## What is implemented

- Rich solution inventory with 20+ seeded solution cards
- Hybrid SQLite + Qdrant-ready architecture
- Matching profile generation for solutions
- Request profile generation for intake requests
- Recommendation runs and per-candidate score breakdown
- First-pass semantic retrieval + deterministic weighted reranking
- Accept flow with inventory enrichment and reindexing
- Reject flow with explicit missing capability and second-pass search
- Dashboard, inventory view, request form, result view, and gap-analysis UI
- Dockerized backend, frontend, and Qdrant setup

## Current tradeoffs

- SQLite is appropriate for a case study, not for multi-user production scale
- No auth, RBAC, or workflow approvals are implemented
- Qdrant gracefully falls back to an in-memory vector store if unavailable outside Docker, so local tests remain stable
- The local embedding fallback is deterministic and demo-friendly, but it is not meant to outperform a tuned production embedding stack

## Future work

- Alembic migrations
- Auth and reviewer roles
- Ticketing and team-collaboration integrations
- Better taxonomy normalization for data sources and outputs
- Offline relevance evaluation set
- Richer collaboration graphs and solution-profile versioning

## Documentation

- [Assumptions](docs/assumptions.md)
- [Architecture](docs/architecture.md)
- [Data model](docs/data-model.md)
- [Recommendation logic](docs/recommendation-logic.md)
- [Seed data](docs/seed-data.md)
- [Demo scenarios](docs/demo-scenarios.md)
