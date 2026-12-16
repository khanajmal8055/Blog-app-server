from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.api.v1.router import api_router
from app.db.session import engine


@asynccontextmanager
async def lifespan(app:FastAPI):
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        lifespan=lifespan
    )
    app.include_router(api_router)
    return app


app = create_app()




