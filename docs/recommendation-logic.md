# Recommendation logic

## Profile generation

### Solution matching profile

The backend synthesizes `matching_profile_text` from:

- what the solution is
- what problem it solves
- which department/domain uses it
- which data it consumes
- which data source categories it falls into
- what output it produces
- which output family it belongs to
- deployment type
- sensitivity/regulation suitability
- infrastructure fit class
- active use cases
- historical requests served
- technical stack and external services

The profile is deterministic and reproducible. It is generated from structured source fields rather than ad hoc free-text prompts, which makes the Qdrant indexing layer easier to trust and explain.

### Request profile

The backend synthesizes `request_profile_text` from:

- request title
- request description
- department/domain
- expected output
- expected output family
- input data sources
- input data source categories
- deployment preference
- sensitivity requirement
- business objective
- known similar solution
- optional missing capability text

## Two-step ranking pipeline

### Step 1: semantic retrieval

- Embed `request_profile_text`
- Search Qdrant for top-k solution vectors
- Retrieve semantic nearest neighbors

### Step 2: weighted reranking

Exact weights:

- `semantic_similarity`: 55%
- `output_compatibility`: 10%
- `data_source_overlap`: 10%
- `deployment_fit`: 10%
- `sensitivity_fit`: 10%
- `department_fit`: 5%

Formula:

```text
final_score =
  (semantic_similarity * 0.55) +
  (output_compatibility * 0.10) +
  (data_source_overlap * 0.10) +
  (deployment_fit * 0.10) +
  (sensitivity_fit * 0.10) +
  (department_fit * 0.05)
```

## Deterministic compatibility helpers

### `semantic_similarity`

- Derived from vector similarity returned by Qdrant
- Normalized to `0..1`

### `output_compatibility`

- exact match: `1.0`
- near string or family match: partial
- unrelated: `0.0`

### `data_source_overlap`

- overlap of request and solution data sources
- direct match gets full credit
- token-level partial overlap gets partial credit

### `deployment_fit`

- exact match: `1.0`
- hybrid compatibility: partial
- incompatible: `0.0`

### `sensitivity_fit`

- equal or stricter solution capability: `1.0`
- one level weaker: partial
- weaker than that: `0.0`

### `department_fit`

- same domain: `1.0`
- related domain: partial
- unrelated: `0.0`

## Decision hints

The backend maps score posture to a user-facing hint:

- strong direct fit: `reuse_existing_solution`
- good but incomplete fit: `extend_existing_solution`
- adjacent or complementary fit: `collaborate_across_solutions`
- weak coverage: `create_new_solution`

## Reject flow

The reject flow requires the user to enter missing capability text explicitly. That text becomes part of the second-pass query and is stored in both the feedback event and the gap-analysis record.

## History storage

The recommendation layer stores enough detail to reconstruct and present prior decisions:

- `recommendation_runs` stores the query context and scoring version
- `recommendation_candidates` stores full component-level score breakdown
- `feedback_events` stores accept/reject decisions and explicit rejection reasons
- `request_solution_links` stores accepted and complementary solution relations
- `gap_analysis_results` stores the second-pass decision posture
