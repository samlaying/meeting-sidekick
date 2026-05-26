from config.settings import settings
from services.transcription.transcriber_factory import create_transcriber
from services.analysis.claude_analyzer import ClaudeAnalyzer
from services.session.sqlite_session_repo import SQLiteSessionRepo
from services.pipeline.meeting_pipeline import MeetingPipeline

_container: dict = None


def get_container() -> dict:
    global _container
    if _container is None:
        _container = _build_container()
    return _container


def _build_container() -> dict:
    transcriber = create_transcriber("faster-whisper")
    analyzer = ClaudeAnalyzer()
    session_repo = SQLiteSessionRepo()
    pipeline = MeetingPipeline(transcriber=transcriber, analyzer=analyzer)

    return {
        "transcriber": transcriber,
        "analyzer": analyzer,
        "session_repo": session_repo,
        "meeting_pipeline": pipeline,
    }


async def init_container():
    container = get_container()
    await container["transcriber"].initialize()


async def shutdown_container():
    container = get_container()
    await container["transcriber"].cleanup()


def reset_container():
    global _container
    _container = None
