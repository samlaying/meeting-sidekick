# MeetingSidekick - Technical Stack

## 1. Architecture Overview

```
+------------------------------------------------------------------+
|                         FRONTEND                                  |
|                     Vue 3 + Webpack                               |
|                     Port: 4123                                    |
|                                                                  |
|  +-----------+  +------------+  +-----------+  +-----------+     |
|  | Vue       |  | Pinia      |  | WebSocket |  | Media     |     |
|  | Components|  | Store      |  | Client    |  | Recorder  |     |
|  +-----------+  +------------+  +-----------+  +-----------+     |
|       |              |               |               |           |
|       v              v               v               v           |
|  +----------------------------------------------------------+    |
|  |                   Composables Layer                      |    |
|  |  useMeeting  useTranscript  useSuggestions  useAudio     |    |
|  +----------------------------------------------------------+    |
+------------------------------------------------------------------+
         |  HTTP /api/*         WebSocket /ws/meeting
         |  (webpack proxy)     (webpack proxy)
         v                      v
+------------------------------------------------------------------+
|                          BACKEND                                  |
|                      FastAPI + Uvicorn                            |
|                      Port: 1234                                  |
|                                                                  |
|  +-----------+  +------------+  +-----------+  +-----------+     |
|  | Routes    |  | Pipeline   |  | Transcr.  |  | Analyzer  |     |
|  | REST+WS   |  | Orchestr.  |  | Whisper   |  | mimo AI   |     |
|  +-----------+  +------------+  +-----------+  +-----------+     |
|       |              |               |               |           |
|       v              v               v               v           |
|  +----------------------------------------------------------+    |
|  |                   DI Container                           |    |
|  |  Singleton Pipeline, Transcriber, Analyzer               |    |
|  +----------------------------------------------------------+    |
|                                                                  |
|  +----------------------------------------------------------+    |
|  |                   SQLite (sessions.db)                    |    |
|  +----------------------------------------------------------+    |
+------------------------------------------------------------------+
```

## 2. Tech Stack Detail

```
+-------------------+-------------------+---------------------------+
| Layer             | Technology        | Purpose                   |
+-------------------+-------------------+---------------------------+
| Frontend          | Vue 3 (SFC)       | UI framework              |
|                   | Pinia             | State management          |
|                   | Webpack 5         | Bundler + dev server      |
|                   | Axios             | HTTP client               |
|                   | WebSocket (native)| Real-time communication   |
+-------------------+-------------------+---------------------------+
| Backend           | Python 3.9        | Runtime                   |
|                   | FastAPI           | Web framework             |
|                   | Uvicorn           | ASGI server               |
|                   | WebSocket (ws)    | Real-time communication   |
+-------------------+-------------------+---------------------------+
| STT               | faster-whisper    | Local speech-to-text      |
|                   | CTranslate2       | Whisper inference engine  |
|                   | ffmpeg            | Audio format conversion   |
+-------------------+-------------------+---------------------------+
| AI                | Anthropic SDK     | API client                |
|                   | mimo-v2.5-pro     | Xiaomi LLM model          |
+-------------------+-------------------+---------------------------+
| Storage           | SQLite            | Session persistence       |
+-------------------+-------------------+---------------------------+
```

## 3. Directory Structure

