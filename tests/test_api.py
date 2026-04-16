def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["message"] == "NBA Stats API"


def test_players_requires_auth(client):
    r = client.get("/players/")
    assert r.status_code == 401


def test_players_list(client, auth_headers):
    r = client.get("/players/?limit=5", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) <= 5


def test_players_search(client, auth_headers):
    r = client.get("/players/?search=james", headers=auth_headers)
    assert r.status_code == 200
    results = r.json()
    for p in results:
        full = (p["first_name"] + " " + p["last_name"]).lower()
        assert "james" in full


def test_player_not_found(client, auth_headers):
    r = client.get("/players/999999999", headers=auth_headers)
    assert r.status_code == 404


def test_teams_list(client, auth_headers):
    r = client.get("/teams/", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 30


def test_teams_requires_auth(client):
    r = client.get("/teams/")
    assert r.status_code == 401


def test_team_compare(client, auth_headers):
    r = client.get(
        "/teams/compare?team1_id=1610612737&team2_id=1610612738&season=2024",
        headers=auth_headers,
    )
    assert r.status_code == 200
    data = r.json()
    assert "team1" in data and "team2" in data
    assert data["team1"]["name"] == "Atlanta Hawks"
    assert data["team2"]["name"] == "Boston Celtics"


def test_leaders_pts(client, auth_headers):
    r = client.get("/players/leaders?stat=pts&season=2024", headers=auth_headers)
    assert r.status_code == 200
    data = r.json()
    assert len(data) > 0
    assert data[0]["rank"] == 1
    assert "pts" in data[0]
    # verify sorted descending
    scores = [p["pts"] for p in data]
    assert scores == sorted(scores, reverse=True)


def test_leaders_invalid_stat(client, auth_headers):
    r = client.get("/players/leaders?stat=invalid", headers=auth_headers)
    assert r.status_code == 400


def test_games_list(client, auth_headers):
    r = client.get("/games/?limit=5", headers=auth_headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)
