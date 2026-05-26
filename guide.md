# MeetingSidekick — 完整架构设计文档

---

## 一、系统架构总览

```
┌─────────────────────────────────────────────────────────────────────┐
│                        MacBook Air (本地运行)                        │
│                                                                     │
│  ┌──────────────────────────────┐    ┌────────────────────────────┐ │
│  │     前端 (浏览器 :4123)       │    │    后端 (FastAPI :1234)     │ │
│  │                              │    │                            │ │
│  │  Vue3 + Webpack + Pinia      │    │  Python + FastAPI          │ │
│  │                              │    │                            │ │
│  │  ┌────────────────────────┐  │    │  ┌──────────────────────┐  │ │
│  │  │  FloatingPanel.vue     │  │    │  │  routes/             │  │ │
│  │  │  (悬浮窗主体)           │  │ WS │  │  ws_meeting.py       │  │ │
│  │  │                        │◄─┼────┼──┤  session_routes.py   │  │ │
│  │  │  ┌─SuggestionList──┐   │  │    │  └────────┬─────────────┘  │ │
│  │  │  │ 追问│补充│表态   │   │  │    │           │                │ │
│  │  │  └─────────────────┘   │  │    │  ┌────────▼─────────────┐  │ │
│  │  │  ┌─ControlBar──────┐   │  │    │  │  pipeline/           │  │ │
│  │  │  │ ⏺录音  ⏸  ⏹    │   │  │    │  │  meeting_pipeline.py │  │ │
│  │  │  └─────────────────┘   │  │    │  └────────┬─────────────┘  │ │
│  │  └────────────────────────┘  │    │           │                │ │
│  │                              │    │  ┌────────▼─────────────┐  │ │
│  │  ┌────────────────────────┐  │    │  │  services/           │  │ │
│  │  │  SessionSidebar.vue    │  │HTTP│  │  ┌─transcription──┐  │  │ │
│  │  │  (历史会话列表)         │◄─┼────┼──┤  │ faster-whisper │  │  │ │
│  │  └────────────────────────┘  │    │  │  └────────────────┘  │  │ │
│  │                              │    │  │  ┌─analysis───────┐  │  │ │
│  │  ┌────────────────────────┐  │    │  │  │ Claude API     │  │  │ │
│  │  │  TranscriptStream.vue  │  │    │  │  └────────────────┘  │  │ │
│  │  │  (实时对话流)           │  │    │  │  ┌─session────────┐  │  │ │
│  │  └────────────────────────┘  │    │  │  │ SQLite 存储     │  │  │ │
│  │                              │    │  │  └────────────────┘  │  │ │
│  │  🎤 MediaRecorder API        │    │  └──────────────────────┘  │ │
│  │  (浏览器采集音频)            │    │                            │ │
│  └──────────────┬───────────────┘    └─────────────┬──────────────┘ │
│                 │          WebSocket (音频流)        │               │
│                 └───────────────────────────────────┘               │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │  data/                                                       │   │
│  │  ├── meetings.db          (SQLite - 会话记录)                │   │
│  │  └── audio/               (临时音频缓存)                     │   │
│  └──────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 二、音频模型选型（MacBook Air 适配）

### 推荐方案

| 方案 | 模型大小 | 内存占用 | 中文效果 | 延迟 | 安装难度 |
|------|---------|---------|---------|------|---------|
| **faster-whisper base** (首选) | 74MB | ~500MB | ★★★ 可用 | 快 | `pip install` |
| **faster-whisper small** | 244MB | ~1GB | ★★★★ 好 | 中等 | `pip install` |
| **mlx-whisper small** (进阶) | 244MB | ~1GB | ★★★★ 好 | 最快 | 需装 MLX |
| whisper.cpp base | 74MB | ~500MB | ★★★ 可用 | 最快 | 需编译 |

### 最终推荐

```
MVP 阶段：  faster-whisper + base 模型（零配置，5 分钟跑通）
优化阶段：  换 small 模型（中文准确率明显提升）
极限优化：  mlx-whisper（Apple Silicon 原生加速，Neural Engine）
```

### 安装命令

```bash
# 方案一：faster-whisper（推荐起步）
pip install faster-whisper

# 方案二：mlx-whisper（Apple Silicon 专属优化）
pip install mlx mlx-whisper

