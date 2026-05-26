from typing import Callable, Any
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class EventBus:

    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)

    def on(self, event_name: str, handler: Callable):
        self._handlers[event_name].append(handler)

    def off(self, event_name: str, handler: Callable):
        self._handlers[event_name].remove(handler)

    def emit(self, event_name: str, data: Any = None):
        for handler in self._handlers.get(event_name, []):
            try:
                handler(data)
            except Exception as e:
                logger.error(f"Event handler error [{event_name}]: {e}")


event_bus = EventBus()


class Events:
    AUDIO_CHUNK_RECEIVED = "audio_chunk_received"
    TRANSCRIPT_READY = "transcript_ready"
    SUGGESTION_READY = "suggestion_ready"
    SESSION_STARTED = "session_started"
    SESSION_STOPPED = "session_stopped"
    ANALYSIS_REQUESTED = "analysis_requested"
