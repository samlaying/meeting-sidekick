from services.transcription.base_transcriber import BaseTranscriber
from services.transcription.faster_whisper_transcriber import FasterWhisperTranscriber


_TRANSCRIBER_REGISTRY: dict[str, type[BaseTranscriber]] = {
    "faster-whisper": FasterWhisperTranscriber,
}


def create_transcriber(engine: str = "faster-whisper") -> BaseTranscriber:
    cls = _TRANSCRIBER_REGISTRY.get(engine)
    if cls is None:
        raise ValueError(f"Unknown transcriber engine: {engine}")
    return cls()
