from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, release_requests, approvals, audit

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(release_requests.router)
api_router.include_router(approvals.router)
api_router.include_router(audit.router)
