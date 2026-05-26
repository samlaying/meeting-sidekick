import logging

logger = logging.getLogger(__name__)


def has_speech(audio_bytes: bytes, threshold: float = 0.5, min_duration: float = 1.0) -> bool:
    # Placeholder VAD — in production use webrtcvad or silero-vad
    return len(audio_bytes) > 1000
