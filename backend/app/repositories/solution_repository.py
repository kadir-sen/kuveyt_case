from __future__ import annotations

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from app.db.models import Solution


class SolutionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_solutions(
        self,
        search: str | None = None,
        department: str | None = None,
        status: str | None = None,
    ) -> list[Solution]:
        query: Select[tuple[Solution]] = select(Solution).order_by(Solution.solution_name.asc())
        if search:
            like_term = f"%{search.lower()}%"
            query = query.where(
                Solution.solution_name.ilike(like_term)
                | Solution.business_problem_solved.ilike(like_term)
                | Solution.owner_team.ilike(like_term)
                | Solution.solution_type.ilike(like_term)
            )
        if department:
            query = query.where(Solution.usage_domain_or_department == department)
        if status:
            query = query.where(Solution.status == status)
        return list(self.db.scalars(query))

    def get_solution(self, solution_id: int) -> Solution | None:
        return self.db.get(Solution, solution_id)

    def get_by_name(self, solution_name: str) -> Solution | None:
        return self.db.scalar(select(Solution).where(Solution.solution_name == solution_name))

    def add_solution(self, payload: dict) -> Solution:
        solution = Solution(**payload)
        self.db.add(solution)
        self.db.flush()
        return solution