```
meeting-sidekick/
|
+-- backend/
|   +-- main.py                          # FastAPI entry point
|   +-- config/
|   |   +-- settings.py                  # Global config
|   +-- routes/
|   |   +-- ws_meeting.py                # WebSocket endpoint
|   |   +-- session_routes.py            # Session CRUD API
|   |   +-- project_routes.py            # Project context API
|   |   +-- health.py                    # Health check
|   +-- services/
|   |   +-- pipeline/
|   |   |   +-- meeting_pipeline.py      # Orchestrator
|   |   +-- transcription/
|   |   |   +-- faster_whisper_transcriber.py
|   |   |   +-- base_transcriber.py
|   |   +-- analysis/
|   |   |   +-- claude_analyzer.py       # mimo API client
|   |   |   +-- prompts/
|   |   |       +-- pm_coach_prompt.py   # System prompt
|   +-- models/
|   |   +-- transcript_segment.py
|   |   +-- suggestion.py
|   |   +-- session.py
|   +-- repos/
|   |   +-- sqlite_session_repo.py
|   +-- core/
|   |   +-- container.py                 # DI container
|   |   +-- events.py                    # Event bus
|   +-- data/                            # SQLite DB + audio tmp
|   +-- tests/                           # pytest tests
|
+-- frontend/
|   +-- public/
|   |   +-- index.html
|   +-- src/
|   |   +-- main.js                      # Vue app entry
|   |   +-- App.vue
|   |   +-- api/
|   |   |   +-- http.js                  # Axios instance
|   |   |   +-- ws-client.js             # WebSocket singleton
|   |   |   +-- meeting-ws.js            # WS message protocol
|   |   +-- composables/
|   |   |   +-- useMeeting.js            # Meeting orchestrator
|   |   |   +-- useAudioCapture.js       # Mic capture + device
|   |   |   +-- useTranscript.js         # Transcript state
|   |   |   +-- useSuggestions.js        # Suggestion state
|   |   +-- stores/
|   |   |   +-- meeting-store.js         # Pinia store
|   |   +-- components/
|   |       +-- atoms/                   # BaseButton, PulseDot
|   |       +-- molecules/               # ControlBar, SuggestionCard
|   |       +-- organisms/               # FloatingPanel, TranscriptStream
|   |       +-- templates/               # MeetingView, HistoryView
|   +-- webpack.config.js
|   +-- package.json
|
+-- docx/                                # Documentation
    +-- PRD.md
    +-- TECH_STACK.md
```

## 4. Data Flow: Audio Capture to Display

```
  Browser                          Backend
  =======                          =======

  MediaRecorder                    ws_meeting.py
  (webm/opus)                         |
       |                               |
       | base64 encode                 |
       v                               |
  FileReader                           |
  readAsDataURL                        |
       |                               |
       v                               |
  WS send('audio_chunk')              WS receive_json()
  {type, data}                         |
       |                               | base64.b64decode()
       |                               v
       |                          pipeline.process_audio_chunk()
       |                               |
       |                               v
       |                          transcriber.transcribe_bytes()
       |                               |
       |                               | write temp .webm
       |                               v
       |                          ffmpeg -i input.webm
       |                            -ar 16000 -ac 1
       |                            -f wav output.wav
       |                               |
       |                               v
       |                          WhisperModel.transcribe()
       |                            language=zh
       |                            beam_size=5
       |                            vad_filter=False
       |                               |
       |                               v
       |                          filter hallucinations
       |                          deduplicate segments
       |                               |
       |  WS send_json()               |
       |  {type:'transcript',          |
       |   payload:{segments,          |
       |            full_text}}        |
       |<------------------------------|
       v
  ws-client.js
  onmessage -> emit('transcript')
       |
       v
  useMeeting.js
  onTranscript -> addSegments()
       |
       v
  useTranscript.js
  segments ref (reactive)
       |
       v
  FloatingPanel.vue
  render segments
```

## 5. Data Flow: AI Suggestion

```
  Pipeline                         Analyzer
  ========                         ========

  process_audio_chunk()
       |
       | new segments arrived
       v
  _schedule_analysis()
       |
       | debounce 3 seconds
       v
  _run_analysis()
       |
       v
  analyzer.analyze(transcript, topic)
       |
       v
  build_system_prompt(project_context)
  build_user_prompt(transcript, topic)
       |
       v
  Anthropic SDK
  messages.create()
  model=mimo-v2.5-pro
  base_url=xiaomimimo.com
       |
       v
  _extract_text(message)
    1. find type=="text" block
    2. fallback: extract JSON from thinking block
       |
       v
  _parse_response(raw)
    regex: /\{[\s\S]*\}/
    json.loads -> SuggestionResult
       |
       v
  send_callback({type:'suggestion', payload})
       |
       v
  Frontend: onSuggestion -> addSuggestion()
```

## 6. WebSocket Protocol

