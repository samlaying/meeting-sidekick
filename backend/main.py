import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import ws_meeting, session_routes, health, project_routes
from core.container import init_container, shutdown_container
from config.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_container()
    yield
    await shutdown_container()


app = FastAPI(title="MeetingSidekick", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4123", "http://127.0.0.1:4123"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ws_meeting.router)
app.include_router(session_routes.router)
app.include_router(project_routes.router)
app.include_router(health.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
