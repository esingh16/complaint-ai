from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

from models.schemas import (
    ComplaintInput,
    ComplaintAnalysis,
    BatchComplaintInput,
    MetricsResponse,
)
from agents.orchestrator import OrchestratorAgent
from utils.metrics import metrics_tracker
from utils.cfpb_loader import get_demo_complaints, load_sample_complaints

# Initialize orchestrator
orchestrator = OrchestratorAgent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Complaint AI System starting up...")
    print(f"   Model: {os.getenv('MODEL_NAME', 'claude-sonnet-4-20250514')}")
    yield
    print("Shutting down...")


app = FastAPI(
    title="Financial Complaint AI System",
    description="Agentic AI system for automated financial complaint categorization, routing, and resolution",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Financial Complaint AI System",
        "version": "1.0.0",
        "status": "operational",
        "endpoints": {
            "process_complaint": "POST /complaints/analyze",
            "batch_process": "POST /complaints/batch",
            "metrics": "GET /metrics",
            "demo_complaints": "GET /demo/complaints",
            "health": "GET /health",
        },
    }


@app.get("/health")
async def health_check():
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    return {
        "status": "healthy",
        "api_key_configured": bool(api_key and api_key != "your_api_key_here"),
        "model": os.getenv("MODEL_NAME", "claude-sonnet-4-20250514"),
    }


@app.post("/complaints/analyze", response_model=ComplaintAnalysis)
async def analyze_complaint(complaint: ComplaintInput):
    """
    Process a single complaint through the full agentic pipeline.
    Returns classification, root cause, routing, and resolution plan.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(
            status_code=503,
            detail="ANTHROPIC_API_KEY not configured. Please set it in the .env file.",
        )

    if not complaint.narrative or len(complaint.narrative.strip()) < 10:
        raise HTTPException(status_code=400, detail="Complaint narrative is too short.")

    try:
        result = orchestrator.process_complaint(complaint)
        metrics_tracker.record(result)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.post("/complaints/batch")
async def batch_analyze(batch: BatchComplaintInput):
    """Process multiple complaints in batch."""
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "your_api_key_here":
        raise HTTPException(status_code=503, detail="ANTHROPIC_API_KEY not configured.")

    if len(batch.complaints) > 20:
        raise HTTPException(status_code=400, detail="Batch size limit is 20 complaints.")

    results = []
    errors = []

    for i, complaint in enumerate(batch.complaints):
        try:
            result = orchestrator.process_complaint(complaint)
            metrics_tracker.record(result)
            results.append(result)
        except Exception as e:
            errors.append({"index": i, "error": str(e)})

    return {
        "processed": len(results),
        "errors": len(errors),
        "error_details": errors,
        "results": results,
    }


@app.get("/metrics")
async def get_metrics():
    """Get performance metrics for all processed complaints."""
    return metrics_tracker.get_metrics()


@app.get("/metrics/recent")
async def get_recent(n: int = 10):
    """Get the most recently processed complaints summary."""
    return {"recent": metrics_tracker.get_recent(n)}


@app.get("/demo/complaints")
async def get_demo():
    """Get demo complaint examples for testing."""
    return {"complaints": get_demo_complaints()}


@app.get("/demo/cfpb-sample")
async def get_cfpb_sample(n: int = 5):
    """Fetch a sample of real CFPB complaints."""
    try:
        complaints = load_sample_complaints(n=n)
        return {"source": "CFPB Consumer Complaint Database", "complaints": complaints}
    except Exception as e:
        return {"error": str(e), "complaints": get_demo_complaints()[:n]}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
