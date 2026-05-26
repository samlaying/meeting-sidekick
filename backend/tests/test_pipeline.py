import pytest
import asyncio
from services.pipeline.meeting_pipeline import MeetingPipeline
from services.transcription.base_transcriber import BaseTranscriber
from services.analysis.base_analyzer import BaseAnalyzer
from models.transcript_segment import TranscriptSegment
from models.suggestion import SuggestionResult, SuggestionItem


class MockTranscriber(BaseTranscriber):
    async def initialize(self):
        pass

    async def transcribe(self, audio_path):
        return [TranscriptSegment(text="模拟转录结果")]

    async def transcribe_bytes(self, audio_bytes, sample_rate=16000):
        return [TranscriptSegment(text="模拟转录")]

    async def cleanup(self):
        pass


class MockAnalyzer(BaseAnalyzer):
    async def analyze(self, transcript, topic=""):
        return SuggestionResult(
            context_summary="模拟分析",
            suggestions=[SuggestionItem(type="追问", text="模拟问题")],
        )


@pytest.mark.asyncio
async def test_pipeline_start_stop():
    pipeline = MeetingPipeline(MockTranscriber(), MockAnalyzer())
    await pipeline.start(topic="测试")
    assert pipeline._is_running is True
    await pipeline.stop()
    assert pipeline._is_running is False


@pytest.mark.asyncio
async def test_pipeline_process_audio():
    pipeline = MeetingPipeline(MockTranscriber(), MockAnalyzer())
    await pipeline.start()

    sent_data = []

    async def callback(data):
        sent_data.append(data)

    pipeline.set_send_callback(callback)
    await pipeline.process_audio_chunk(b"fake audio bytes")

    assert len(pipeline.get_segments()) == 1
    assert "模拟转录" in pipeline.get_full_transcript()
    assert len(sent_data) == 1
    assert sent_data[0]["type"] == "transcript"

    await pipeline.stop()


@pytest.mark.asyncio
async def test_pipeline_request_analysis():
    pipeline = MeetingPipeline(MockTranscriber(), MockAnalyzer())
    await pipeline.start()

    sent_data = []

    async def callback(data):
        sent_data.append(data)

    pipeline.set_send_callback(callback)

    # Manually add transcript to meet the 20-char threshold
    pipeline._transcript_full = "这是一段足够长的测试对话内容用来触发分析功能"
    await pipeline.request_analysis()

    assert len(sent_data) == 1
    assert sent_data[0]["type"] == "suggestion"
    assert sent_data[0]["payload"]["context_summary"] == "模拟分析"

    await pipeline.stop()


@pytest.mark.asyncio
async def test_pipeline_not_running():
    pipeline = MeetingPipeline(MockTranscriber(), MockAnalyzer())
    await pipeline.process_audio_chunk(b"data")
    assert len(pipeline.get_segments()) == 0
