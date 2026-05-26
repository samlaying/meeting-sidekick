import pytest
from models.suggestion import SuggestionItem, SuggestionResult


def test_suggestion_item():
    item = SuggestionItem(type="追问", text="有数据支撑吗？")
    assert item.type == "追问"
    assert item.text == "有数据支撑吗？"


def test_suggestion_result_to_dict():
    result = SuggestionResult(
        context_summary="讨论排期",
        suggestions=[
            SuggestionItem(type="追问", text="Q1"),
            SuggestionItem(type="补充", text="S1"),
            SuggestionItem(type="表态", text="P1"),
        ],
    )
    d = result.to_dict()
    assert d["context_summary"] == "讨论排期"
    assert len(d["suggestions"]) == 3
    assert d["suggestions"][0]["type"] == "追问"
    assert d["suggestions"][0]["text"] == "Q1"


def test_suggestion_result_defaults():
    r = SuggestionResult()
    assert r.context_summary == ""
    assert len(r.suggestions) == 0
    assert "id" in r.to_dict()


def test_prompt_build():
    from services.analysis.prompts.pm_coach_prompt import build_user_prompt
    prompt = build_user_prompt("大家好，我们讨论一下", "周会")
    assert "周会" in prompt
    assert "大家好" in prompt


def test_prompt_build_no_topic():
    from services.analysis.prompts.pm_coach_prompt import build_user_prompt
    prompt = build_user_prompt("对话内容")
    assert "对话内容" in prompt
    assert "会议主题" not in prompt


def test_analyzer_factory():
    from services.analysis.analyzer_factory import create_analyzer
    a = create_analyzer("claude")
    assert a is not None


def test_analyzer_factory_unknown():
    from services.analysis.analyzer_factory import create_analyzer
    with pytest.raises(ValueError, match="Unknown analyzer"):
        create_analyzer("nonexistent")


def test_claude_analyzer_parse_response():
    from services.analysis.claude_analyzer import ClaudeAnalyzer
    analyzer = ClaudeAnalyzer()
    raw = '''```json
    {
      "context_summary": "讨论功能排期",
      "suggestions": [
        {"type": "追问", "text": "这个需求有数据吗？"},
        {"type": "补充", "text": "上周用户反馈有提到"}
      ]
    }
    ```'''
    result = analyzer._parse_response(raw)
    assert result.context_summary == "讨论功能排期"
    assert len(result.suggestions) == 2
    assert result.suggestions[0].type == "追问"


def test_claude_analyzer_parse_invalid():
    from services.analysis.claude_analyzer import ClaudeAnalyzer
    analyzer = ClaudeAnalyzer()
    result = analyzer._parse_response("not json at all")
    assert result.context_summary == "分析完成"
    assert len(result.suggestions) == 1
