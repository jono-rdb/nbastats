from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db import get_db
from app import models
from app.schemas import TeamOut, PlayerOut
from app.auth import require_api_key
from typing import List

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/", response_model=List[TeamOut])
def list_teams(db: Session = Depends(get_db)):
    return db.query(models.Team).all()


@router.get("/compare")
def compare_teams(
    team1_id: int = Query(...),
    team2_id: int = Query(...),
    season: int = Query(2024),
    db: Session = Depends(get_db),
):
    def team_stats(team_id: int):
        team = db.query(models.Team).filter(models.Team.id == team_id).first()
        if not team:
            raise HTTPException(status_code=404, detail=f"Team {team_id} not found")

        rows = (
            db.query(func.avg(models.StatLine.pts), func.avg(models.StatLine.reb),
                     func.avg(models.StatLine.ast), func.avg(models.StatLine.stl),
                     func.avg(models.StatLine.blk))
            .join(models.Player, models.Player.id == models.StatLine.player_id)
            .filter(models.Player.team_id == team_id, models.StatLine.season == season)
            .first()
        )

        def r(v):
            return round(float(v), 1) if v else 0.0

        return {
            "team_id": team_id,
            "name": team.full_name,
            "season": season,
            "pts": r(rows[0]),
            "reb": r(rows[1]),
            "ast": r(rows[2]),
            "stl": r(rows[3]),
            "blk": r(rows[4]),
        }

    return {"team1": team_stats(team1_id), "team2": team_stats(team2_id)}


@router.get("/{team_id}", response_model=TeamOut)
def get_team(team_id: int, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team


@router.get("/{team_id}/roster", response_model=List[PlayerOut])
def get_roster(team_id: int, db: Session = Depends(get_db)):
    team = db.query(models.Team).filter(models.Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return db.query(models.Player).filter(models.Player.team_id == team_id).all()