# 还需要 ffmpeg（音频格式转换）
brew install ffmpeg
```

---

## 三、UI 设计预览

### 悬浮窗模式（开会时使用）

```
360px × 520px
╔══════════════════════════════════════════╗
║  ⚡ MeetingSidekick            ─ □ ×    ║
╠══════════════════════════════════════════╣
║  📍 讨论中：新功能排期优先级            ║
╠══════════════════════════════════════════╣
║                                          ║
║  ▎追 问  ▎                              ║
║  ┌────────────────────────────────────┐  ║
║  │ 这个需求的目标用户画像有数据支撑吗？│  ║
║  │ 转化率预期是多少？                 │  ║
║  └────────────────────────────────────┘  ║
║                                          ║
║  ▎补 充  ▎                              ║
║  ┌────────────────────────────────────┐  ║
║  │ 上次用户调研反馈中提到过类似痛点，  │  ║
║  │ 可以作为优先级判断依据             │  ║
║  └────────────────────────────────────┘  ║
║                                          ║
║  ▎表 态  ▎                              ║
║  ┌────────────────────────────────────┐  ║
║  │ 建议先做方案 A，ROI 更高，         │  ║
║  │ 且与当前迭代目标一致               │  ║
║  └────────────────────────────────────┘  ║
║                                          ║
╠══════════════════════════════════════════╣
║  🔴 录音中  03:24      ⏸ 暂停   ⏹ 结束  ║
╚══════════════════════════════════════════╝
```

### 完整面板模式（含侧边栏）

```
880px × 580px
╔════════════════════════════════════════════════════════════════════════════╗
║  ⚡ MeetingSidekick                            ─ □ ×                     ║
╠═════════════════╦══════════════════════════════════════════════════════════╣
║                 ║                                                          ║
║  SESSIONS       ║  实时对话                      PM 建议                  ║
║                 ║                                                          ║
║  ● 进行中       ║  ┌──────────────────────┐    ┌────────────────────────┐ ║
║  ┌────────────┐ ║  │ 张三: 需求优先级要   │    │ 📍 讨论：功能排期      │ ║
║  │> 今日产品例│ ║  │ 调高一些...          │    ├────────────────────────┤ ║
║  │  会  03:24 │ ║  ├──────────────────────┤    │ 💬 追问                │ ║
║  └────────────┘ ║  │ 李四: 对，但资源有限 │    │ 这个需求有数据支撑吗？ │ ║
║                 ║  │ ...                  │    │                        │ ║
║  ▸ 历史记录     ║  ├──────────────────────┤    │ 💡 补充                │ ║
║  ├ 03-25 周会   ║  │ 张三: 那先做A模块    │    │ 上周用户反馈里有提到   │ ║
║  ├ 03-22 评审   ║  │                      │    │                        │ ║
║  ├ 03-20 需求   ║  │                      │    │ ✅ 表态                │ ║
║  ├ 03-18 复盘   ║  │                      │    │ A和B的依赖要先梳理    │ ║
║                 ║  │                      │    │                        │ ║
║                 ║  └──────────────────────┘    └────────────────────────┘ ║
║                 ║                                                          ║
╠═════════════════╩══════════════════════════════════════════════════════════╣
║  🔴 录音中  12:34               📊 话题：功能优先级     ⏸ 暂停    ⏹ 结束  ║
╚════════════════════════════════════════════════════════════════════════════╝
```

---

## 四、后端架构（Python / FastAPI）

### 4.1 目录结构

```
meeting-sidekick-backend/
│
├── main.py                              # 应用入口，组装所有路由
├── config/
│   ├── __init__.py
│   └── settings.py                      # 全局配置（端口、模型路径、API Key）
│
├── core/
│   ├── __init__.py
│   ├── container.py                     # 简易依赖注入容器
│   └── events.py                        # 事件总线（服务间解耦通信）
│
├── models/                              # 纯数据模型（无业务逻辑）
│   ├── __init__.py
│   ├── session.py                       # Session 数据类
│   ├── transcript_segment.py            # 转录片段数据类
│   └── suggestion.py                    # 建议数据类
│
├── services/                            # 业务服务层（每个服务独立、可替换）
│   ├── __init__.py
│   │
│   ├── audio/                           # 音频处理服务
│   │   ├── __init__.py
│   │   ├── audio_converter.py           # 音频格式转换 (webm → wav)
│   │   └── vad_service.py              # 语音活动检测
│   │
│   ├── transcription/                   # 转录服务（可替换实现）
│   │   ├── __init__.py
│   │   ├── base_transcriber.py          # 抽象基类
│   │   ├── faster_whisper_transcriber.py # faster-whisper 实现
│   │   └── transcriber_factory.py       # 工厂：根据配置创建转录器
│   │
│   ├── analysis/                        # AI 分析服务（可替换实现）
│   │   ├── __init__.py
│   │   ├── base_analyzer.py             # 抽象基类
│   │   ├── claude_analyzer.py           # Claude API 实现
│   │   ├── prompts/
│   │   │   ├── __init__.py
│   │   │   └── pm_coach_prompt.py       # PM 教练 Prompt 模板
│   │   └── analyzer_factory.py          # 工厂
│   │
│   ├── session/                         # 会话管理服务
│   │   ├── __init__.py
│   │   ├── session_manager.py           # 会话 CRUD 逻辑
│   │   └── sqlite_session_repo.py       # SQLite 存储实现
│   │
│   └── pipeline/                        # 编排层（串联所有服务）
│       ├── __init__.py
│       └── meeting_pipeline.py          # 会议主流程编排
│
├── routes/                              # 路由层（只做协议转换，不含业务逻辑）
│   ├── __init__.py
│   ├── ws_meeting.py                    # WebSocket 端点
│   ├── session_routes.py                # REST 会话接口
│   └── health.py                        # 健康检查
│
├── data/                                # 数据存储目录
│   ├── meetings.db                      # SQLite 数据库
│   └── audio_tmp/                       # 临时音频缓存
│
└── requirements.txt
```

### 4.2 核心代码

#### `config/settings.py` — 全局配置

```python
from pathlib import Path
from dataclasses import dataclass, field


@dataclass
class Settings:
    # 服务端口
    host: str = "0.0.0.0"
    port: int = 1234

    # 转录配置
    whisper_model_size: str = "base"       # base / small / medium
    whisper_device: str = "cpu"            # cpu / cuda
    whisper_compute_type: str = "int8"     # int8 / float16 / float32
    whisper_language: str = "zh"
    whisper_beam_size: int = 5

    # 音频配置
    audio_sample_rate: int = 16000
    audio_chunk_duration: float = 5.0      # 每几秒发送一次音频
    vad_threshold: float = 0.5             # 语音检测阈值
    min_speech_duration: float = 1.0       # 最短有效语音长度(秒)

    # AI 分析配置
    claude_api_key: str = ""
    claude_model: str = "claude-haiku-4-20250414"
    analysis_interval: float = 30.0        # 每几秒自动分析一次
    max_transcript_chars: int = 4123       # 送给 Claude 的最大字数

    # 存储配置
    data_dir: Path = field(default_factory=lambda: Path(__file__).parent.parent / "data")
    db_path: Path = field(default=None)

    def __post_init__(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "audio_tmp").mkdir(exist_ok=True)
        if self.db_path is None:
            self.db_path = self.data_dir / "meetings.db"


settings = Settings()
```

#### `core/events.py` — 事件总线（服务间解耦）

```python
from typing import Callable, Any
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class EventBus:
    """轻量事件总线：服务之间通过事件通信，互不直接依赖"""

    def __init__(self):
        self._handlers: dict[str, list[Callable]] = defaultdict(list)

    def on(self, event_name: str, handler: Callable):
        self._handlers[event_name].append(handler)

    def off(self, event_name: str, handler: Callable):
        self._handlers[event_name].remove(handler)

    def emit(self, event_name: str, data: Any = None):
        for handler in self._handlers.get(event_name, []):
            try:
                handler(data)
            except Exception as e:
                logger.error(f"Event handler error [{event_name}]: {e}")


# 全局单例
event_bus = EventBus()


# 事件名常量
class Events:
    AUDIO_CHUNK_RECEIVED = "audio_chunk_received"
    TRANSCRIPT_READY = "transcript_ready"
    SUGGESTION_READY = "suggestion_ready"
    SESSION_STARTED = "session_started"
    SESSION_STOPPED = "session_stopped"
    ANALYSIS_REQUESTED = "analysis_requested"
```

#### `models/transcript_segment.py` — 转录片段数据模型

```python
from dataclasses import dataclass, field
from datetime import datetime
import uuid


