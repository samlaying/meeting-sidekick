import sys
import os
import pytest

backend_dir = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.abspath(backend_dir))

from fastapi.testclient import TestClient
from config.settings import settings as app_settings
from core.container import reset_container
from services.session.sqlite_session_repo import SQLiteSessionRepo


@pytest.fixture(autouse=True)
def _isolated_db(tmp_path, monkeypatch):
    """Each test gets a fresh SQLite DB in a temp directory."""
    test_db = tmp_path / "test_meetings.db"
    test_data_dir = tmp_path / "data"
    test_data_dir.mkdir()
    (test_data_dir / "audio_tmp").mkdir()

    monkeypatch.setattr(app_settings, "db_path", test_db)
    monkeypatch.setattr(app_settings, "data_dir", test_data_dir)
    reset_container()
    yield
    reset_container()


@pytest.fixture
def client():
    """FastAPI test client — skips lifespan (model loading)."""
    from main import app
    return TestClient(app)


@pytest.fixture
def session_repo():
    return SQLiteSessionRepo(db_path=app_settings.db_path)
