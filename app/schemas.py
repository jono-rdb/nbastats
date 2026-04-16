from pydantic import BaseModel
from typing import Optional


class TeamOut(BaseModel):
    id: int
    name: str
    full_name: Optional[str]
    abbreviation: Optional[str]
    city: Optional[str]
    conference: Optional[str]
    division: Optional[str]

    model_config = {"from_attributes": True}


class PlayerOut(BaseModel):
    id: int
    first_name: str
    last_name: str
    position: Optional[str]
    height: Optional[str]
    weight: Optional[str]
    jersey_number: Optional[str]
    college: Optional[str]
    country: Optional[str]
    team_id: Optional[int]

    model_config = {"from_attributes": True}


class GameOut(BaseModel):
    id: int
    date: Optional[str]
    season: Optional[int]
    status: Optional[str]
    home_team_id: Optional[int]
    away_team_id: Optional[int]
    home_team_score: Optional[int]
    away_team_score: Optional[int]

    model_config = {"from_attributes": True}