@dataclass
class TranscriptSegment:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = ""
    text: str = ""
    timestamp: datetime = field(default_factory=datetime.now)
    is_final: bool = True
    start_sec: float = 0.0
    end_sec: float = 0.0

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "text": self.text,
            "timestamp": self.timestamp.isoformat(),
            "is_final": self.is_final,
            "start_sec": self.start_sec,
            "end_sec": self.end_sec,
        }
```

#### `models/suggestion.py` — 建议数据模型

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal
import uuid


@dataclass
class SuggestionItem:
    type: Literal["追问", "补充", "表态"] = "补充"
    text: str = ""


@dataclass
class SuggestionResult:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    session_id: str = ""
    context_summary: str = ""
    suggestions: list[SuggestionItem] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "session_id": self.session_id,
            "context_summary": self.context_summary,
            "suggestions": [
                {"type": s.type, "text": s.text}
                for s in self.suggestions
            ],
            "timestamp": self.timestamp.isoformat(),
        }
```

#### `services/transcription/base_transcriber.py` — 转录抽象基类

```python
from abc import ABC, abstractmethod
from pathlib import Path
from models.transcript_segment import TranscriptSegment


class BaseTranscriber(ABC):
    """转录服务抽象接口 — 可替换为任何实现"""

    @abstractmethod
    async def initialize(self) -> None:
        """加载模型，初始化资源"""
        pass

    @abstractmethod
    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        """转录音频文件，返回片段列表"""
        pass

    @abstractmethod
    async def transcribe_bytes(self, audio_bytes: bytes,
                                sample_rate: int = 16000) -> list[TranscriptSegment]:
        """转录音频字节流（避免写临时文件）"""
        pass

    @abstractmethod
    async def cleanup(self) -> None:
        """释放资源"""
        pass
```

#### `services/transcription/faster_whisper_transcriber.py` — Whisper 实现

```python
import asyncio
import tempfile
from pathlib import Path
from faster_whisper import WhisperModel
from models.transcript_segment import TranscriptSegment
from services.transcription.base_transcriber import BaseTranscriber
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class FasterWhisperTranscriber(BaseTranscriber):

    def __init__(self):
        self._model: WhisperModel | None = None

    async def initialize(self) -> None:
        logger.info(f"Loading whisper model: {settings.whisper_model_size}")
        self._model = WhisperModel(
            settings.whisper_model_size,
            device=settings.whisper_device,
            compute_type=settings.whisper_compute_type,
        )
        logger.info("Whisper model loaded")

    async def transcribe(self, audio_path: Path) -> list[TranscriptSegment]:
        segments, info = self._model.transcribe(
            str(audio_path),
            language=settings.whisper_language,
            beam_size=settings.whisper_beam_size,
            vad_filter=True,
        )
        results = []
        for seg in segments:
            results.append(TranscriptSegment(
                text=seg.text.strip(),
                is_final=True,
                start_sec=seg.start,
                end_sec=seg.end,
            ))
        return results

    async def transcribe_bytes(self, audio_bytes: bytes,
                                sample_rate: int = 16000) -> list[TranscriptSegment]:
        # 写入临时文件（faster-whisper 需要文件路径）
        with tempfile.NamedTemporaryFile(
            suffix=".wav", delete=False, dir=settings.data_dir / "audio_tmp"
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
```

#### `services/transcription/transcriber_factory.py` — 工厂

```python
from services.transcription.base_transcriber import BaseTranscriber
from services.transcription.faster_whisper_transcriber import FasterWhisperTranscriber


_TRANSCRIBER_REGISTRY: dict[str, type[BaseTranscriber]] = {
    "faster-whisper": FasterWhisperTranscriber,
}


def create_transcriber(engine: str = "faster-whisper") -> BaseTranscriber:
    cls = _TRANSCRIBER_REGISTRY.get(engine)
    if cls is None:
        raise ValueError(f"Unknown transcriber engine: {engine}")
    return cls()
```

#### `services/analysis/base_analyzer.py` — 分析抽象基类

```python
from abc import ABC, abstractmethod
from models.suggestion import SuggestionResult


class BaseAnalyzer(ABC):

    @abstractmethod
    async def analyze(self, transcript: str, topic: str = "") -> SuggestionResult:
        """分析对话内容，返回建议"""
        pass
```

#### `services/analysis/prompts/pm_coach_prompt.py` — Prompt 模板

```python
PM_COACH_SYSTEM_PROMPT = """你是一个资深产品经理的实时会议教练。

用户是一名产品经理，正在参加线下会议。你的任务是根据会议实时对话，
告诉他现在可以说什么。

## 规则

1. 对话文字可能有语音识别错误，要根据语境理解真实含义
2. 你的建议必须**具体、可直接说出口**，不要抽象建议
3. 严格分为三类，每类最多 2 条，总共不超过 4 条：
   - 【追问】别人说得模糊时，提出澄清性问题
   - 【补充】从产品/用户/数据角度补充别人没想到的点
   - 【表态】给出你的判断、立场或行动建议
4. 语气自然，像聪明同事在耳边小声提醒
5. 每条建议不超过 2 句话
6. 如果对话内容太少或没有实质性讨论，返回空建议

## 输出格式（严格 JSON）

{
  "context_summary": "当前在讨论什么（一句话概括）",
  "suggestions": [
    { "type": "追问", "text": "具体内容" },
    { "type": "补充", "text": "具体内容" },
    { "type": "表态", "text": "具体内容" }
  ]
}
"""


def build_user_prompt(transcript: str, topic: str = "") -> str:
    parts = []
    if topic:
        parts.append(f"会议主题：{topic}")
    parts.append("以下是会议实时对话转录：\n")
    parts.append(transcript)
    return "\n".join(parts)
```

#### `services/analysis/claude_analyzer.py` — Claude 实现

