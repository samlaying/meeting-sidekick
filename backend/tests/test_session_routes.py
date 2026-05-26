from datetime import datetime
from models.session import SessionModel


def test_list_sessions_empty(client):
    resp = client.get("/api/sessions")
    assert resp.status_code == 200
    data = resp.json()
    assert "sessions" in data
    assert len(data["sessions"]) == 0


def test_create_and_get_session(session_repo):
    session = SessionModel(
        title="Test Meeting",
        topic="Testing",
        status="active",
    )
    session_repo.save(session)

    found = session_repo.find_by_id(session.id)
    assert found is not None
    assert found.title == "Test Meeting"
    assert found.topic == "Testing"


def test_list_sessions(session_repo):
    for i in range(3):
        s = SessionModel(title=f"Meeting {i}", status="active")
        session_repo.save(s)

    all_sessions = session_repo.find_all()
    assert len(all_sessions) == 3


def test_delete_session(session_repo):
    session = SessionModel(title="To Delete", status="active")
    session_repo.save(session)

    session_repo.delete(session.id)
    assert session_repo.find_by_id(session.id) is None


def test_session_to_dict():
    s = SessionModel(title="Dict Test", topic="t", status="active")
    d = s.to_dict()
    assert d["title"] == "Dict Test"
    assert d["topic"] == "t"
    assert "id" in d
    assert "started_at" in d


def test_rest_get_session_not_found(client):
    resp = client.get("/api/sessions/nonexistent-id")
    assert resp.status_code == 404


def test_rest_delete_session(client, session_repo):
    session = SessionModel(title="Delete Me", status="active")
    session_repo.save(session)

    resp = client.delete(f"/api/sessions/{session.id}")
    assert resp.status_code == 200
    assert resp.json()["ok"] is True
