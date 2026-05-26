from __future__ import annotations
import asyncio
from models.transcript_segment import TranscriptSegment
from models.suggestion import SuggestionResult
from services.transcription.base_transcriber import BaseTranscriber
from services.analysis.base_analyzer import BaseAnalyzer
from core.events import event_bus, Events
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class MeetingPipeline:

    def __init__(
        self,
        transcriber: BaseTranscriber,
        analyzer: BaseAnalyzer,
    ):
        self._transcriber = transcriber
        self._analyzer = analyzer

        self._is_running = False
        self._transcript_full: str = ""
        self._segments: list[TranscriptSegment] = []
        self._topic: str = ""
        self._analysis_task: asyncio.Task | None = None
        self._debounce_task: asyncio.Task | None = None
        self._send_callback = None

    def set_send_callback(self, callback):
        self._send_callback = callback

    async def start(self, topic: str = ""):
        self._is_running = True
        self._transcript_full = ""
        self._segments = []
        self._topic = topic
        logger.info(f"Pipeline started, topic: {topic}")

    async def stop(self):
        self._is_running = False
        if self._debounce_task:
            self._debounce_task.cancel()
        logger.info("Pipeline stopped")

    async def process_audio_chunk(self, audio_bytes: bytes):
        if not self._is_running:
            return

        new_segments = await self._transcriber.transcribe_bytes(
            audio_bytes, sample_rate=settings.audio_sample_rate
        )

        # Deduplicate: skip segments whose text matches recent ones
        unique_segments = []
        recent_texts = [s.text for s in self._segments[-5:]]  # last 5 segments
        for seg in new_segments:
            seg.session_id = ""
            if seg.text not in recent_texts:
                unique_segments.append(seg)
                self._segments.append(seg)
                self._transcript_full += seg.text + " "
            else:
                logger.info(f"Duplicated segment skipped: {seg.text}")

        if self._send_callback and unique_segments:
            await self._send_callback({
                "type": "transcript",
                "payload": {
                    "segments": [s.to_dict() for s in unique_segments],
                    "full_text": self._transcript_full,
                },
            })
            # Trigger real-time analysis with debounce
            if len(self._transcript_full) > 20:
                self._schedule_analysis()

    def _schedule_analysis(self):
        if self._debounce_task:
            self._debounce_task.cancel()
        self._debounce_task = asyncio.create_task(self._debounced_analyze())

    async def _debounced_analyze(self):
        try:
            await asyncio.sleep(3)  # Wait 3s after last speech
            if self._is_running and len(self._transcript_full) > 20:
                await self._run_analysis()
        except asyncio.CancelledError:
            pass

    async def request_analysis(self):
        if len(self._transcript_full) > 20:
            await self._run_analysis()

    async def _run_analysis(self):
        try:
            result = await self._analyzer.analyze(
                self._transcript_full, self._topic
            )
            if self._send_callback:
                await self._send_callback({
                    "type": "suggestion",
                    "payload": result.to_dict(),
                })
            event_bus.emit(Events.SUGGESTION_READY, result)
        except Exception as e:
            logger.error(f"Analysis error: {e}")

    def get_full_transcript(self) -> str:
        return self._transcript_full

    def get_segments(self) -> list[TranscriptSegment]:
        return self._segments