```python
import json
import anthropic
from models.suggestion import SuggestionResult, SuggestionItem
from services.analysis.base_analyzer import BaseAnalyzer
from services.analysis.prompts.pm_coach_prompt import (
    PM_COACH_SYSTEM_PROMPT,
    build_user_prompt,
)
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class ClaudeAnalyzer(BaseAnalyzer):

    def __init__(self):
        self._client: anthropic.Anthropic | None = None

    async def _ensure_client(self):
        if self._client is None:
            self._client = anthropic.Anthropic(api_key=settings.claude_api_key)

    async def analyze(self, transcript: str, topic: str = "") -> SuggestionResult:
        await self._ensure_client()

        # 截取最近的内容
        trimmed = transcript[-settings.max_transcript_chars:]

        message = self._client.messages.create(
            model=settings.claude_model,
            max_tokens=500,
            system=PM_COACH_SYSTEM_PROMPT,
            messages=[{"role": "user", "content": build_user_prompt(trimmed, topic)}],
        )

        raw = message.content[0].text
        return self._parse_response(raw)

    def _parse_response(self, raw: str) -> SuggestionResult:
        try:
            match = __import__("re").search(r"\{[\s\S]*\}", raw)
            if match:
                data = json.loads(match.group())
                return SuggestionResult(
                    context_summary=data.get("context_summary", ""),
                    suggestions=[
                        SuggestionItem(type=s["type"], text=s["text"])
                        for s in data.get("suggestions", [])
                    ],
                )
        except Exception as e:
            logger.error(f"Parse error: {e}")

        return SuggestionResult(
            context_summary="分析完成",
            suggestions=[SuggestionItem(type="补充", text=raw[:200])],
        )
```

#### `services/session/sqlite_session_repo.py` — SQLite 存储

```python
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from models.session import SessionModel
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class SQLiteSessionRepo:
    """会话持久化 — SQLite 实现"""

    def __init__(self, db_path: Path = None):
        self._db_path = db_path or settings.db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    topic TEXT DEFAULT '',
                    status TEXT DEFAULT 'active',
                    started_at TEXT NOT NULL,
                    ended_at TEXT,
                    transcript_segments TEXT DEFAULT '[]',
                    suggestions TEXT DEFAULT '[]',
                    metadata TEXT DEFAULT '{}'
                );
            """)

    def save(self, session: SessionModel):
        with self._get_conn() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO sessions
                (id, title, topic, status, started_at, ended_at,
                 transcript_segments, suggestions, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                session.id, session.title, session.topic, session.status,
                session.started_at.isoformat(),
                session.ended_at.isoformat() if session.ended_at else None,
                json.dumps(session.transcript_segments, ensure_ascii=False),
                json.dumps(session.suggestions, ensure_ascii=False),
                json.dumps(session.metadata, ensure_ascii=False),
            ))

    def find_by_id(self, session_id: str) -> SessionModel | None:
        with self._get_conn() as conn:
            row = conn.execute(
                "SELECT * FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if row is None:
                return None
            return self._row_to_model(row)

    def find_all(self, limit: int = 50, offset: int = 0) -> list[SessionModel]:
        with self._get_conn() as conn:
            rows = conn.execute(
                "SELECT * FROM sessions ORDER BY started_at DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
            return [self._row_to_model(r) for r in rows]

    def delete(self, session_id: str):
        with self._get_conn() as conn:
            conn.execute("DELETE FROM sessions WHERE id = ?", (session_id,))

    def _row_to_model(self, row) -> SessionModel:
        return SessionModel(
            id=row["id"],
            title=row["title"],
            topic=row["topic"],
            status=row["status"],
            started_at=datetime.fromisoformat(row["started_at"]),
            ended_at=datetime.fromisoformat(row["ended_at"]) if row["ended_at"] else None,
            transcript_segments=json.loads(row["transcript_segments"]),
            suggestions=json.loads(row["suggestions"]),
            metadata=json.loads(row["metadata"]),
        )
```

#### `services/pipeline/meeting_pipeline.py` — 核心编排

```python
import asyncio
import io
import wave
import numpy as np
from datetime import datetime
from models.transcript_segment import TranscriptSegment
from models.suggestion import SuggestionResult
from services.transcription.base_transcriber import BaseTranscriber
from services.analysis.base_analyzer import BaseAnalyzer
from core.events import event_bus, Events
from config.settings import settings
import logging

logger = logging.getLogger(__name__)


class MeetingPipeline:
    """
    会议主流程编排器 — 只负责串联，不含具体实现

    流程：
    音频字节 → 转录 → 积累文字 → 定时分析 → 推送建议
    """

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
        self._send_callback = None  # WebSocket 发送回调

    def set_send_callback(self, callback):
        """设置 WebSocket 推送回调"""
        self._send_callback = callback

    async def start(self, topic: str = ""):
        self._is_running = True
        self._transcript_full = ""
        self._segments = []
        self._topic = topic
        # 启动定时分析任务
        self._analysis_task = asyncio.create_task(self._auto_analyze_loop())
        logger.info(f"Pipeline started, topic: {topic}")

    async def stop(self):
        self._is_running = False
        if self._analysis_task:
            self._analysis_task.cancel()
        logger.info("Pipeline stopped")

    async def process_audio_chunk(self, audio_bytes: bytes):
        """处理一段音频（主入口）"""
        if not self._is_running:
            return

        # 1. 转录
        new_segments = await self._transcriber.transcribe_bytes(
            audio_bytes, sample_rate=settings.audio_sample_rate
        )

        # 2. 积累
        for seg in new_segments:
            seg.session_id = ""
            self._segments.append(seg)
            self._transcript_full += seg.text + " "

        # 3. 推送转录结果给前端
        if self._send_callback and new_segments:
            await self._send_callback({
                "type": "transcript",
                "payload": {
                    "segments": [s.to_dict() for s in new_segments],
                    "full_text": self._transcript_full,
                },
            })

    async def _auto_analyze_loop(self):
        """定时分析循环"""
        while self._is_running:
            await asyncio.sleep(settings.analysis_interval)
            if len(self._transcript_full) > 50:
                await self._run_analysis()

    async def request_analysis(self):
        """手动触发分析"""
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
```

#### `routes/ws_meeting.py` — WebSocket 路由

```python
import asyncio
import json
import base64
import io
import wave
import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from core.container import get_container
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.websocket("/ws/meeting")
async def meeting_ws(websocket: WebSocket):
    await websocket.accept()
    container = get_container()
    pipeline = container["meeting_pipeline"]

    # 设置推送回调
    async def send_to_client(data: dict):
        try:
            await websocket.send_json(data)
        except Exception:
            pass

    pipeline.set_send_callback(send_to_client)

    try:
        while True:
            message = await websocket.receive_json()

            msg_type = message.get("type")

            if msg_type == "start_meeting":
                topic = message.get("payload", {}).get("topic", "")
                await pipeline.start(topic=topic)
                await websocket.send_json({
                    "type": "status",
                    "payload": {"state": "recording", "message": "会议已开始"},
                })

            elif msg_type == "stop_meeting":
                await pipeline.stop()
                await websocket.send_json({
                    "type": "status",
                    "payload": {
                        "state": "stopped",
                        "transcript": pipeline.get_full_transcript(),
                    },
                })

            elif msg_type == "audio_chunk":
                # 接收 base64 编码的音频数据
                audio_b64 = message.get("data", "")
                audio_bytes = base64.b64decode(audio_b64)
                # 异步处理，不阻塞 WebSocket 接收
                asyncio.create_task(pipeline.process_audio_chunk(audio_bytes))

            elif msg_type == "request_suggestion":
                asyncio.create_task(pipeline.request_analysis())
                await websocket.send_json({
                    "type": "status",
                    "payload": {"message": "正在分析..."},
                })

    except WebSocketDisconnect:
        logger.info("Client disconnected")
        await pipeline.stop()
```

