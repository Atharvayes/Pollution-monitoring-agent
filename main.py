
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from sqlalchemy import desc

from database.connection import engine, Base, SessionLocal
from database.models import (
    Location,
    Sensor,
    Measurement,
    ExtractionJob
)

from agents.orchestrator import orchestrator_agent
from tools.query_tool import query_tool


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

FRONTEND_DIR = BASE_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
CHARTS_DIR = BASE_DIR / "outputs" / "charts"

STATIC_DIR.mkdir(parents=True, exist_ok=True)
CHARTS_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# DATABASE INITIALIZATION
# --------------------------------------------------

Base.metadata.create_all(bind=engine)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="AirQuality MAS",
    description="Multi-Agent Air Quality Analytics System",
    version="1.0.0"
)


# Serve CSS and JavaScript.
app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR)),
    name="static"
)

# Serve generated Plotly HTML charts.
app.mount(
    "/charts",
    StaticFiles(directory=str(CHARTS_DIR)),
    name="charts"
)


# --------------------------------------------------
# REQUEST SCHEMAS
# --------------------------------------------------

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=5000)


# --------------------------------------------------
# FRONTEND
# --------------------------------------------------

@app.get("/")
def home():
    index_file = FRONTEND_DIR / "templates" / "index.html"

    if not index_file.exists():
        raise HTTPException(
            status_code=404,
            detail="Frontend index.html not found."
        )

    return FileResponse(index_file)


# --------------------------------------------------
# HEALTH CHECK
# --------------------------------------------------

@app.get("/api/health")
def health_check():

    try:
        with engine.connect() as connection:
            connection.exec_driver_sql("SELECT 1")

        return {
            "status": "healthy",
            "application": "AirQuality MAS",
            "database": "connected"
        }

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {error}"
        )


# --------------------------------------------------
# CHAT ENDPOINT
# --------------------------------------------------

@app.post("/api/chat")
def chat(request: ChatRequest):

    try:
        result = orchestrator_agent.run(request.message)

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# DATABASE OVERVIEW
# --------------------------------------------------

@app.get("/api/overview")
def database_overview():

    try:
        return query_tool.get_database_overview()

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


# --------------------------------------------------
# EXTRACTION JOB HISTORY
# --------------------------------------------------

@app.get("/api/jobs")
def extraction_jobs():

    db = SessionLocal()

    try:
        jobs = (
            db.query(ExtractionJob)
            .order_by(desc(ExtractionJob.id))
            .limit(20)
            .all()
        )

        return {
            "count": len(jobs),
            "jobs": [
                {
                    "job_id": job.id,
                    "city": job.city,
                    "country": job.country,
                    "start_date": job.start_date,
                    "end_date": job.end_date,
                    "status": job.status,
                    "locations_count": job.locations_count,
                    "sensors_count": job.sensors_count,
                    "records_stored": job.records_stored,
                    "started_at": (
                        job.started_at.isoformat()
                        if job.started_at else None
                    ),
                    "completed_at": (
                        job.completed_at.isoformat()
                        if job.completed_at else None
                    )
                }
                for job in jobs
            ]
        }

    finally:
        db.close()


# --------------------------------------------------
# CHART LIST
# --------------------------------------------------

@app.get("/api/charts")
def list_charts():

    charts = []

    for path in sorted(
        CHARTS_DIR.glob("*.html"),
        key=lambda item: item.stat().st_mtime,
        reverse=True
    ):
        charts.append({
            "name": path.stem.replace("_", " ").title(),
            "filename": path.name,
            "url": f"/charts/{path.name}",
            "modified_at": path.stat().st_mtime
        })

    return {
        "count": len(charts),
        "charts": charts[:30]
    }


@app.get("/api/charts/{filename}")
def get_chart(filename: str):

    # Only allow a simple filename, not a path.
    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    chart_path = CHARTS_DIR / filename

    if not chart_path.is_file() or chart_path.suffix != ".html":
        raise HTTPException(
            status_code=404,
            detail="Chart not found."
        )

    return FileResponse(chart_path, media_type="text/html")
