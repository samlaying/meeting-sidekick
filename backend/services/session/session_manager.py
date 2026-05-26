from __future__ import annotations
from datetime import datetime
from models.session import SessionModel


class SessionManager:

    def __init__(self, repo):
        self._repo = repo

    def create_session(self, title: str = "", topic: str = "") -> SessionModel:
        session = SessionModel(
            title=title or f"会议 {datetime.now().strftime('%m-%d %H:%M')}",
            topic=topic,
            status="active",
        )
        self._repo.save(session)
        return session

    def stop_session(self, session_id: str, transcript: str = "") -> SessionModel | None:
        session = self._repo.find_by_id(session_id)
        if session is None:
            return None
        session.status = "stopped"
        session.ended_at = datetime.now()
        if transcript:
            session.metadata["transcript"] = transcript
        self._repo.save(session)
        return session

    def get_session(self, session_id: str) -> SessionModel | None:
        return self._repo.find_by_id(session_id)

    def list_sessions(self, limit: int = 50, offset: int = 0) -> list[SessionModel]:
        return self._repo.find_all(limit=limit, offset=offset)

    def delete_session(self, session_id: str):
        self._repo.delete(session_id)
