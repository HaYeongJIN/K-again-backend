from fastapi import FastAPI

from app.core.startup import startup
from app.api.search import router as search_router
from app.api.place import router as place_router
from app.auth.api.auth import router as auth_router

app = FastAPI(
    title="다시 만난 한국 API",
    version="1.0.0"
)

@app.on_event("startup")
def on_startup():
    startup()

app.include_router(search_router)

@app.get("/")
def root():
    return {
        "message": "Backend AI Server Running"
    }

app.include_router(place_router)

app.include_router(auth_router)