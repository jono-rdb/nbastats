from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app import models
from app.auth import require_api_key

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/")
def list_games(
    team_id: int = Query(None),
    season: int = Query(None),
    skip: int = 0,
    limit: int = Query(25, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(models.Game)
    if team_id:
        q = q.filter(
            (models.Game.home_team_id == team_id) |
            (models.Game.away_team_id == team_id)
        )
    if season:
        q = q.filter(models.Game.season == season)
    return q.order_by(models.Game.date.desc()).offset(skip).limit(limit).all()


@router.get("/{game_id}")
def get_game(game_id: int, db: Session = Depends(get_db)):
    game = db.query(models.Game).filter(models.Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game
