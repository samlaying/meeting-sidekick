from services.analysis.base_analyzer import BaseAnalyzer
from services.analysis.claude_analyzer import ClaudeAnalyzer


_ANALYZER_REGISTRY: dict[str, type[BaseAnalyzer]] = {
    "claude": ClaudeAnalyzer,
}


def create_analyzer(engine: str = "claude") -> BaseAnalyzer:
    cls = _ANALYZER_REGISTRY.get(engine)
    if cls is None:
        raise ValueError(f"Unknown analyzer engine: {engine}")
    return cls()
