import os
os.environ["API_KEYS"] = "test-key"
os.environ["DATABASE_URL"] = os.environ.get("DATABASE_URL", "postgresql://rdbjaer@localhost:5432/nbastats")

import pytest
from fastapi.testclient import TestClient
from app.main import app

@pytest.fixture
def client():
    return TestClient(app)

@pytest.fixture
def auth_headers():
    return {"X-API-Key": "test-key"}
