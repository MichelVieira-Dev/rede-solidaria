from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.database import Database
from app.main import app, get_db


@pytest.fixture
def db(tmp_path):
    database = Database(tmp_path / "teste.db")
    database.init()
    return database


@pytest.fixture
def conn(db):
    connection = db.connect()
    yield connection
    connection.close()


@pytest.fixture
def client(db):
    def override():
        connection = db.connect()
        try:
            yield connection
        finally:
            connection.close()

    app.dependency_overrides[get_db] = override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