#### `routes/session_routes.py` — REST 会话路由

```python
from fastapi import APIRouter, HTTPException
from core.container import get_container

router = APIRouter(prefix="/api/sessions", tags=["sessions"])


@router.get("")
async def list_sessions(limit: int = 50, offset: int = 0):
    repo = get_container()["session_repo"]
    sessions = repo.find_all(limit=limit, offset=offset)
    return {"sessions": [s.to_dict() for s in sessions]}


@router.get("/{session_id}")
async def get_session(session_id: str):
    repo = get_container()["session_repo"]
    session = repo.find_by_id(session_id)
    if session is None:
        raise HTTPException(404, "Session not found")
    return session.to_dict()


@router.delete("/{session_id}")
async def delete_session(session_id: str):
    repo = get_container()["session_repo"]
    repo.delete(session_id)
    return {"ok": True}
```

#### `core/container.py` — 依赖注入容器

```python
from config.settings import settings
from services.transcription.transcriber_factory import create_transcriber
from services.analysis.claude_analyzer import ClaudeAnalyzer
from services.session.sqlite_session_repo import SQLiteSessionRepo
from services.pipeline.meeting_pipeline import MeetingPipeline

_container: dict = None


def get_container() -> dict:
    global _container
    if _container is None:
        _container = _build_container()
    return _container


def _build_container() -> dict:
    # 创建各服务实例
    transcriber = create_transcriber("faster-whisper")
    analyzer = ClaudeAnalyzer()
    session_repo = SQLiteSessionRepo()
    pipeline = MeetingPipeline(transcriber=transcriber, analyzer=analyzer)

    return {
        "transcriber": transcriber,
        "analyzer": analyzer,
        "session_repo": session_repo,
        "meeting_pipeline": pipeline,
    }


async def init_container():
    """应用启动时初始化所有服务"""
    container = get_container()
    await container["transcriber"].initialize()


async def shutdown_container():
    """应用关闭时释放资源"""
    container = get_container()
    await container["transcriber"].cleanup()
```

#### `main.py` — 应用入口

```python
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import ws_meeting, session_routes, health
from core.container import init_container, shutdown_container
from config.settings import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(name)s] %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_container()
    yield
    await shutdown_container()


app = FastAPI(title="MeetingSidekick", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4123"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ws_meeting.router)
app.include_router(session_routes.router)
app.include_router(health.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.host, port=settings.port, reload=True)
```

#### `requirements.txt`

```
fastapi==0.115.0
uvicorn[standard]==0.30.0
websockets==12.0
anthropic==0.40.0
faster-whisper==1.1.0
numpy>=1.24.0
pydub>=0.25.1
```

---

## 五、前端架构（Vue 3 + Webpack）

### 5.1 目录结构

```
meeting-sidekick-frontend/
│
├── public/
│   ├── index.html
│   └── favicon.ico
│
├── src/
│   ├── main.js                          # Vue 应用入口
│   ├── App.vue                          # 根组件
│   │
│   ├── router/                          # 路由
│   │   └── index.js
│   │
│   ├── api/                             # 接口层（原子化，每个模块独立）
│   │   ├── http.js                      # Axios 实例（拦截器、基地址）
│   │   ├── ws-client.js                 # WebSocket 客户端（连接管理）
│   │   ├── session-api.js               # 会话 REST 接口
│   │   └── meeting-ws.js                # 会议 WebSocket 消息协议
│   │
│   ├── composables/                     # 逻辑组合（Vue 3 hooks）
│   │   ├── useAudioCapture.js           # 麦克风采集
│   │   ├── useMeeting.js                # 会议状态管理
│   │   ├── useSuggestions.js            # 建议列表管理
│   │   ├── useTranscript.js             # 实时转录管理
│   │   └── useSession.js                # 会话 CRUD
│   │
│   ├── stores/                          # Pinia 状态管理
│   │   ├── meeting-store.js             # 会议全局状态
│   │   └── session-store.js             # 会话全局状态
│   │
│   ├── components/                      # 原子化组件
│   │   │
│   │   ├── atoms/                       # 最小单元
│   │   │   ├── BaseButton.vue           # 通用按钮
│   │   │   ├── BaseIcon.vue             # 图标
│   │   │   ├── BaseBadge.vue            # 标签
│   │   │   ├── PulseDot.vue             # 脉冲圆点（录音状态）
│   │   │   └── TypingDots.vue           # 打字动画（分析中）
│   │   │
│   │   ├── molecules/                   # 原子组合
│   │   │   ├── SuggestionCard.vue       # 单条建议卡片
│   │   │   ├── TranscriptLine.vue       # 单行转录文字
│   │   │   ├── MeetingTimer.vue         # 录音计时器
│   │   │   ├── ControlBar.vue           # 底部控制栏
│   │   │   └── ContextHeader.vue        # 话题摘要头部
│   │   │
│   │   ├── organisms/                   # 复杂区块
│   │   │   ├── FloatingPanel.vue        # 悬浮窗主体
│   │   │   ├── SuggestionList.vue       # 建议列表
│   │   │   ├── TranscriptStream.vue     # 实时对话流
│   │   │   ├── SessionSidebar.vue       # 会话侧边栏
│   │   │   └── HistoryList.vue          # 历史记录列表
│   │   │
│   │   └── templates/                   # 页面级布局
│   │       ├── MeetingView.vue          # 会议主页面
│   │       └── HistoryView.vue          # 历史查看页面
│   │
│   ├── utils/                           # 工具函数
│   │   ├── audio.js                     # 音频格式转换
│   │   ├── time.js                      # 时间格式化
│   │   └── storage.js                   # localStorage 封装
│   │
│   └── assets/
│       └── styles/
│           ├── variables.css            # CSS 变量
│           ├── reset.css                # 样式重置
│           └── global.css               # 全局样式
│
├── webpack.config.js                    # 构建配置
├── .eslintrc.js                         # 规范配置
├── babel.config.js                      # 语法降级
└── package.json
```

