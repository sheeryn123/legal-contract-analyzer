import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.auth import router as auth_router
from app.api.teams import router as teams_router
from app.api.contracts import router as contracts_router
from app.api.clauses import router as clauses_router
from app.api.analysis import router as analysis_router
from app.api.comparison import router as comparison_router
from app.api.reports import router as reports_router
from app.api.risk_rules import router as risk_rules_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    yield


app = FastAPI(
    title="Legal Contract Analyzer",
    description="AI-powered contract review platform with clause extraction, risk scoring, and version comparison",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/auth", tags=["Authentication"])
app.include_router(teams_router, prefix="/api/teams", tags=["Teams"])
app.include_router(contracts_router, prefix="/api/contracts", tags=["Contracts"])
app.include_router(clauses_router, prefix="/api/clauses", tags=["Clauses"])
app.include_router(analysis_router, prefix="/api/analysis", tags=["Analysis"])
app.include_router(comparison_router, prefix="/api/comparison", tags=["Comparison"])
app.include_router(reports_router, prefix="/api/reports", tags=["Reports"])
app.include_router(risk_rules_router, prefix="/api/risk-rules", tags=["Risk Rules"])


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
