from abc import ABC, abstractmethod
from models.suggestion import SuggestionResult


class BaseAnalyzer(ABC):

    def set_project_context(self, context: str):
        """设置项目上下文信息（可选实现）"""
        pass

    @abstractmethod
    async def analyze(self, transcript: str, topic: str = "") -> SuggestionResult:
        pass