### 5.2 核心代码

#### `package.json`

```json
{
  "name": "meeting-sidekick-frontend",
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "webpack serve --mode development",
    "build": "webpack --mode production",
    "lint": "eslint src/"
  },
  "dependencies": {
    "vue": "^3.4.0",
    "vue-router": "^4.3.0",
    "pinia": "^2.1.0",
    "axios": "^1.7.0"
  },
  "devDependencies": {
    "webpack": "^5.90.0",
    "webpack-cli": "^5.1.0",
    "webpack-dev-server": "^5.0.0",
    "html-webpack-plugin": "^5.6.0",
    "vue-loader": "^17.4.0",
    "@vue/compiler-sfc": "^3.4.0",
    "css-loader": "^6.10.0",
    "style-loader": "^3.3.0",
    "babel-loader": "^9.1.0",
    "@babel/core": "^7.24.0",
    "@babel/preset-env": "^7.24.0",
    "eslint": "^8.57.0"
  }
}
```

#### `webpack.config.js`

```javascript
import path from 'path';
import { fileURLToPath } from 'url';
import HtmlWebpackPlugin from 'html-webpack-plugin';
import { VueLoaderPlugin } from 'vue-loader';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

export default {
  entry: './src/main.js',
  output: {
    filename: 'bundle.[contenthash:8].js',
    path: path.resolve(__dirname, 'dist'),
    clean: true,
  },
  resolve: {
    extensions: ['.js', '.vue', '.json'],
    alias: {
      '@': path.resolve(__dirname, 'src'),
    },
  },
  module: {
    rules: [
      { test: /\.vue$/, use: 'vue-loader' },
      {
        test: /\.js$/,
        exclude: /node_modules/,
        use: 'babel-loader',
      },
      {
        test: /\.css$/,
        use: ['style-loader', 'css-loader'],
      },
    ],
  },
  plugins: [
    new VueLoaderPlugin(),
    new HtmlWebpackPlugin({
      template: './public/index.html',
    }),
  ],
  devServer: {
    hot: true,
    port: 4123,
    proxy: {
      '/api': 'http://localhost:1234',
      '/ws': {
        target: 'ws://localhost:1234',
        ws: true,
      },
    },
  },
};
```

#### `src/main.js`

```javascript
import { createApp } from 'vue';
import { createPinia } from 'pinia';
import router from './router/index.js';
import App from './App.vue';
import './assets/styles/reset.css';
import './assets/styles/variables.css';
import './assets/styles/global.css';

const app = createApp(App);
app.use(createPinia());
app.use(router);
app.mount('#app');
```

#### `src/api/ws-client.js` — WebSocket 客户端（原子化模块）

```javascript
/**
 * WebSocket 连接管理器 — 只负责连接，不关心消息内容
 */

class WSClient {
  constructor(url) {
    this._url = url;
    this._ws = null;
    this._listeners = new Map();
    this._reconnectTimer = null;
    this._reconnectDelay = 1000;
  }

  connect() {
    this._ws = new WebSocket(this._url);

    this._ws.onopen = () => {
      this._emit('_connected');
      this._reconnectDelay = 1000;
    };

    this._ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        this._emit(data.type, data.payload);
        this._emit('_message', data);
      } catch (e) {
        console.error('WS parse error:', e);
      }
    };

    this._ws.onclose = () => {
      this._emit('_disconnected');
      this._scheduleReconnect();
    };

    this._ws.onerror = (err) => {
      this._emit('_error', err);
    };
  }

  send(type, payload = {}) {
    if (this._ws?.readyState === WebSocket.OPEN) {
      this._ws.send(JSON.stringify({ type, ...payload }));
    }
  }

  on(event, handler) {
    if (!this._listeners.has(event)) {
      this._listeners.set(event, []);
    }
    this._listeners.get(event).push(handler);
    return () => this.off(event, handler);
  }

  off(event, handler) {
    const list = this._listeners.get(event);
    if (list) {
      const idx = list.indexOf(handler);
      if (idx !== -1) list.splice(idx, 1);
    }
  }

  disconnect() {
    clearTimeout(this._reconnectTimer);
    this._ws?.close();
  }

  _emit(event, data) {
    (this._listeners.get(event) || []).forEach((fn) => fn(data));
  }

  _scheduleReconnect() {
    this._reconnectTimer = setTimeout(() => {
      this._reconnectDelay = Math.min(this._reconnectDelay * 2, 10000);
      this.connect();
    }, this._reconnectDelay);
  }
}

// 单例
const wsClient = new WSClient(
  `ws://${window.location.hostname}:1234/ws/meeting`
);

export default wsClient;
```

#### `src/api/meeting-ws.js` — 会议消息协议（原子化模块）

```javascript
/**
 * 会议 WebSocket 消息协议 — 只负责消息的发送/接收格式
 * 不关心连接管理（那是 ws-client 的事）
 */

import wsClient from './ws-client.js';

export function startMeeting(topic = '') {
  wsClient.send('start_meeting', { payload: { topic } });
}

export function stopMeeting() {
  wsClient.send('stop_meeting');
}

export function sendAudioChunk(base64Audio) {
  wsClient.send('audio_chunk', { data: base64Audio });
}

export function requestSuggestion() {
  wsClient.send('request_suggestion');
}

export function onTranscript(handler) {
  return wsClient.on('transcript', handler);
}

export function onSuggestion(handler) {
  return wsClient.on('suggestion', handler);
}

export function onStatus(handler) {
  return wsClient.on('status', handler);
}

export function connectMeeting() {
  wsClient.connect();
}

export function disconnectMeeting() {
  wsClient.disconnect();
}
```

#### `src/composables/useAudioCapture.js` — 麦克风采集

```javascript
/**
 * 麦克风采集 Composable
 * 职责：采集麦克风音频 → 切片 → base64 编码 → 回调
 */

import { ref, onUnmounted } from 'vue';

