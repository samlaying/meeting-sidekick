from __future__ import annotations
import json
import re
import anthropic
from models.suggestion import SuggestionResult, SuggestionItem
from services.analysis.base_analyzer import BaseAnalyzer
from services.analysis.prompts.pm_coach_prompt import (
    build_system_prompt,
    build_user_prompt,
)
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class ClaudeAnalyzer(BaseAnalyzer):

    def __init__(self):
        self._client: anthropic.Anthropic | None = None
        self._project_context: str = ""

    def set_project_context(self, context: str):
        """设置项目上下文信息"""
        self._project_context = context

    async def _ensure_client(self):
        if self._client is None:
            self._client = anthropic.Anthropic(
                api_key=settings.claude_api_key,
                base_url=settings.claude_base_url,
            )

    async def analyze(self, transcript: str, topic: str = "") -> SuggestionResult:
        await self._ensure_client()

        trimmed = transcript[-settings.max_transcript_chars:]

        system_prompt = build_system_prompt(self._project_context)

        message = self._client.messages.create(
            model=settings.claude_model,
            max_tokens=1024,
            system=system_prompt,
            messages=[{"role": "user", "content": build_user_prompt(trimmed, topic)}],
        )

        raw = self._extract_text(message)
        return self._parse_response(raw)

    def _extract_text(self, message) -> str:
        for block in message.content:
            if block.type == "text" and hasattr(block, "text") and block.text:
                return block.text
        for block in message.content:
            if block.type == "thinking" and hasattr(block, "thinking") and block.thinking:
                # Try to extract JSON from thinking block
                import re
                match = re.search(r'\{[\s\S]*\}', block.thinking)
                if match:
                    return match.group()
        for block in message.content:
            if hasattr(block, "text") and block.text:
                return block.text
        return ""

    def _parse_response(self, raw: str) -> SuggestionResult:
        try:
            match = re.search(r"\{[\s\S]*\}", raw)
            if match:
                data = json.loads(match.group())
                logger.info(f"Parsed JSON keys: {list(data.keys())}")
                suggestions = []
                for s in data.get("suggestions", []):
                    if isinstance(s, dict) and "type" in s and "text" in s:
                        suggestions.append(SuggestionItem(type=s["type"], text=s["text"]))
                return SuggestionResult(
                    context_summary=data.get("context_summary", ""),
                    suggestions=suggestions,
                )
        except Exception as e:
            logger.error(f"Parse error: {e}, raw[:300]: {raw[:300]}")

        return SuggestionResult(
            context_summary="分析完成",
            suggestions=[SuggestionItem(type="补充", text=raw[:200])],
        )
