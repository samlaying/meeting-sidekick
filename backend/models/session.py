from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class SessionModel:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    title: str = ""
    topic: str = ""
    status: str = "active"
    started_at: datetime = field(default_factory=datetime.now)
    ended_at: datetime | None = None
    transcript_segments: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "topic": self.topic,
            "status": self.status,
            "started_at": self.started_at.isoformat(),
            "ended_at": self.ended_at.isoformat() if self.ended_at else None,
            "transcript_segments": self.transcript_segments,
            "suggestions": self.suggestions,
            "metadata": self.metadata,
        }
