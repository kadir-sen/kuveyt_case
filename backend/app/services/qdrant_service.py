from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from qdrant_client import QdrantClient
from qdrant_client.http import models as rest

from app.core.config import Settings
from app.db.models import Solution


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class VectorSearchMatch:
    solution_id: int
    score: float
    payload: dict[str, Any]


class QdrantService:
    def __init__(self, settings: Settings, vector_size: int) -> None:
        self.settings = settings
        self.vector_size = vector_size
        self._memory_vectors: dict[int, tuple[list[float], dict[str, Any]]] = {}
        self._client: QdrantClient | None = None
        self._enabled = False
        self._connect()

    @property
    def enabled(self) -> bool:
        return self._enabled

    def _connect(self) -> None:
        try:
            client = QdrantClient(url=self.settings.qdrant_url, timeout=5.0)
            client.get_collections()
            self._client = client
            self._enabled = True
        except Exception:
            self._client = None
            self._enabled = False

    def ensure_collection(self) -> str:
        if not self._enabled or self._client is None:
            return "in-memory-fallback"
        collections = {item.name for item in self._client.get_collections().collections}
        if self.settings.qdrant_collection_name not in collections:
            self._client.create_collection(
                collection_name=self.settings.qdrant_collection_name,
                vectors_config=rest.VectorParams(size=self.vector_size, distance=rest.Distance.COSINE),
            )
        return "qdrant"

    def upsert_solution(self, solution: Solution, vector: list[float]) -> None:
        payload = self._solution_payload(solution)
        if not self._enabled or self._client is None:
            self._memory_vectors[solution.id] = (vector, payload)
            return
        self._client.upsert(
            collection_name=self.settings.qdrant_collection_name,
            points=[
                rest.PointStruct(
                    id=solution.id,
                    vector=vector,
                    payload=payload,
                )
            ],
        )

    def upsert_many(self, entries: list[tuple[Solution, list[float]]]) -> None:
        if not entries:
            return
        if not self._enabled or self._client is None:
            for solution, vector in entries:
                self._memory_vectors[solution.id] = (vector, self._solution_payload(solution))
            return
        self._client.upsert(
            collection_name=self.settings.qdrant_collection_name,
            points=[
                rest.PointStruct(id=solution.id, vector=vector, payload=self._solution_payload(solution))
                for solution, vector in entries
            ],
        )

    def search(self, query_vector: list[float], limit: int = 5) -> list[VectorSearchMatch]:
        if not self._enabled or self._client is None:
            return self._search_memory(query_vector, limit)
        points = self._client.query_points(
            collection_name=self.settings.qdrant_collection_name,
            query=query_vector,
            limit=limit,
        ).points
        return [
            VectorSearchMatch(solution_id=int(point.id), score=float(point.score), payload=dict(point.payload or {}))
            for point in points
        ]

    def _search_memory(self, query_vector: list[float], limit: int) -> list[VectorSearchMatch]:
        scored: list[VectorSearchMatch] = []
        for solution_id, (vector, payload) in self._memory_vectors.items():
            score = sum(a * b for a, b in zip(query_vector, vector))
            scored.append(VectorSearchMatch(solution_id=solution_id, score=score, payload=payload))
        scored.sort(key=lambda item: item.score, reverse=True)
        return scored[:limit]

    def _solution_payload(self, solution: Solution) -> dict[str, Any]:
        return {
            "solution_id": solution.id,
            "solution_name": solution.solution_name,
            "solution_type": solution.solution_type,
            "usage_domain_or_department": solution.usage_domain_or_department,
            "department_id": solution.department_id,
            "deployment_type": solution.deployment_type,
            "regulation_or_data_sensitivity": solution.regulation_or_data_sensitivity,
            "output_type": solution.output_type,
            "output_family": solution.output_family,
            "data_source_categories": solution.data_source_categories,
            "infrastructure_requirement_class": solution.infrastructure_requirement_class,
            "status": solution.status,
            "owner_team": solution.owner_team,
            "profile_version": solution.profile_version,
            "vector_last_indexed_at": utc_now_iso(),
        }
