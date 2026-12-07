from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, patients, documents, fhir, consents, exchanges, audit, dashboard, extras

api_router = APIRouter()
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="", tags=["users-orgs"])
api_router.include_router(patients.router, prefix="", tags=["patients-clinical"])
api_router.include_router(documents.router, prefix="", tags=["documents"])
api_router.include_router(fhir.router, prefix="", tags=["fhir"])
api_router.include_router(consents.router, prefix="", tags=["consents"])
api_router.include_router(exchanges.router, prefix="", tags=["exchanges"])
api_router.include_router(audit.router, prefix="", tags=["audit"])
api_router.include_router(dashboard.router, prefix="", tags=["dashboard"])
api_router.include_router(extras.router, prefix="", tags=["extras"])

