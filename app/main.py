from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.core.database import init_db
from app.api.routes import api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(
    title="AgriConnect API",
    description="Agricultural marketplace and smart logistics platform",
    version="1.0.1",
    lifespan=lifespan,
)
app.include_router(api_router, prefix="/api/v1")

@app.get("/health", tags=["Health"])
async def health():
    return {"status": "ok", "service": "agriconnect-api"}
