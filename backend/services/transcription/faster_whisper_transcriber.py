import tempfile
import subprocess
from pathlib import Path
from models.transcript_segment import TranscriptSegment
from services.transcription.base_transcriber import BaseTranscriber
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class FasterWhisperTranscriber(BaseTranscriber):

    def __init__(self):
        self._model = None

    async def initialize(self) -> None:
        try:
            from faster_whisper import WhisperModel
            logger.info(f"Loading whisper model: {settings.whisper_model_size}")
            self._model = WhisperModel(
                settings.whisper_model_size,
                device=settings.whisper_device,
                compute_type=settings.whisper_compute_type,
            )
            logger.info("Whisper model loaded successfully")
        except ImportError:
            logger.error("faster-whisper not installed! Run: pip3 install faster-whisper")
        except Exception as e:
            logger.error(f"Failed to load whisper model: {e}")
            self._model = None

    def _convert_to_wav(self, input_path: Path) -> Path:
        output_path = input_path.with_suffix('.converted.wav')
        try:
            result = subprocess.run(
                [
                    'ffmpeg', '-y', '-i', str(input_path),
                    '-ar', '16000',
                    '-ac', '1',
                    '-f', 'wav',
                    str(output_path)
                ],
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                logger.error(f"ffmpeg conversion failed: {result.stderr[:300]}")
                return input_path
            if not output_path.exists() or output_path.stat().st_size == 0:
                logger.error("ffmpeg produced empty output file")
                return input_path
            logger.info(f"Converted {input_path.name} ({input_path.stat().st_size}B) -> wav ({output_path.stat().st_size}B)")
            return output_path
        except FileNotFoundError:
            logger.error("ffmpeg not found! Install with: brew install ffmpeg")
            return input_path
        except subprocess.TimeoutExpired:
            logger.error("ffmpeg conversion timed out")
            return input_path

    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        if self._model is None:
            logger.warning("Model not loaded, skipping transcription")
            return []

        actual_path = audio_path
        converted_path = None

        # Convert non-wav formats
        if audio_path.suffix.lower() in ['.webm', '.ogg', '.m4a', '.mp4']:
            converted_path = self._convert_to_wav(audio_path)
            actual_path = converted_path

        try:
            file_size = actual_path.stat().st_size
            logger.info(f"Transcribing: {actual_path.name} ({file_size} bytes)")

            if file_size < 100:
                logger.warning(f"Audio file too small ({file_size}B), skipping")
                return []

            segments, info = self._model.transcribe(
                str(actual_path),
                language=settings.whisper_language,
                beam_size=settings.whisper_beam_size,
                vad_filter=False,
                no_speech_threshold=0.6,
                log_prob_threshold=-1.0,
                condition_on_previous_text=False,
                compression_ratio_threshold=2.4,
            )

            # Filter hallucinations: short repeated text common in whisper
            HALLUCINATIONS = {'翻译', '字幕', '订阅', '谢谢', '请订阅',
                              'Thank you.', 'Thanks for watching.',
                              'Sous-titrage ST 500', 'You'}
            results = []
            for seg in segments:
                text = seg.text.strip()
                if not text:
                    continue
                # Skip known hallucination patterns
                if text in HALLUCINATIONS:
                    logger.info(f"Filtered hallucination: {text}")
                    continue
                # Skip very short segments (< 0.3s) with common hallucination words
                if (seg.end - seg.start) < 0.3 and len(text) <= 3:
                    logger.info(f"Filtered short noise: [{seg.start:.1f}-{seg.end:.1f}] {text}")
                    continue
                results.append(TranscriptSegment(
                    text=text,
                    is_final=True,
                    start_sec=seg.start,
                    end_sec=seg.end,
                ))

            logger.info(f"Transcription done: {len(results)} segments from {actual_path.name}")
            return results
        except Exception as e:
            logger.error(f"Transcription error: {e}", exc_info=True)
            return []
        finally:
            if converted_path and converted_path != audio_path:
                converted_path.unlink(missing_ok=True)

    async def transcribe_bytes(self, audio_bytes: bytes,
                                sample_rate: int = 16000) -> list[TranscriptSegment]:
        # Detect format from magic bytes
        suffix = '.webm'
        if audio_bytes[:4] == b'RIFF':
            suffix = '.wav'
        elif audio_bytes[:4] == b'\x1a\x45\xdf\xa3':
            suffix = '.webm'
        elif audio_bytes[:4] == b'fLaC':
            suffix = '.flac'
        elif audio_bytes[:4] == b'\x00\x00\x00\x1c' or audio_bytes[:4] == b'\x00\x00\x00\x20':
            suffix = '.mp4'

        logger.info(f"Audio chunk: {len(audio_bytes)} bytes, format: {suffix}")

        if len(audio_bytes) < 100:
            logger.warning(f"Audio too small ({len(audio_bytes)}B), skipping")
            return []

        tmp_dir = settings.data_dir / "audio_tmp"
        tmp_dir.mkdir(parents=True, exist_ok=True)

        with tempfile.NamedTemporaryFile(
            suffix=suffix, delete=False, dir=tmp_dir
        ) as f:
            f.write(audio_bytes)
            tmp_path = Path(f.name)

        try:
            return await self.transcribe(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)

    async def cleanup(self) -> None:
        self._model = None
        logger.info("Whisper model released")
