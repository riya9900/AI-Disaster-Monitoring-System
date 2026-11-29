import os
import tempfile
from pathlib import Path

# Configure the app BEFORE it is imported: temporary database, known test credentials, no demo data.
_tmp = Path(tempfile.mkdtemp()) / "test.db"
os.environ.update({
    "DATABASE_URL": f"sqlite:///{_tmp}", "SECRET_KEY": "test-secret-key-for-pytest-only-0123456789",
    "ADMIN_EMAIL": "admin@test.local", "ADMIN_PASSWORD": "AdminPass123!",
    "REVIEWER_EMAIL": "rev@test.local", "REVIEWER_PASSWORD": "ReviewPass123!",
    "SEED_DEMO_DATA": "false", "ENVIRONMENT": "development", "PUBLIC_READ": "true",
})

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


def _token(client, email, password):
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture(scope="session")
def admin_headers(client):
    return _token(client, "admin@test.local", "AdminPass123!")


@pytest.fixture(scope="session")
def reviewer_headers(client):
    return _token(client, "rev@test.local", "ReviewPass123!")
