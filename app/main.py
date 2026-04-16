from fastapi import FastAPI, Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.routers import players, teams, games
from app.auth import require_api_key

limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])

app = FastAPI(title="NBA Stats API", version="0.1.0")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.include_router(
    players.router, prefix="/players", tags=["players"],
    dependencies=[],
)
app.include_router(
    teams.router, prefix="/teams", tags=["teams"],
    dependencies=[],
)
app.include_router(
    games.router, prefix="/games", tags=["games"],
    dependencies=[],
)


@app.get("/")
def root():
    return {"message": "NBA Stats API", "docs": "/docs"}
