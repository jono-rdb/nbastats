# NBA Stats API

A REST API for NBA statistics built with FastAPI and PostgreSQL. Pulls data from the official NBA stats site — no third-party API key required.

## Features

- Player search and season averages
- Scoring/rebounding/assists leaders
- Team comparison (head-to-head stats)
- Game results by team and season
- API key authentication
- Rate limiting (60 req/min)

## Stack

- **FastAPI** — web framework
- **PostgreSQL** — database
- **SQLAlchemy** — ORM
- **nba_api** — NBA data source
- **slowapi** — rate limiting

## Running Locally

**Requirements:** Python 3.11+, PostgreSQL

```bash
git clone https://github.com/YOUR_USERNAME/nbastats
cd nbastats
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file (see `.env.example`):
```
DATABASE_URL=postgresql://user@localhost:5432/nbastats
API_KEYS=your-secret-key
```

Create the database and tables:
```bash
createdb nbastats
python create_tables.py
```

Sync NBA data:
```bash
python -m app.ingestion
```

Start the server:
```bash
uvicorn app.main:app --reload
```

API docs available at `http://localhost:8000/docs`

## API Reference

All endpoints require the `X-API-Key` header.

### Players

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/players/` | List players (supports `?search=`, `?team_id=`) |
| GET | `/players/{id}` | Get player by ID |
| GET | `/players/{id}/stats` | Season averages for a player |
| GET | `/players/leaders` | Top performers (`?stat=pts\|reb\|ast\|stl\|blk`) |

### Teams

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/teams/` | List all 30 teams |
| GET | `/teams/{id}` | Get team by ID |
| GET | `/teams/{id}/roster` | Team roster |
| GET | `/teams/compare` | Compare two teams (`?team1_id=&team2_id=`) |

### Games

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/games/` | List games (supports `?team_id=`, `?season=`) |
| GET | `/games/{id}` | Get game by ID |

### Example

```bash
curl -H "X-API-Key: your-key" https://your-app.railway.app/players/leaders?stat=pts
```

## Running Tests

```bash
pytest tests/ -v
```

## Deployment

Deployed on [Railway](https://railway.app). Set the following environment variables in the Railway dashboard:
- `DATABASE_URL` — provided automatically if using Railway Postgres
- `API_KEYS` — comma-separated list of valid API keys
