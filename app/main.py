from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.startup import startup
from app.api.search import router as search_router
from app.api.place import router as place_router
from app.auth.api.auth import router as auth_router
from app.auth.api.user_travel import router as user_travel_router
from app.auth.api.travel_routes import router as travel_routes_router
from app.auth.api.community import router as community_router
from app.api.map import router as map_router

app = FastAPI(
    title="다시 만난 한국 API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    startup()

app.include_router(search_router)
app.include_router(place_router)
app.include_router(auth_router)
app.include_router(user_travel_router)
app.include_router(travel_routes_router)
app.include_router(community_router)

@app.get("/")
def root():
    return {
        "message": "Backend AI Server Running"
    }

app.include_router(
    map_router
)
