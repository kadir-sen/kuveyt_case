from fastapi import APIRouter

from app.api.routes import dashboard, feedback, gap_analysis, health, recommendations, requests, solutions

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(solutions.router, prefix="/solutions", tags=["solutions"])
api_router.include_router(requests.router, prefix="/requests", tags=["requests"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(feedback.router, prefix="/feedback", tags=["feedback"])
api_router.include_router(gap_analysis.router, prefix="/gap-analysis", tags=["gap-analysis"])
