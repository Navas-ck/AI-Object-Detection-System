from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import db
from app.routers import verify, websocket
from app.services.ai_engine import load_models

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    db.connect()
    # Pre-load models to avoid lag on first request
    # NOTE: This might take time on startup!
    load_models()
    yield
    # Shutdown
    db.close()

app = FastAPI(lifespan=lifespan)

app.include_router(verify.router)
app.include_router(websocket.router)

@app.get("/")
def read_root():
    return {"message": "AI Product Verification Service Running"}
