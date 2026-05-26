import subprocess
import tempfile
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def convert_webm_to_wav(input_bytes: bytes, sample_rate: int = 16000) -> bytes:
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as inp:
        inp.write(input_bytes)
        inp_path = inp.name

    out_path = inp_path.replace(".webm", ".wav")

    try:
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", inp_path,
                "-ar", str(sample_rate),
                "-ac", "1",
                "-f", "wav",
                out_path,
            ],
            capture_output=True,
            check=True,
        )
        return Path(out_path).read_bytes()
    except FileNotFoundError:
        logger.warning("ffmpeg not found, returning raw bytes")
        return input_bytes
    finally:
        Path(inp_path).unlink(missing_ok=True)
        Path(out_path).unlink(missing_ok=True)
