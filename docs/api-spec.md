# API Spec

Base URL: `/api`

## Health

- `GET /health`

## Dashboard

- `GET /dashboard/summary`

## Solutions

- `GET /solutions`
- `GET /solutions/{id}`
- `POST /solutions`
- `PUT /solutions/{id}`
- `POST /solutions/reindex`

## Requests

- `GET /requests/examples`
- `POST /requests`
- `GET /requests/{id}`

## Recommendations

- `POST /recommendations/run`
- `GET /recommendations/{run_id}`

Example run request:

```json
{
  "request_id": 12,
  "run_type": "primary",
  "top_k": 5
}
```

## Feedback

- `POST /feedback/accept`
- `POST /feedback/reject`

Reject request example:

```json
{
  "request_id": 12,
  "recommendation_run_id": 31,
  "recommendation_candidate_id": 105,
  "missing_capability_text": "Need workflow orchestration in addition to OCR extraction.",
  "feedback_notes": "Looking for complementary capability coverage."
}
```

## Gap analysis

- `GET /gap-analysis/{request_id}`
- `POST /gap-analysis/run`
