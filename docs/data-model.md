# Data model

## Design goals

The schema is designed to support both:

- transactional intake and feedback workflows in SQLite
- retrieval-ready profile generation and Qdrant indexing

To keep the case study readable without over-normalizing everything, narrative descriptions remain on the core records while reusable reference concepts are normalized where they improve consistency.

## Information layers

### Semantic fields

These fields feed deterministic `matching_profile_text` and `request_profile_text` generation:

- solution name and solution type
- business problem solved
- department/domain
- input data sources and derived data source categories
- output type and derived output family
- active use cases and historical requests served
- technical stack and external service summaries
- created-for request summary

### Structured reranking fields

These stay explicit and queryable for deterministic scoring:

- `solution_type`
- `usage_domain_or_department`
- `output_type`
- `output_family`
- `data_source_categories`
- `deployment_type`
- `regulation_or_data_sensitivity`
- `infrastructure_requirement_class`

### Audit and operational fields

These support traceability and future reindexing:

- timestamps
- status
- `served_request_count`
- `feedback_event_count`
- `reindex_needed`
- `vector_sync_status`
- `vector_last_indexed_at`
- `profile_version`

## `solutions`

Core inventory table for reusable AI/analytics capabilities.

Important fields:

- `solution_name`
- `solution_type`
- `business_problem_solved`
- `usage_domain_or_department`
- `owner_team`
- `collaborating_teams`
- `input_data_sources`
- `output_type`
- `output_family`
- `infrastructure_requirements`
- `infrastructure_requirement_class`
- `deployment_type`
- `regulation_or_data_sensitivity`
- `data_source_categories`
- `success_metrics`
- `active_use_cases`
- `historical_requests_served`
- `technical_stack`
- `external_services_used`
- `databases_or_systems_connected`
- `created_for_request_summary`
- `matching_profile_text`
- `status`
- `department_id`
- `owner_team_id`
- `served_request_count`
- `feedback_event_count`
- `reindex_needed`
- `vector_sync_status`
- `vector_last_indexed_at`
- `profile_version`

## `requests`

Stores incoming requests and their normalized profile.

Important fields:

- `request_title`
- `request_description`
- `department_or_domain`
- `department_id`
- `expected_output`
- `expected_output_family`
- `input_data_sources`
- `input_data_source_categories`
- `deployment_preference`
- `sensitivity_requirement`
- `business_objective`
- `known_similar_solution`
- `request_profile_text`
- `latest_decision_outcome`
- `accepted_solution_id`
- `status`

## `recommendation_runs`

Represents a recommendation attempt for a request.

Important fields:

- `request_id`
- `run_type` (`primary` or `secondary`)
- `top_k_requested`
- `retrieved_candidate_count`
- `weights_version`
- `semantic_query_text`
- `missing_capability_text`
- `missing_capability_profile_text`
- `retrieval_source`
- `recommended_action`

## `recommendation_candidates`

Stores ranked candidates for a run, with score explainability.

Important fields:

- `recommendation_run_id`
- `solution_id`
- `rank`
- `semantic_similarity`
- `output_compatibility`
- `data_source_overlap`
- `deployment_fit`
- `sensitivity_fit`
- `department_fit`
- `final_score`
- `decision_hint`
- `score_breakdown`
- `complementary_to_solution_id`

## `feedback_events`

Audit table for accept/reject actions.

Important fields:

- `request_id`
- `recommendation_run_id`
- `recommendation_candidate_id`
- `feedback_type`
- `rejection_reason`
- `missing_capability_text`
- `feedback_notes`

## `gap_analysis_results`

Stores second-pass reasoning and final recommendation posture.

Important fields:

- `request_id`
- `recommendation_run_id`
- `primary_solution_id`
- `missing_capability_text`
- `missing_capability_profile_text`
- `complementary_solution_ids`
- `recommended_action`
- `rationale`
- `collaboration_recommended`
- `new_development_candidate`

## `request_solution_links`

Stores accepted and complementary relations between requests and solutions.

Important fields:

- `request_id`
- `solution_id`
- `recommendation_run_id`
- `recommendation_candidate_id`
- `relation_type`
- `notes`

## `departments`

Reference table used to stabilize reusable department/domain names across solutions and requests.

Important fields:

- `name`
- `description`

## `teams`

Reference table for owner teams.

Important fields:

- `name`
- `department_id`
- `description`

## `solution_tags`

Derived taxonomy layer used to make solution cards easier to browse, explain, and later filter.

Important fields:

- `tag_name`
- `tag_type`
- `description`

## `solution_tag_links`

Many-to-many table connecting solution cards to derived tags such as deployment posture, solution family, or capability labels.

## `solution_profile_versions`

Stores reproducible snapshots of generated solution profiles.

Important fields:

- `solution_id`
- `profile_version`
- `matching_profile_text`
- `source_snapshot`
- `change_reason`

## Indexing strategy

The schema adds indexes for likely demo query paths:

- solution name
- solution type
- department/domain
- deployment type
- status
- request creation time
- recommendation run by request and timestamp
- recommendation candidates by run and rank
- request-solution links by request and by solution
