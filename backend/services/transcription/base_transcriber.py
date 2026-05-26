from abc import ABC, abstractmethod
from pathlib import Path
from models.transcript_segment import TranscriptSegment


class BaseTranscriber(ABC):

    @abstractmethod
    async def initialize(self) -> None:
        pass

    @abstractmethod
    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        pass

    @abstractmethod
    async def transcribe_bytes(self, audio_bytes: bytes,
                                sample_rate: int = 16000) -> list[TranscriptSegment]:
        pass

    @abstractmethod
    async def cleanup(self) -> None:
        pass
