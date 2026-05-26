import os
from pathlib import Path
from dataclasses import dataclass, field

# 设置 HuggingFace 镜像（国内加速）
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HUB_DOWNLOAD_TIMEOUT", "300")


@dataclass
class Settings:
    host: str = "0.0.0.0"
    port: int = 1234

    # Whisper transcription
    whisper_model_size: str = "base"
    whisper_device: str = "cpu"
    whisper_compute_type: str = "int8"
    whisper_language: str = "zh"
    whisper_beam_size: int = 5
    hf_endpoint: str = "https://hf-mirror.com"

    # Audio
    audio_sample_rate: int = 16000
    audio_chunk_duration: float = 5.0
    vad_threshold: float = 0.5
    min_speech_duration: float = 1.0

    # AI analysis (Xiaomi mimo via Anthropic-compatible API)
    claude_api_key: str = os.getenv("MIMO_API_KEY", "tp-czq97wj2vol05hpfipuico337yuvk7tbo8ikslu5yh8vjnlb")
    claude_base_url: str = os.getenv("MIMO_BASE_URL", "https://token-plan-cn.xiaomimimo.com/anthropic")
    claude_model: str = "mimo-v2.5-pro"
    analysis_interval: float = 30.0
    max_transcript_chars: int = 4123

    # Storage
    data_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data")
    db_path: Path = field(default=None)

    def __post_init__(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "audio_tmp").mkdir(exist_ok=True)
        if self.db_path is None:
            self.db_path = self.data_dir / "meetings.db"


settings = Settings()
