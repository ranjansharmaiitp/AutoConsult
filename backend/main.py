"""
AutoConsult FastAPI Backend
---------------------------
Endpoints:
  POST /api/analyze          — Submit a new analysis job (async)
  GET  /api/status/{job_id}  — Poll job status
  GET  /api/report/{job_id}  — Retrieve full results
  GET  /api/stream/{job_id}  — SSE streaming of step updates
  GET  /health               — Health check
  GET  /api/models           — List available LLM models
"""

import uuid
import logging
import asyncio
from typing import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import json

from backend.models.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    StatusResponse,
    ReportResponse,
    AnalysisStatus,
)
from backend.graph.workflow import autoconsult_graph
from backend.config import get_settings

# ── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)
settings = get_settings()

# ── In-memory job store (swap for Redis in production) ────────────────────────
job_store: dict[str, dict] = {}
job_events: dict[str, asyncio.Queue] = {}


# ── App lifecycle ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AutoConsult API starting up...")
    logger.info(f"LLM Provider: {settings.LLM_PROVIDER}")
    logger.info(f"Search Provider: {settings.SEARCH_PROVIDER}")
    yield
    logger.info("AutoConsult API shutting down.")


# ── FastAPI App ───────────────────────────────────────────────────────────────
app = FastAPI(
    title="AutoConsult API",
    description="Multi-Agent AI Consulting System powered by LangGraph",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Background worker ─────────────────────────────────────────────────────────

async def run_analysis(job_id: str, request: AnalysisRequest):
    """Run the LangGraph pipeline in a background task."""
    queue = job_events.get(job_id)

    def _emit(event: dict):
        if queue:
            try:
                queue.put_nowait(event)
            except asyncio.QueueFull:
                pass

    try:
        job_store[job_id]["status"] = AnalysisStatus.running
        _emit({"type": "status", "step": "research", "message": "Research Agent started"})

        initial_state = {
            "problem_statement": request.problem_statement,
            "industry": request.industry.value,
            "company_size": request.company_size.value,
            "challenge_type": request.challenge_type.value,
            "budget_range": request.budget_range.value,
            "timeline": request.timeline,
            "messages": [],
            "current_step": "research",
            "steps_completed": [],
            "error": None,
            "research_data": None,
            "frameworks_analysis": None,
            "roi_analysis": None,
            "final_report": None,
        }

        # Stream graph execution step by step
        async for chunk in autoconsult_graph.astream(initial_state):
            node_name = list(chunk.keys())[0]
            node_output = chunk[node_name]

            # Update job store with latest state
            job_store[job_id].update(node_output)

            step_messages = {
                "research": "Research completed — industry data gathered",
                "framework": "Framework analysis completed — SWOT, Porter's Five Forces done",
                "roi": "ROI analysis completed — financial model built",
                "report": "Final report generated",
            }
            msg = step_messages.get(node_name, f"{node_name} completed")
            _emit({"type": "step_complete", "step": node_name, "message": msg})

            if node_output.get("error"):
                job_store[job_id]["status"] = AnalysisStatus.failed
                _emit({"type": "error", "message": node_output["error"]})
                return

        job_store[job_id]["status"] = AnalysisStatus.completed
        _emit({"type": "complete", "message": "Analysis complete! Report ready."})
        logger.info(f"Job {job_id} completed successfully")

    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}", exc_info=True)
        job_store[job_id]["status"] = AnalysisStatus.failed
        job_store[job_id]["error"] = str(e)
        _emit({"type": "error", "message": str(e)})

    finally:
        # Signal SSE stream to close
        _emit({"type": "done"})


# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}


@app.get("/api/models")
async def list_models():
    return {
        "provider": settings.LLM_PROVIDER,
        "model": settings.GROQ_MODEL if settings.LLM_PROVIDER == "groq" else settings.OPENAI_MODEL,
        "search": settings.SEARCH_PROVIDER,
    }


@app.post("/api/analyze", response_model=AnalysisResponse, status_code=202)
async def start_analysis(request: AnalysisRequest, background_tasks: BackgroundTasks):
    """Submit a new consulting analysis job."""
    job_id = str(uuid.uuid4())

    # Initialise job record
    job_store[job_id] = {
        "job_id": job_id,
        "status": AnalysisStatus.queued,
        "problem_statement": request.problem_statement,
        "steps_completed": [],
        "current_step": "queued",
        "error": None,
        "research_data": None,
        "frameworks_analysis": None,
        "roi_analysis": None,
        "final_report": None,
    }
    job_events[job_id] = asyncio.Queue(maxsize=50)

    background_tasks.add_task(run_analysis, job_id, request)

    logger.info(f"Analysis job {job_id} queued")
    return AnalysisResponse(
        job_id=job_id,
        status=AnalysisStatus.queued,
        message="Analysis started. Use /api/status/{job_id} to poll or /api/stream/{job_id} for live updates.",
    )


@app.get("/api/status/{job_id}", response_model=StatusResponse)
async def get_status(job_id: str):
    """Poll the status of a running analysis job."""
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    return StatusResponse(
        job_id=job_id,
        status=job["status"],
        current_step=job.get("current_step"),
        steps_completed=job.get("steps_completed", []),
        error=job.get("error"),
    )


@app.get("/api/report/{job_id}", response_model=ReportResponse)
async def get_report(job_id: str):
    """Retrieve the full analysis report for a completed job."""
    job = job_store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    if job["status"] == AnalysisStatus.running:
        raise HTTPException(status_code=202, detail="Analysis still in progress")

    return ReportResponse(
        job_id=job_id,
        status=job["status"],
        problem_statement=job["problem_statement"],
        research_data=job.get("research_data"),
        frameworks_analysis=job.get("frameworks_analysis"),
        roi_analysis=job.get("roi_analysis"),
        final_report=job.get("final_report"),
        error=job.get("error"),
    )


@app.get("/api/stream/{job_id}")
async def stream_updates(job_id: str):
    """Server-Sent Events (SSE) stream for real-time step updates."""
    if job_id not in job_store:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")

    queue = job_events.get(job_id)
    if not queue:
        raise HTTPException(status_code=410, detail="Stream no longer available")

    async def event_generator() -> AsyncGenerator[str, None]:
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=120.0)
                yield f"data: {json.dumps(event)}\n\n"
                if event.get("type") == "done":
                    break
            except asyncio.TimeoutError:
                yield "data: {\"type\": \"heartbeat\"}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
