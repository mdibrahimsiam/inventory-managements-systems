from fastapi import APIRouter
from sqlalchemy import text

from app.db.session import AsyncSessionLocal

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def live() -> dict[str, str]:
    # Liveness only checks that the process is up, nothing else.
    return {"status": "ok"}


@router.get("/health/ready")
async def ready() -> dict[str, str]:
    # Readiness pings the database so the load balancer knows we can serve traffic.
    async with AsyncSessionLocal() as session:
        await session.execute(text("SELECT 1"))
    return {"status": "ready"}
