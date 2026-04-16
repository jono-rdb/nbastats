from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.db import get_db
from app import models
from app.schemas import PlayerOut
from app.auth import require_api_key
from typing import List

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/", response_model=List[PlayerOut])
def list_players(
    search: str = Query(None, description="Search by name"),
    team_id: int = Query(None),
    skip: int = 0,
    limit: int = Query(25, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(models.Player)
    if search:
        q = q.filter(
            (models.Player.first_name.ilike(f"%{search}%")) |
            (models.Player.last_name.ilike(f"%{search}%"))
        )
    if team_id:
        q = q.filter(models.Player.team_id == team_id)
    return q.offset(skip).limit(limit).all()


@router.get("/leaders", response_model=List[dict])
def get_leaders(
    stat: str = Query("pts", description="Stat to rank by: pts, reb, ast, stl, blk"),
    season: int = Query(2024),
    limit: int = Query(10, le=50),
    db: Session = Depends(get_db),
):
    allowed = {"pts", "reb", "ast", "stl", "blk"}
    if stat not in allowed:
        raise HTTPException(status_code=400, detail=f"stat must be one of {allowed}")

    col = getattr(models.StatLine, stat)

    rows = (
        db.query(
            models.Player.id,
            models.Player.first_name,
            models.Player.last_name,
            func.avg(col).label("avg"),
            func.count(models.StatLine.id).label("games"),
        )
        .join(models.StatLine, models.StatLine.player_id == models.Player.id)
        .filter(models.StatLine.season == season)
        .group_by(models.Player.id, models.Player.first_name, models.Player.last_name)
        .order_by(desc("avg"))
        .limit(limit)
        .all()
    )

    return [
        {
            "rank": i + 1,
            "player_id": r.id,
            "name": f"{r.first_name} {r.last_name}",
            "games_played": r.games,
            stat: round(float(r.avg), 1),
        }
        for i, r in enumerate(rows)
    ]


@router.get("/{player_id}", response_model=PlayerOut)
def get_player(player_id: int, db: Session = Depends(get_db)):
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player


@router.get("/{player_id}/stats")
def get_player_stats(
    player_id: int,
    season: int = Query(None),
    db: Session = Depends(get_db),
):
    player = db.query(models.Player).filter(models.Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")

    q = db.query(models.StatLine).filter(models.StatLine.player_id == player_id)
    if season:
        q = q.filter(models.StatLine.season == season)

    stats = q.all()
    if not stats:
        return {"player_id": player_id, "season": season, "averages": None}

    count = len(stats)
    averages = {
        "games_played": count,
        "pts": round(sum(s.pts or 0 for s in stats) / count, 1),
        "reb": round(sum(s.reb or 0 for s in stats) / count, 1),
        "ast": round(sum(s.ast or 0 for s in stats) / count, 1),
        "stl": round(sum(s.stl or 0 for s in stats) / count, 1),
        "blk": round(sum(s.blk or 0 for s in stats) / count, 1),
    }
    return {"player_id": player_id, "season": season, "averages": averages}
