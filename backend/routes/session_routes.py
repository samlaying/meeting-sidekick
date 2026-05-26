from fastapi import APIRouter, HTTPException
from core.container import get_container

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.get("")
async def list_sessions(limit: int = 50, offset: int = 0):
    repo = get_container()["session_repo"]
    sessions = repo.find_all(limit=limit, offset=offset)
    return {"sessions": [s.to_dict() for s in sessions]}


@router.get("/{session_id}")
async def get_session(session_id: str):
    repo = get_container()["session_repo"]
    session = repo.find_by_id(session_id)
    if session is None:
        raise HTTPException(404, "Session not found")
    return session.to_dict()


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    repo = get_container()["session_repo"]
    repo.delete(session_id)
    return {"ok": True}
