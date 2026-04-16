from sqlalchemy import Column, Integer, BigInteger, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.db import Base


class Team(Base):
    __tablename__ = "teams"

    id = Column(BigInteger, primary_key=True)
    name = Column(String, nullable=False)
    full_name = Column(String)
    abbreviation = Column(String)
    city = Column(String)
    conference = Column(String)
    division = Column(String)

    players = relationship("Player", back_populates="team")
    home_games = relationship("Game", foreign_keys="Game.home_team_id", back_populates="home_team")
    away_games = relationship("Game", foreign_keys="Game.away_team_id", back_populates="away_team")


class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    position = Column(String)
    height = Column(String)
    weight = Column(String)
    jersey_number = Column(String)
    college = Column(String)
    country = Column(String)
    team_id = Column(BigInteger, ForeignKey("teams.id"), nullable=True)

    team = relationship("Team", back_populates="players")
    stats = relationship("StatLine", back_populates="player")


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True)
    date = Column(Date, nullable=False)
    season = Column(Integer)
    status = Column(String)
    home_team_id = Column(BigInteger, ForeignKey("teams.id"))
    away_team_id = Column(BigInteger, ForeignKey("teams.id"))
    home_team_score = Column(Integer)
    away_team_score = Column(Integer)

    home_team = relationship("Team", foreign_keys=[home_team_id], back_populates="home_games")
    away_team = relationship("Team", foreign_keys=[away_team_id], back_populates="away_games")
    stats = relationship("StatLine", back_populates="game")


class StatLine(Base):
    __tablename__ = "stat_lines"

    id = Column(String, primary_key=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    game_id = Column(Integer, ForeignKey("games.id"))
    season = Column(Integer)
    min = Column(String)
    pts = Column(Float)
    reb = Column(Float)
    ast = Column(Float)
    stl = Column(Float)
    blk = Column(Float)
    fg_pct = Column(Float)
    fg3_pct = Column(Float)
    ft_pct = Column(Float)
    turnover = Column(Float)

    player = relationship("Player", back_populates="stats")
    game = relationship("Game", back_populates="stats")
