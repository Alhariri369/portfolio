"""FastAPI application entrypoint: wiring, middleware, routers, admin, and static mount."""
from __future__ import annotations

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.admin import setup_admin
from app.core.db import Base, engine
from app.core.templating import STATIC_DIR, render_error
from app.middleware import app_middleware
from app.routes import router as pages_router
from app.seo import router as seo_router

logging.basicConfig(level=logging.INFO)


@asynccontextmanager
async def lifespan(app: FastAPI):
    if os.getenv("CREATE_TABLES") == "1":
        Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Mohammed Alhariri Portfolio", lifespan=lifespan)

app.middleware("http")(app_middleware)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code in (404, 429):
        return render_error(request, exc.status_code)
    return Response(status_code=exc.status_code)


app.include_router(pages_router)
app.include_router(seo_router)

setup_admin(app)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
