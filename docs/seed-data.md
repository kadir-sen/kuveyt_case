# Seed data

## Current seeded inventory

The repository ships with a non-empty SQLite database and a seed loader that can recreate the initial inventory when needed.

Current strength of the seeded source-of-truth:

- 25 solution cards
- multiple solution families, not only pure ML models
- historically accepted request examples
- derived department and team references
- derived tags for capability, deployment, and solution-family browsing
- deterministic matching profiles for every solution

## Solution coverage

The seeded inventory intentionally spans multiple AI-lab capability types:

- RAG assistants
- LLM assistants
- OCR and document extraction
- fraud and risk scoring
- segmentation and analytics
- scorecards
- support classification workflows
- agent-style assistants
- n8n and workflow automation
- coding assistant enablement
- compliance and policy review
- summarization and knowledge search

## Enrichment rules

On startup, the app enriches the raw seeded records to improve retrieval-readiness:

- derives `output_family`
- derives `data_source_categories`
- derives `infrastructure_requirement_class`
- generates `matching_profile_text`
- creates department references
- creates owner-team references
- derives solution tags
- creates an initial `solution_profile_versions` snapshot
- backfills historical recommendation runs for previously accepted seeded requests

## Why this matters for retrieval

The seed inventory is intentionally varied but also contains near-overlap examples. That makes first-pass retrieval and second-pass gap-analysis behavior more realistic during demos:

- some requests should map cleanly to an existing solution
- some should point to an extension path
- some should expose complementary solutions
- some should remain new-development candidates

## Useful commands

From the repository root:

```bash
source .venv/bin/activate
PYTHONPATH=backend python backend/scripts/regenerate_profiles.py
PYTHONPATH=backend python backend/scripts/inspect_db.py
PYTHONPATH=backend python backend/scripts/validate_seed_quality.py
PYTHONPATH=backend python backend/scripts/prepare_reindex_payloads.py
```