export function useAudioCapture({ onChunk, chunkInterval = 5000 } = {}) {
  const isCapturing = ref(false);
  const error = ref(null);

  let mediaRecorder = null;
  let chunks = [];

  async function start() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          sampleRate: 16000,
          channelCount: 1,
          echoCancellation: true,
          noiseSuppression: true,
        },
      });

      mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus',
      });

      mediaRecorder.ondataavailable = async (e) => {
        if (e.data.size > 0) {
          chunks.push(e.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const blob = new Blob(chunks, { type: 'audio/webm' });
        chunks = [];

        // 转 base64
        const reader = new FileReader();
        reader.onloadend = () => {
          const base64 = reader.result.split(',')[1];
          onChunk?.(base64);
        };
        reader.readAsDataURL(blob);

        // 如果还在录音，立即开始下一段
        if (isCapturing.value && mediaRecorder?.state !== 'recording') {
          mediaRecorder.start();
          scheduleStop();
        }
      };

      mediaRecorder.start();
      isCapturing.value = true;
      scheduleStop();
    } catch (err) {
      error.value = err.message;
      console.error('Audio capture error:', err);
    }
  }

  function scheduleStop() {
    setTimeout(() => {
      if (mediaRecorder?.state === 'recording') {
        mediaRecorder.stop();
      }
    }, chunkInterval);
  }

  function stop() {
    isCapturing.value = false;
    if (mediaRecorder?.state === 'recording') {
      mediaRecorder.stop();
    }
    mediaRecorder?.stream.getTracks().forEach((t) => t.stop());
    mediaRecorder = null;
    chunks = [];
  }

  onUnmounted(stop);

  return { isCapturing, error, start, stop };
}
```

#### `src/composables/useMeeting.js` — 会议逻辑组合

```javascript
import { ref, computed } from 'vue';
import {
  startMeeting as wsStart,
  stopMeeting as wsStop,
  sendAudioChunk,
  requestSuggestion,
  onTranscript,
  onSuggestion,
  onStatus,
  connectMeeting,
  disconnectMeeting,
} from '@/api/meeting-ws.js';
import { useAudioCapture } from './useAudioCapture.js';
import { useTranscript } from './useTranscript.js';
import { useSuggestions } from './useSuggestions.js';

export function useMeeting() {
  const state = ref('idle');       // idle | recording | paused
  const topic = ref('');
  const duration = ref(0);
  const latestStatus = ref('');

  const transcript = useTranscript();
  const suggestions = useSuggestions();

  const { isCapturing, start: startAudio, stop: stopAudio } = useAudioCapture({
    onChunk: (base64) => sendAudioChunk(base64),
    chunkInterval: 5000,
  });

  let durationTimer = null;

  // 监听服务端推送
  onTranscript((data) => {
    transcript.addSegments(data.segments);
  });

  onSuggestion((data) => {
    suggestions.addSuggestion(data);
  });

  onStatus((data) => {
    latestStatus.value = data.message || '';
  });

  async function start(topicText = '') {
    topic.value = topicText;
    transcript.clear();
    suggestions.clear();
    duration.value = 0;

    connectMeeting();
    // 等连接建立
    setTimeout(() => {
      wsStart(topicText);
      startAudio();
      state.value = 'recording';

      durationTimer = setInterval(() => {
        duration.value++;
      }, 1000);
    }, 500);
  }

  function stop() {
    wsStop();
    stopAudio();
    state.value = 'idle';
    clearInterval(durationTimer);
  }

  function togglePause() {
    if (state.value === 'recording') {
      stopAudio();
      state.value = 'paused';
    } else if (state.value === 'paused') {
      startAudio();
      state.value = 'recording';
    }
  }

  return {
    state,
    topic,
    duration,
    latestStatus,
    isRecording: computed(() => state.value === 'recording'),
    isPaused: computed(() => state.value === 'paused'),
    segments: transcript.segments,
    fullText: transcript.fullText,
    suggestions: suggestions.items,
    latestContext: suggestions.latestContext,
    start,
    stop,
    togglePause,
    requestSuggestion: () => requestSuggestion(),
  };
}
```

#### `src/components/atoms/PulseDot.vue`

```vue
<template>
  <span class="pulse-dot" :class="{ active: active }" />
</template>

<script setup>
defineProps({
  active: { type: Boolean, default: false },
});
</script>

<style scoped>
.pulse-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #555;
  transition: background 0.3s;
}

.pulse-dot.active {
  background: #ef4444;
  animation: pulse 1.5s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.6); }
  50% { box-shadow: 0 0 0 6px rgba(239, 68, 68, 0); }
}
</style>
```

#### `src/components/molecules/SuggestionCard.vue`

```vue
<template>
  <div class="suggestion-card" :style="{ '--type-color': typeColor }">
    <span class="suggestion-type">{{ type }}</span>
    <p class="suggestion-text">{{ text }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  type: { type: String, required: true },
  text: { type: String, required: true },
});

const typeColor = computed(() => {
  const map = { '追问': '#f59e0b', '补充': '#3b82f6', '表态': '#10b981' };
  return map[props.type] || '#888';
});
</script>

<style scoped>
.suggestion-card {
  background: var(--surface);
  border-radius: 8px;
  padding: 12px 14px;
  border-left: 3px solid var(--type-color);
  margin-bottom: 10px;
  transition: transform 0.2s ease;
}

.suggestion-card:hover {
  transform: translateX(2px);
}

.suggestion-type {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--type-color);
}

.suggestion-text {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-primary);
  margin: 4px 0 0;
}
</style>
```

#### `src/components/organisms/FloatingPanel.vue`

```vue
<template>
  <div class="floating-panel" :class="{ expanded: isExpanded }">
    <!-- 头部 -->
    <header class="panel-header">
      <span class="header-title">⚡ MeetingSidekick</span>
      <div class="header-actions">
        <BaseButton variant="ghost" size="sm" @click="$emit('toggle-expand')">
          {{ isExpanded ? '⊟' : '⊞' }}
        </BaseButton>
      </div>
    </header>

    <!-- 话题摘要 -->
    <ContextHeader v-if="latestContext" :summary="latestContext" />

    <!-- 建议列表 -->
    <div class="panel-body">
      <SuggestionList :suggestions="suggestions" />
    </div>

    <!-- 底部控制栏 -->
    <ControlBar
      :state="state"
      :duration="duration"
      @start="$emit('start')"
      @stop="$emit('stop')"
      @pause="$emit('pause')"
      @request-suggestion="$emit('request-suggestion')"
    />
  </div>
</template>

<script setup>
import BaseButton from '@/components/atoms/BaseButton.vue';
import ContextHeader from '@/components/molecules/ContextHeader.vue';
import SuggestionList from '@/components/organisms/SuggestionList.vue';
import ControlBar from '@/components/molecules/ControlBar.vue';

