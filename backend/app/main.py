"""FastAPI application entry point."""
from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session

from .config import get_settings
from .database import Base, SessionLocal, engine, get_db
from .nlp.classifier import classifier
from .routers import admin, auth, dashboard, posts
from .services.seed import run_startup_tasks
from .services.simulation import runner
from .ws import manager

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("disaster")
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    manager.loop = asyncio.get_running_loop()
    if settings.auto_create_tables:
        Base.metadata.create_all(engine)
    classifier.ensure_trained()  # train the ML model once at start-up (about a second)
    db = SessionLocal()
    try:
        run_startup_tasks(db)
    finally:
        db.close()
    log.info("%s v%s ready (%s, db=%s)", settings.app_name, settings.app_version, settings.environment,
             "sqlite" if settings.is_sqlite else "postgres")
    yield
    runner.stop()


app = FastAPI(title=settings.app_name, version=settings.app_version, lifespan=lifespan,
              description="REST API for the AI-based disaster and emergency social media monitoring system.")

app.add_middleware(
    CORSMiddleware, allow_origins=settings.cors_origin_list, allow_origin_regex=settings.cors_origin_regex or None,
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    msgs = [f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()]
    return JSONResponse(status_code=422, content={"detail": "; ".join(msgs) or "Invalid request"})


@app.exception_handler(Exception)
async def unhandled(_: Request, exc: Exception):
    log.exception("unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(auth.router)
app.include_router(posts.router)
app.include_router(dashboard.router)
app.include_router(admin.router)


@app.get("/health", tags=["system"])
def health(db: Session = Depends(get_db)):
    """Used by hosting platforms as the health check; also verifies the database connection."""
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False
    return JSONResponse(status_code=200 if db_ok else 503, content={
        "status": "ok" if db_ok else "degraded", "database": "connected" if db_ok else "unreachable",
        "version": settings.app_version, "model_trained": classifier.train_size > 0})


@app.get("/", include_in_schema=False)
def root():
    return {"name": settings.app_name, "docs": "/docs", "health": "/health"}


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # keep-alive pings from the browser
    except WebSocketDisconnect:
        manager.disconnect(ws)
    except Exception:
        manager.disconnect(ws)
