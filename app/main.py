from fastapi import FastAPI
from contextlib import asynccontextmanager

from app.db.session import engine


@asynccontextmanager
async def lifespan(app:FastAPI):
    yield
    await engine.dispose()


def create_app() -> FastAPI:
    app = FastAPI(
        lifespan=lifespan
    )
    return app


app = create_app()




