from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.database import engine, Base
from app.api import auth, agent, x_auth, topics, drafts, logs
from app.scheduler.engine import start_scheduler


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (use Alembic for production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_scheduler()
    yield
    # Cleanup on shutdown


app = FastAPI(
    title="NicheTrend Agent API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://your-frontend.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/auth", tags=["Auth"])
app.include_router(agent.router, prefix="/api/agent", tags=["Agent"])
app.include_router(x_auth.router, prefix="/api/x", tags=["X Integration"])
app.include_router(topics.router, prefix="/api/topics", tags=["Topics"])
app.include_router(drafts.router, prefix="/api/drafts", tags=["Drafts"])
app.include_router(logs.router, prefix="/api/logs", tags=["Logs"])


@app.get("/health")
async def health():
    return {"status": "healthy"}
