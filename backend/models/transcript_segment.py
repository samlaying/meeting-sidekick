from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class TranscriptSegment:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = ""
    text: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    is_final: bool = True
    start_sec: float = 0.0
    end_sec: float = 0.0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "text": self.text,
            "timestamp": self.timestamp.isoformat(),
            "is_final": self.is_final,
            "start_sec": self.start_sec,
            "end_sec": self.end_sec,
        }
