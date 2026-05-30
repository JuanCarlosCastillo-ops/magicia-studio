from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import init_db
from app.routers import agents, approvals, auth, control, courses, health, lms, reports

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"

app = FastAPI(
    title="MagicIA Studio",
    description="Asistente académico artificial para profesores universitarios: carga de materiales, generación docente premium, documentos descargables, roles, auditoría y aprobación humana.",
    version="1.7.1",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(agents.router)
app.include_router(approvals.router)
app.include_router(control.router)
app.include_router(lms.router)
app.include_router(reports.router)

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "assets" / "favicon.svg", media_type="image/svg+xml")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/version")
def version() -> dict[str, str]:
    from app.version import APP_CODENAME, APP_VERSION
    return {"app": settings.app_name, "version": APP_VERSION, "codename": APP_CODENAME}
