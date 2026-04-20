# Architecture

## Overview

The application uses a hybrid storage architecture:

- SQLite for transactional records and audit history
- Qdrant for semantic retrieval over solution profiles

This keeps the system explainable and easy to demo:

- source-of-truth data remains relational and inspectable
- vector retrieval remains focused on semantic nearest-neighbor search
- final decision logic stays visible in backend code

## Backend layers

### API layer

- `solutions`: inventory list/detail/create/update/reindex
- `requests`: request creation, request detail, request examples
- `recommendations`: run and inspect recommendation runs
- `feedback`: accept and reject endpoints
- `gap-analysis`: inspect or trigger second-pass analysis
- `dashboard`: summary metrics

### Service layer

- `PlatformService`: orchestration of request intake, runs, feedback, enrichment, and summaries
- `EmbeddingService`: deterministic local embedding fallback with optional `sentence-transformers`
- `QdrantService`: collection initialization, upsert, and search
- `MatchingEngine`: exact weighted reranking
- `SeedService`: first-run seed loading
- `DataQualityService`: startup enrichment for reference entities, taxonomy fields, tags, and profile history

### Utility layer

- matching profile generation
- request profile generation
- normalization helpers

## Storage responsibilities

### SQLite

Stores:

- solutions
- requests
- recommendation runs
- recommendation candidates
- feedback events
- gap analysis results
- request-solution links

### Qdrant

Stores:

- solution vectors
- minimal payload metadata:
  - `solution_id`
  - `solution_name`
  - `solution_type`
  - `usage_domain_or_department`
  - `department_id`
  - `deployment_type`
  - `regulation_or_data_sensitivity`
  - `output_type`
  - `output_family`
  - `data_source_categories`
  - `infrastructure_requirement_class`
  - `owner_team`
  - `status`
  - `profile_version`

## Request-to-decision flow

### Primary flow

1. User submits a request
2. Backend creates `request_profile_text`
3. Request profile is embedded
4. Qdrant retrieves top-k semantically similar solutions
5. Backend reranks the candidates with weighted deterministic scoring
6. `recommendation_run` and `recommendation_candidates` are stored
7. UI shows ranked candidates and score breakdown

### Accept flow

1. User accepts a recommendation
2. Backend stores a feedback event
3. Backend creates a request-solution link
4. Solution is enriched with the new request/use-case evidence
5. Solution matching profile is regenerated
6. A `solution_profile_versions` record is added when the profile changes
7. Solution vector is reindexed into Qdrant

### Reject flow

1. User rejects the recommendation
2. User enters the missing capability explicitly
3. Backend stores the rejection event
4. Backend creates a second-pass semantic query
5. Qdrant retrieves another candidate set
6. Backend reranks again
7. Gap analysis labels the best next step:
   - reuse existing solution
   - extend existing solution
   - collaborate across solutions
   - create new solution