defineProps({
  state: { type: String, default: 'idle' },
  duration: { type: Number, default: 0 },
  suggestions: { type: Array, default: () => [] },
  latestContext: { type: String, default: '' },
  isExpanded: { type: Boolean, default: false },
});

defineEmits(['start', 'stop', 'pause', 'request-suggestion', 'toggle-expand']);
</script>

<style scoped>
.floating-panel {
  width: 360px;
  height: 520px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  font-family: var(--font-body);
  transition: width 0.3s ease, height 0.3s ease;
}

.floating-panel.expanded {
  width: 880px;
  height: 580px;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
}

.header-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 0.02em;
}

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}
</style>
```

#### `src/stores/meeting-store.js`

```javascript
import { defineStore } from 'pinia';
import { useMeeting } from '@/composables/useMeeting.js';

export const useMeetingStore = defineStore('meeting', () => {
  const meeting = useMeeting();

  return {
    // state
    state: meeting.state,
    topic: meeting.topic,
    duration: meeting.duration,
    segments: meeting.segments,
    suggestions: meeting.suggestions,
    latestContext: meeting.latestContext,
    isRecording: meeting.isRecording,
    isPaused: meeting.isPaused,

    // actions
    start: meeting.start,
    stop: meeting.stop,
    togglePause: meeting.togglePause,
    requestSuggestion: meeting.requestSuggestion,
  };
});
```

#### `src/assets/styles/variables.css`

```css
:root {
  --bg: #0c0c0c;
  --surface: #161616;
  --surface-hover: #1c1c1c;
  --border: #252525;

  --text-primary: #e8e4de;
  --text-secondary: #8a8580;
  --text-muted: #555;

  --accent: #f59e0b;
  --accent-subtle: rgba(245, 158, 11, 0.1);

  --type-ask: #f59e0b;
  --type-add: #3b82f6;
  --type-stance: #10b981;

  --danger: #ef4444;
  --success: #10b981;

  --font-display: 'DM Serif Display', 'Noto Serif SC', serif;
  --font-body: 'DM Mono', 'LXGW WenKai', monospace;

  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
}
```

---

## 六、WebSocket 通信协议

### 客户端 → 服务端

```json
// 开始会议
{ "type": "start_meeting", "payload": { "topic": "产品需求评审" } }

// 停止会议
{ "type": "stop_meeting" }

// 音频数据（每 5 秒一次）
{ "type": "audio_chunk", "data": "<base64 编码的 webm 音频>" }

// 手动请求分析
{ "type": "request_suggestion" }
```

### 服务端 → 客户端

```json
// 实时转录结果
{
  "type": "transcript",
  "payload": {
    "segments": [
      { "id": "...", "text": "我觉得这个需求...", "start_sec": 1.2, "end_sec": 4.5 }
    ],
    "full_text": "完整对话文字..."
  }
}

// AI 建议
{
  "type": "suggestion",
  "payload": {
    "id": "...",
    "context_summary": "讨论功能排期优先级",
    "suggestions": [
      { "type": "追问", "text": "这个需求有数据支撑吗？" },
      { "type": "补充", "text": "上周用户反馈有提到" },
      { "type": "表态", "text": "建议先做方案A" }
    ],
    "timestamp": "2025-03-26T10:30:00"
  }
}

// 状态通知
{
  "type": "status",
  "payload": { "state": "recording", "message": "会议进行中" }
}
```

---

## 七、后端服务依赖关系图

```
routes/ws_meeting.py
  │
  │  调用
  ▼
services/pipeline/meeting_pipeline.py
  │
  ├──► services/transcription/
  │      base_transcriber.py (抽象)
  │      ├── faster_whisper_transcriber.py (实现)
  │      └── transcriber_factory.py (工厂)
  │
  ├──► services/analysis/
  │      base_analyzer.py (抽象)
  │      ├── claude_analyzer.py (实现)
  │      ├── analyzer_factory.py (工厂)
  │      └── prompts/pm_coach_prompt.py (模板)
  │
  ├──► core/events.py (事件总线)
  │
  └──► config/settings.py (配置)

routes/session_routes.py
  │
  └──► services/session/
         session_manager.py
         sqlite_session_repo.py (实现)

替换示例：
  create_transcriber("faster-whisper")  →  FasterWhisperTranscriber
  create_transcriber("mlx-whisper")     →  MlxWhisperTranscriber (新增)
  只需新增一个实现文件，注册到 factory，其余代码零改动
```

---

## 八、开发路线（按天）

| 天数 | 后端 | 前端 | 产出 |
|------|------|------|------|
| **Day 1** | FastAPI 骨架 + 健康检查路由 | Vue3 + Webpack 项目初始化 + 空页面 | 前后端分别跑起来 |
| **Day 2** | Whisper 转录服务 + 单元测试 | `ws-client.js` + `useAudioCapture.js` | 麦克风采集并发送音频 |
| **Day 3** | WebSocket 路由 + 音频接收 | `PulseDot` + `ControlBar` + `FloatingPanel` | 能看到录音状态 |
| **Day 4** | 音频→转录全链路跑通 | `TranscriptLine` + 实时显示 | 说话能看到文字出现 |
| **Day 5** | Claude 分析服务 + Pipeline 串联 | `SuggestionCard` + `SuggestionList` | 建议能显示出来 |
| **Day 6** | SQLite 会话存储 + REST 接口 | `SessionSidebar` + `HistoryList` | 能看历史记录 |
| **Day 7** | 联调 + 用真实会议测试 | 悬浮窗样式打磨 + 脉冲动画 | **可用的 MVP** |

---

## 九、启动命令

```bash
# 后端
cd meeting-sidekick-backend
pip install -r requirements.txt
python main.py
# → http://localhost:1234

# 前端
cd meeting-sidekick-frontend
npm install
npm run dev
# → http://localhost:4123
```

---


# 调用的模型
小米：key：
tp-czq97wj2vol05hpfipuico337yuvk7tbo8ikslu5yh8vjnlb
mino
模型
mimo-v2.5-pro
专属 Base URL
兼容 OpenAI 接口协议：
https://token-plan-cn.xiaomimimo.com/v1
兼容 Anthropic 接口协议：
https://token-plan-cn.xiaomimimo.com/anthropic
# 先用curl 测试，模型名称都是小写
这套架构的核心设计原则就一句话：**每个模块只做一件事，做好自己的事，通过抽象接口和事件总线与其他模块通信**。



