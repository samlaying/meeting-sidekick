from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal
import uuid


@dataclass
class SuggestionItem:
    type: Literal["追问", "补充", "表态"] = "补充"
    text: str = ""


@dataclass
class SuggestionResult:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = ""
    context_summary: str = ""
    suggestions: list[SuggestionItem] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "context_summary": self.context_summary,
            "suggestions": [
                {"type": s.type, "text": s.text}
                for s in self.suggestions
            ],
            "timestamp": self.timestamp.isoformat(),
        }
