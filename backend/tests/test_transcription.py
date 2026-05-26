import pytest
from models.transcript_segment import TranscriptSegment


def test_transcript_segment_to_dict():
    seg = TranscriptSegment(
        session_id="abc",
        text="Hello world",
        start_sec=1.0,
        end_sec=3.5,
    )
    d = seg.to_dict()
    assert d["text"] == "Hello world"
    assert d["session_id"] == "abc"
    assert d["start_sec"] == 1.0
    assert d["end_sec"] == 3.5
    assert d["is_final"] is True


def test_transcript_segment_defaults():
    seg = TranscriptSegment()
    assert seg.text == ""
    assert seg.is_final is True
    assert seg.start_sec == 0.0
    assert "id" in seg.to_dict()


@pytest.mark.asyncio
async def test_transcriber_factory():
    from services.transcription.transcriber_factory import create_transcriber
    t = create_transcriber("faster-whisper")
    assert t is not None


def test_transcriber_factory_unknown():
    from services.transcription.transcriber_factory import create_transcriber
    with pytest.raises(ValueError, match="Unknown transcriber"):
        create_transcriber("nonexistent")