```
+-------------------+------------------+----------------------------------+
| Direction         | type             | payload                          |
+-------------------+------------------+----------------------------------+
| Client -> Server  | start_meeting    | { topic: string }                |
| Client -> Server  | stop_meeting     | {}                               |
| Client -> Server  | audio_chunk      | { data: base64 string }          |
| Client -> Server  | request_suggestion| {}                              |
+-------------------+------------------+----------------------------------+
| Server -> Client  | status           | { state, message }               |
| Server -> Client  | transcript       | { segments: [...], full_text }   |
| Server -> Client  | suggestion       | { context_summary, suggestions } |
+-------------------+------------------+----------------------------------+

Segment schema:
{
  "id": "uuid",
  "text": "你好，今天讨论一下",
  "is_final": true,
  "start_sec": 0.0,
  "end_sec": 2.9
}

Suggestion schema:
{
  "context_summary": "讨论产品需求优先级",
  "suggestions": [
    { "type": "追问", "text": "具体说明..." },
    { "type": "补充", "text": "除了基础性..." },
    { "type": "表态", "text": "同意优先..." }
  ]
}
```

## 7. REST API

```
+--------+-------------------+----------------------------------+
| Method | Path              | Description                      |
+--------+-------------------+----------------------------------+
| GET    | /health           | Health check                     |
+--------+-------------------+----------------------------------+
| GET    | /api/sessions     | List sessions (paginated)        |
| GET    | /api/sessions/:id | Get session detail               |
| DELETE | /api/sessions/:id | Delete session                   |
+--------+-------------------+----------------------------------+
| GET    | /api/project/context | Get project context           |
| PUT    | /api/project/context | Set project context           |
| DELETE | /api/project/context | Clear project context         |
+--------+-------------------+----------------------------------+
```

## 8. Key Configuration

```
+-------------------------+---------------------------+---------+
| Setting                 | Value                     | Source  |
+-------------------------+---------------------------+---------+
| whisper_model_size      | base                      | settings|
| whisper_device          | cpu                       | settings|
| whisper_compute_type    | int8                      | settings|
| whisper_language        | zh                        | settings|
| whisper_beam_size       | 5                         | settings|
+-------------------------+---------------------------+---------+
| claude_model            | mimo-v2.5-pro             | settings|
| claude_base_url         | token-plan-cn.xiaomimimo  | settings|
|                         |   .com/anthropic          |         |
| analysis_interval       | 30s (legacy, now debounced)| settings|
+-------------------------+---------------------------+---------+
| audio_chunk_interval    | 5000ms (frontend)         | JS      |
| audio_format            | webm;codecs=opus          | JS      |
| debounce_delay          | 3000ms (backend)          | pipeline|
+-------------------------+---------------------------+---------+
| backend_port            | 1234                      | settings|
| frontend_port           | 4123                      | webpack |
+-------------------------+---------------------------+---------+
```

## 9. Component Hierarchy

```
  App.vue
    |
    +-- MeetingView.vue
    |     |
    |     +-- FloatingPanel.vue
    |           |
    |           +-- header
    |           |     +-- mic-select (dropdown)
    |           |     +-- ProjectContextEditor.vue
    |           |
    |           +-- ContextHeader.vue
    |           |
    |           +-- [compact mode]
    |           |     +-- compact-transcript
    |           |     +-- SuggestionList.vue
    |           |
    |           +-- [expanded mode]
    |           |     +-- SessionSidebar.vue
    |           |     +-- TranscriptStream.vue
    |           |           +-- TranscriptLine.vue
    |           |     +-- SuggestionList.vue
    |           |
    |           +-- ControlBar.vue
    |                 +-- MeetingTimer.vue
    |                 +-- PulseDot.vue
    |
    +-- HistoryView.vue
          +-- HistoryList.vue
```

## 10. Dependencies

```
Backend (requirements.txt):
  fastapi==0.115.0
  uvicorn[standard]==0.30.0
  websockets==12.0
  anthropic==0.40.0
  faster-whisper==1.1.0
  numpy>=1.24.0
  pydub>=0.25.1
  pytest>=8.0.0
  pytest-asyncio>=0.23.0
  httpx>=0.27.0

Frontend (package.json):
  vue@3.x
  pinia@2.x
  axios
  webpack@5.x
  vue-loader
  babel-loader

System:
  ffmpeg (brew install ffmpeg)
  Python 3.9+
  Node.js 18+
```
