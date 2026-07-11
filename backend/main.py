"""FitVision FastAPI application entry point."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import config
from backend.database import init_db
from backend.routers import records, templates, upload, users
from backend.services.inference_service import inference_service
from backend.services.video_stream import handle_inference_websocket


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    init_db()
    yield
    # Shutdown
    inference_service.release()


app = FastAPI(
    title="FitVision",
    description="Fitness action recognition API",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# REST routers
app.include_router(users.router)
app.include_router(templates.router)
app.include_router(records.router)
app.include_router(upload.router)


# WebSocket endpoint
@app.websocket("/ws/inference")
async def ws_inference(websocket: WebSocket) -> None:
    await handle_inference_websocket(websocket)


# Health check
@app.get("/api/health")
async def health() -> JSONResponse:
    return JSONResponse({"status": "ok", "version": "0.1.0"})
