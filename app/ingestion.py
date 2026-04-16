import time
from sqlalchemy.orm import Session
from app.db import SessionLocal
from app import models

from nba_api.stats.static import teams as static_teams, players as static_players
from nba_api.stats.endpoints import leaguegamefinder, playergamelog, commonallplayers


def sync_teams(db: Session):
    print("Syncing teams...")
    all_teams = static_teams.get_teams()
    for t in all_teams:
        if db.query(models.Team).filter(models.Team.id == t["id"]).first():
            continue
        db.add(models.Team(
            id=t["id"],
            name=t["nickname"],
            full_name=t["full_name"],
            abbreviation=t["abbreviation"],
            city=t["city"],
            conference=None,
            division=None,
        ))
    db.commit()
    print(f"  {len(all_teams)} teams synced.")


def sync_players(db: Session):
    print("Syncing players (active) with team assignments...")
    from nba_api.stats.endpoints import commonallplayers
    resp = commonallplayers.CommonAllPlayers(is_only_current_season=1, league_id="00", season="2024-25")
    time.sleep(1)
    df = resp.get_data_frames()[0]

    added = 0
    for _, row in df.iterrows():
        pid = int(row["PERSON_ID"])
        team_id = int(row["TEAM_ID"]) if row["TEAM_ID"] and int(row["TEAM_ID"]) != 0 else None
        existing = db.query(models.Player).filter(models.Player.id == pid).first()
        if existing:
            existing.team_id = team_id
        else:
            parts = str(row["DISPLAY_FIRST_LAST"]).split(" ", 1)
            db.add(models.Player(
                id=pid,
                first_name=parts[0],
                last_name=parts[1] if len(parts) > 1 else "",
                team_id=team_id,
            ))
            added += 1
    db.commit()
    print(f"  {added} players added, team assignments updated.")


def sync_games(db: Session, season: str = "2024-25"):
    print(f"Syncing games for {season}...")
    finder = leaguegamefinder.LeagueGameFinder(season_nullable=season, league_id_nullable="00")
    time.sleep(1)
    df = finder.get_data_frames()[0]
    # Each row is one team's side of a game — deduplicate by game_id
    seen = set()
    count = 0
    for _, row in df.iterrows():
        game_id = int(row["GAME_ID"])
        if game_id in seen:
            continue
        seen.add(game_id)
        if db.query(models.Game).filter(models.Game.id == game_id).first():
            continue
        db.add(models.Game(
            id=game_id,
            date=str(row["GAME_DATE"])[:10],
            season=2024,
            status="Final",
            home_team_id=None,
            away_team_id=None,
            home_team_score=None,
            away_team_score=None,
        ))
        count += 1
    db.commit()
    print(f"  {count} games synced.")


def sync_player_stats(db: Session, player_id: int, season: str = "2024-25"):
    from nba_api.stats.endpoints import playergamelog
    log = playergamelog.PlayerGameLog(player_id=player_id, season=season)
    time.sleep(0.6)
    df = log.get_data_frames()[0]
    count = 0
    for _, row in df.iterrows():
        stat_id = str(player_id) + "_" + str(row["Game_ID"])
        if db.query(models.StatLine).filter(models.StatLine.id == str(stat_id)).first():
            continue
        db.add(models.StatLine(
            id=stat_id,
            player_id=player_id,
            game_id=int(row["Game_ID"]),
            season=2024,
            min=str(row.get("MIN", "")),
            pts=float(row.get("PTS", 0) or 0),
            reb=float(row.get("REB", 0) or 0),
            ast=float(row.get("AST", 0) or 0),
            stl=float(row.get("STL", 0) or 0),
            blk=float(row.get("BLK", 0) or 0),
            fg_pct=float(row.get("FG_PCT", 0) or 0),
            fg3_pct=float(row.get("FG3_PCT", 0) or 0),
            ft_pct=float(row.get("FT_PCT", 0) or 0),
            turnover=float(row.get("TOV", 0) or 0),
        ))
        count += 1
    db.commit()
    return count


def sync_all_stats(db: Session, season: str = "2024-25", limit: int = 50):
    print(f"Syncing stats for top {limit} players...")
    players = db.query(models.Player).limit(limit).all()
    total = 0
    for i, player in enumerate(players):
        try:
            n = sync_player_stats(db, player.id, season)
            total += n
            if i % 10 == 0:
                print(f"  {i}/{limit} players done ({total} stat lines so far)...")
        except Exception as e:
            db.rollback()
            print(f"  Skipping player {player_id}: {e}")
    print(f"  {total} stat lines synced.")


def run_full_sync():
    db = SessionLocal()
    try:
        sync_teams(db)
        sync_players(db)
        sync_games(db)
        sync_all_stats(db, limit=50)
        print("Sync complete.")
    finally:
        db.close()


if __name__ == "__main__":
    run_full_sync()
