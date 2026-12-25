from fastapi import APIRouter

from app.api.v1.catalog.router import router as catalog_router
from app.api.v1.integrations.router import router as integrations_router
from app.api.v1.inventory.router import router as inventory_router
from app.api.v1.procurement.router import router as procurement_router
from app.api.v1.reporting.router import router as reporting_router
from app.api.v1.tenants.router import router as tenants_router
from app.api.v1.transfers.router import router as transfers_router
from app.api.v1.users.router import router as users_router

# One place to wire every v1 module into the main API router.
api_router = APIRouter()
api_router.include_router(tenants_router)
api_router.include_router(users_router)
api_router.include_router(catalog_router)
api_router.include_router(inventory_router)
api_router.include_router(procurement_router)
api_router.include_router(transfers_router)
api_router.include_router(integrations_router)
api_router.include_router(reporting_router)
