# MeetingSidekick - Product Requirements Document

## 1. Product Overview

MeetingSidekick is a real-time AI meeting assistant that captures microphone
audio, transcribes speech using local Whisper model, and provides actionable
suggestions via AI (Xiaomi mimo-v2.5-pro) during meetings.

```
+------------------------------------------------------------------+
|                      MeetingSidekick                              |
|                                                                  |
|   +----------+     +-----------+     +-----------+               |
|   | Browser  |---->| Whisper   |---->| mimo AI   |               |
|   | Mic      |     | Local STT |     | Suggest   |               |
|   +----------+     +-----------+     +-----------+               |
|        |                |                  |                     |
|        v                v                  v                     |
|   +--------------------------------------------------+          |
|   |              Real-time Floating Panel             |          |
|   |  +--------+  +------------+  +-----------+       |          |
|   |  |Transcr |  | AI Suggest |  | Control   |       |          |
|   |  |  ipts  |  |   ions     |  |   Bar     |       |          |
|   |  +--------+  +------------+  +-----------+       |          |
|   +--------------------------------------------------+          |
+------------------------------------------------------------------+
```

## 2. Target Users

Product managers, team leads, and meeting participants who need real-time
coaching suggestions during meetings.

## 3. Core Features

### 3.1 Real-time Speech Transcription

```
  User speaks          Browser            Backend             UI
  ============    ===============    ===============    ==============
       |                |                  |                |
       |   MediaRecorder |                  |                |
       |---webm/opus---->|                  |                |
       |                |   WebSocket      |                |
       |                |---audio_chunk--->|                |
       |                |                  | whisper        |
       |                |                  | transcribe     |
       |                |   transcript     |                |
       |                |<---segments------|                |
       |                |                  |                |
       |                |                  |    render      |
       |                |                  |--------------->|
       |                |                  |                |
```

- Browser captures mic audio via MediaRecorder (webm/opus, 5s chunks)
- Audio streamed to backend via WebSocket as base64
- Backend converts webm to wav via ffmpeg, runs faster-whisper
- Transcript segments sent back to frontend in real-time
- Deduplication filters repeated segments

### 3.2 AI Meeting Suggestions

```
  Transcript            Analyzer              UI
  ============    ===============    ==============
       |                |                |
       |  analyze()     |                |
       |--------------->|                |
       |                |  mimo API      |
       |                |  (streaming)   |
       |                |<-------------->|
       |                |                |
       |  suggestion    |                |
       |<---------------|                |
       |                |                |
       |                |   render       |
       |                |--------------->|
       |                |                |
```

- Triggered 3 seconds after last speech (debounced)
- Three suggestion types: 追问 (Ask), 补充 (Add), 表态 (Decide)
- Project context injected as system prompt for relevance
- Manual trigger available via button

### 3.3 Project Context Injection

```
  +--------------------------------------------------+
  |  Project Context Editor                           |
  |                                                   |
  |  +----------------------------------------------+|
  |  | 项目名称：电商App改版                          ||
  |  | 当前阶段：需求评审                              ||
  |  | 核心目标：提升转化率15%                          ||
  |  | 关键约束：Q2必须上线                            ||
  |  +----------------------------------------------+|
  |                                                   |
  |            [清除]  [保存]                          |
  +--------------------------------------------------+
```

- Users can inject project background info
- Stored in memory, synced to AI analyzer
- Injected into system prompt for context-aware suggestions

### 3.4 Session Management

```
  +------------------+------------------+------------------+
  |  Session Sidebar |  Transcript     |  Suggestions     |
  |                  |                  |                  |
  |  > Session 1     |  你好，今天       |  [追问] 请详细   |
  |    Session 2     |  我们讨论一下     |    说明...       |
  |    Session 3     |  产品需求         |                  |
  |                  |                  |  [补充] 除了基础  |
  |                  |  我觉得应该先做   |    性...         |
  |                  |  用户登录功能     |                  |
  |                  |                  |  [表态] 同意优先  |
  |                  |                  |    事项...       |
  +------------------+------------------+------------------+
```

- SQLite persistence for meeting sessions
- Session sidebar in expanded view
- Full transcript and suggestions per session

### 3.5 Floating Panel UI

```
  +------------------------------------------+
  | ⚡ MeetingSidekick              [📋] [⊞] |
  +------------------------------------------+
  | 实时对话                    [检测到声音]  |
  | +--------------------------------------+ |
  | | 你好，今天我们讨论一下产品需求         | |
  | | 我觉得应该先做用户登录功能             | |
  | +--------------------------------------+ |
  +------------------------------------------+
  | AI 建议                                  |
  | +--------------------------------------+ |
  | | [追问] 你能具体说明用户登录功能如何    | |
  | |       影响其他功能的依赖关系吗？      | |
  | | [表态] 同意优先，建议先定义MVP        | |
  | +--------------------------------------+ |
  +------------------------------------------+
  | 🎙 Recording  01:23  [⏸] [■] [💡]      |
  +------------------------------------------+
```

- Compact mode: 360x520px floating panel
- Expanded mode: 880x580px with session sidebar
- Mic level indicator (green = sound detected)
- Microphone device selector
- Project context editor via 📋 button

## 4. User Flow

```
  +----------+     +----------+     +----------+     +----------+
  |  Open    |     |  Select  |     |  Click   |     |  Speak   |
  |  Page    |---->|  Mic     |---->|  Start   |---->|  & Get   |
  |          |     |  Device  |     |  Record  |     |  AI Help |
  +----------+     +----------+     +----------+     +----------+
       |                |                |                |
       v                v                v                v
  +----------+     +----------+     +----------+     +----------+
  | Load UI  |     | List     |     | WS Conn  |     | Realtime |
  | & Store  |     | AudioIn  |     | + Mic    |     | Transcript|
  |          |     | Devices  |     | Capture  |     | + Suggest|
  +----------+     +----------+     +----------+     +----------+
```

## 5. Non-Functional Requirements

```
+-------------------+-------------------------------------------+
| Requirement       | Specification                             |
+-------------------+-------------------------------------------+
| Latency           | Transcription < 5s, Suggestions < 10s     |
| Privacy           | All STT local (Whisper), no cloud upload  |
| Audio Format      | webm/opus from browser, wav for whisper   |
| Model Size        | Whisper base (~150MB)                     |
| AI Provider       | Xiaomi mimo-v2.5-pro via Anthropic API    |
| Browser Support   | Chrome (primary), Firefox (secondary)     |
| Platform          | macOS (primary), Linux/Windows (secondary)|
+-------------------+-------------------------------------------+
```

## 6. Milestones

```
  Phase 1 (Done)        Phase 2 (Next)         Phase 3 (Future)
  ================      ================       ================
  [x] WebSocket         [ ] Session save       [ ] Multi-language
  [x] Whisper STT           & restore          [ ] Speaker ID
  [x] mimo AI           [ ] Export transcript  [ ] Meeting summary
  [x] Floating UI       [ ] Custom prompts     [ ] Action items
  [x] Mic selector      [ ] Audio playback     [ ] Integration
  [x] Project context   [ ] Mobile support         (Slack, etc.)
```
