from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .core.config import settings
from .database import init_db
from .api.routes import auth, stores, diagnostics, licenses, platform, security, remote, stripe_integration, features
from .api import enterprise_features
from .middleware import LicenseCheckMiddleware

app = FastAPI(
    title="E-commerce Diagnostic Platform API",
    description="API for diagnosing e-commerce store health",
    version="1.0.0"
)

# Add license enforcement middleware (runs early, before CORS)
app.add_middleware(LicenseCheckMiddleware)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize database on startup
@app.on_event("startup")
def on_startup():
    init_db()

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(stores.router, prefix="/api/stores", tags=["stores"])
app.include_router(diagnostics.router, prefix="/api/diagnostics", tags=["diagnostics"])
app.include_router(licenses.router, prefix="/api/licenses", tags=["licenses"])
app.include_router(platform.router, tags=["platform"])
app.include_router(security.router, prefix="/api/diagnostics/security", tags=["cybersecurity"])
app.include_router(remote.router, prefix="/api/remote", tags=["remote-session"])
app.include_router(stripe_integration.router, prefix="/api", tags=["stripe"])
app.include_router(features.router, prefix="/api/features", tags=["advanced-features"])
app.include_router(enterprise_features.router, prefix="/api/enterprise", tags=["enterprise"])
