import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

import db


@pytest.fixture(autouse=True)
def temp_db(tmp_path, monkeypatch):
    db_path = tmp_path / "test_fleet.db"
    monkeypatch.setattr(db, "DB_FILE", db_path)
    db.init_db()
    yield
