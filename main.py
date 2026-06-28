from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.router import api_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## Release Request Management System (RMS)

A centralised backend platform for managing the complete lifecycle of RRS Requests
from submission through multi-level approvals to production deployment.

### Key Features
- 🔐 JWT Authentication with Role-Based Access Control
- 🔄 State Machine enforced release lifecycle
- 👥 Multi-level approvals (Developer → Tech Lead → Release Manager)
- 📋 Full audit trail for every state transition
- 🏦 Banking-grade security and audit compliance
""",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS_LIST,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all API routes under /api/v1
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Health"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
