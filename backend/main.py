from fastapi import FastAPI
from datetime import datetime, timezone

from backend.api.routes.investigations import router as investigation_router

app = FastAPI(
    title="AgentOps",
    description="AI Engineering Workforce",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to AgentOps",
        "product": "AI Engineering Workforce",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AgentOps Backend",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/api/v1/investigations")
def get_investigations():
    return {
        "total": 1,
        "investigations": [
            {
                "build_id": 101,
                "pipeline": "Playwright API Tests",
                "status": "failed",
                "failure": "Checkout API returned HTTP 500",
                "investigation_status": "pending"
            }
        ]
    }


app.include_router(
    investigation_router,
    prefix="/api/v1",
    tags=["Investigations"]
)
