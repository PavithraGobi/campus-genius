"""
Campus Genius API - entrypoint.

Run locally with:
    uvicorn main:app --reload
"""

import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from app.api.answer import router as answer_router
from app.api.documents import router as documents_router
from app.api.health import router as health_router
from app.api.retrieval import router as retrieval_router
from app.api.viva import router as viva_router
from app.core.config import settings

app = FastAPI(title=settings.app_name)


# Registered before CORS so that error responses still carry CORS headers.
@app.middleware("http")
async def friendly_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logging.getLogger(__name__).exception("Unhandled error on %s", request.url.path)
        return JSONResponse(
            status_code=500,
            content={"detail": "Something went wrong on the server. Please try again."},
        )


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router)
app.include_router(documents_router)
app.include_router(retrieval_router)
app.include_router(answer_router)
app.include_router(viva_router)


@app.get("/")
def root() -> dict:
    return {"message": f"{settings.app_name} is running."}
