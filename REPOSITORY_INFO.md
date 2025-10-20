# Repository Information

## 📦 Installation & Setup

### Prerequisites to Install

- **Node.js** 18+ (for frontend)
- **Python** 3.8+ (for backend)
- **API Keys**:
  - OpenAI API Key (required)

### Backend Installation

```bash
# Navigate to backend directory
cd backend

# Create a Python virtual environment
python -m venv venv

# Activate the virtual environment
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env.local
# Edit .env and add your API keys - only OPENAI for now


```
### Frontend Installation

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

```
## 🚀 Running the Application
### Running the Backend
```bash
# Make sure you're in the backend directory with venv activated
cd backend
source venv/bin/activate  # On macOS/Linux - check for windows

# Run the development server
uvicorn src.main:app --reload

# The backend will start on http://localhost:8000
# API docs available at http://localhost:8000/docs

```
### Running the Frontend
```bash
# Make sure you're in the frontend directory
cd frontend

# Run the development server
npm run dev

# The frontend will start on http://localhost:5173 OR http://localhost:3000
```

## 🎙️ Voice Pipeline Implementations

The project has **three different voice pipeline implementations**, each with different trade-offs in terms of latency, quality, and complexity.

### 1. **OpenAI Realtime Pipeline** (RECOMMENDED - Streaming)

**File**: `backend/src/voice_pipelines/openai_realtime_pipeline.py`  
**API Endpoint**: `backend/src/api/realtime_interview.py`

#### How It Works

This is the **most advanced and lowest-latency implementation** using OpenAI's GPT-4o Realtime API. It handles STT (Speech-to-Text), AI reasoning, and TTS (Text-to-Speech) **in a single unified streaming call**.

```
Client Audio Stream → WebSocket → OpenAI Realtime API → Audio Response Stream → Client
                                   (STT + AI + TTS unified)
```

#### Architecture Flow

1. **Connection Setup**:
   - Client connects to backend via WebSocket (`/api/interviews/realtime/{session_id}`)
   - Backend connects to OpenAI Realtime API via WebSocket (`wss://api.openai.com/v1/realtime`)
   - Session is configured with system prompt (interviewer instructions)

2. **Audio Streaming (User → AI)**:
   - Client captures audio from microphone in chunks
   - Audio chunks sent to backend via WebSocket
   - Backend forwards chunks to OpenAI using `stream_audio_input()`
   - When user stops speaking, backend calls `commit_audio_input()`

3. **Real-Time Processing**:
   - OpenAI automatically detects when user stops talking (VAD - Voice Activity Detection)
   - Simultaneously processes: transcription + AI reasoning + speech generation
   - Streams audio response back in real-time chunks

4. **Response Streaming (AI → User)**:
   - Backend receives events from OpenAI via `receive_events()` generator
   - Events include:
     - `conversation.item.input_audio_transcription.completed` - What user said
     - `response.text.delta` - AI's text response (streaming)
     - `response.audio.delta` - AI's audio response (streaming)
     - `response.done` - Response completed
   - Backend forwards audio chunks to client immediately
   - Client plays audio as it arrives (no waiting for complete response)


#### Key Files to Work On

To improve or modify this implementation, work on:

1. **`backend/src/voice_pipelines/openai_realtime_pipeline.py`**:
   - `connect_realtime_api()` - WebSocket connection setup
   - `_configure_session()` - System prompt and voice settings
   - `stream_audio_input()` - Sending audio chunks
   - `receive_events()` - Receiving and parsing OpenAI events

2. **`backend/src/api/realtime_interview.py`**:
   - `realtime_interview_stream()` - Main WebSocket endpoint
   - `forward_openai_events()` - Event handling and forwarding
   - Message routing between client and OpenAI

3. **`frontend/src/pages/InterviewPage.tsx`**:
   - WebSocket connection management
   - Audio recording and streaming
   - Audio playback of responses

#### Configuration Options

```python
config = {
    "model": "gpt-4o-realtime-preview-2024-10-01",
    "voice": "alloy",  # Options: alloy, echo, fable, onyx, nova, shimmer
    "input_audio_format": "pcm16",  # 16-bit PCM
    "output_audio_format": "pcm16",
    "turn_detection": {
        "type": "server_vad",
        "threshold": 0.5,
        "silence_duration_ms": 500
    }
}
```

---

### 2. **Deepgram + ElevenLabs Pipeline** (Premium Quality)

**File**: `backend/src/voice_pipelines/deepgram_elevenlabs_pipeline.py`

#### How It Works

This pipeline uses **best-in-class specialized services** for each component:
- **Deepgram Nova-2**: State-of-the-art speech recognition
- **OpenAI GPT-4**: AI reasoning and conversation
- **ElevenLabs**: High-quality, natural-sounding voice synthesis

```
Audio → Deepgram STT → OpenAI GPT-4 → ElevenLabs TTS → Audio
       (Transcribe)    (Think & Respond)  (Synthesize)
```

#### Architecture Flow

1. **Speech-to-Text** (`speech_to_text()`):
   ```python
   audio_data → Deepgram Nova-2 API → transcript text
   ```
   - Uses Deepgram's `nova-2` model
   - High accuracy with smart formatting
   - Supports multiple languages

2. **AI Reasoning** (`get_ai_response()`):
   ```python
   transcript + context → OpenAI GPT-4 → response text
   ```
   - Same as other pipelines
   - Builds conversation context from history
   - Uses case-specific system prompt

3. **Text-to-Speech** (`text_to_speech()`):
   ```python
   response text → ElevenLabs API → audio bytes
   ```
   - Uses ElevenLabs voice models
   - Highly natural and expressive voices
   - Customizable voice settings (stability, similarity)


#### Configuration

```python
config = {
    "model": "gpt-4",  # OpenAI model for reasoning
    "voice_id": "EXAVITQu4vr4xnSDxMaL"  # ElevenLabs voice ID
}
```

**Voice Settings** (in `text_to_speech()`):
```python
VoiceSettings(
    stability=0.71,        # How consistent the voice is
    similarity_boost=0.5,  # How close to original voice
    style=0.0,            # Exaggeration level
    use_speaker_boost=True # Enhance clarity
)
```

---

### 3. **OpenAI Pipeline** 

**File**: `backend/src/voice_pipelines/openai_pipeline.py`

#### How It Works

This is a **simplified all-OpenAI pipeline** using standard OpenAI APIs (not the Realtime API):
- **OpenAI Whisper**: Speech-to-text
- **OpenAI GPT-4**: AI reasoning
- **OpenAI TTS**: Text-to-speech

```
Audio → OpenAI Whisper → OpenAI GPT-4 → OpenAI TTS → Audio
       (Transcribe)       (Think)        (Synthesize)
```

#### Architecture Flow

This implementation is **similar in structure** to the Deepgram+ElevenLabs pipeline but uses only OpenAI services. However, the current code shows it was designed to work with the `gpt-4o-mini-realtime` model, which suggests this might be a transitional implementation.

#### Key Methods

1. **`speech_to_text()`**: Converts audio to text
2. **`get_ai_response()`**: Gets GPT-4 response
3. **`text_to_speech()`**: Converts text to audio
4. **`process_voice_input()`**: Unified processing method


#### Note on Current Implementation

The current code in `openai_pipeline.py` references `gpt-4o-mini-realtime`, which suggests this file may be in transition or was an earlier attempt at using the Realtime API. The actual working Realtime implementation is in `openai_realtime_pipeline.py`.


## 🛠️ Key Files Overview

### Backend Structure

```
backend/src/
├── main.py                          # FastAPI app entry point
├── api/
│   ├── realtime_interview.py       # 🎙️ WebSocket endpoint for realtime streaming
│   ├── interviews.py                # HTTP endpoints for interviews
│   ├── cases.py                     # Case management endpoints
│   └── reports.py                   # Performance reports
├── voice_pipelines/
│   ├── base.py                      # Abstract base class for all pipelines
│   ├── openai_realtime_pipeline.py # 🚀 Realtime streaming implementation
│   ├── deepgram_elevenlabs_pipeline.py  # Premium quality pipeline
│   ├── openai_pipeline.py          # Legacy all-OpenAI pipeline
│   └── factory.py                   # Pipeline factory pattern
├── core/
│   ├── config.py                    # Settings and environment variables
│   └── storage.py                   # In-memory storage (no DB for demo)
└── models/
    └── schemas.py                   # Pydantic data models
```

### Frontend Structure

```
frontend/src/
├── main.tsx                         # App entry point
├── App.tsx                          # Main app component with routing
├── pages/
│   ├── LandingPage.tsx             # Landing page
│   ├── CaseSelectionPage.tsx       # Select interview case
│   ├── InterviewPage.tsx           # 🎙️ Main interview interface with voice
│   └── ReportPage.tsx              # Performance feedback
├── components/ui/                   # Reusable UI components (shadcn/ui)
├── hooks/
│   └── use-toast.ts                # Toast notifications hook
└── lib/
    └── utils.ts                     # Utility functions
```

---

## 🔧 Improving the Realtime Pipeline

To enhance the streaming voice pipeline, focus on these areas:

### 1. Audio Quality & Latency

**Files to modify**:
- `openai_realtime_pipeline.py` - Adjust audio format and VAD settings
- `InterviewPage.tsx` - Optimize audio capture and playback

**Key parameters to tune**:
```python
"turn_detection": {
    "threshold": 0.5,              # Lower = more sensitive to speech
    "silence_duration_ms": 500,    # Lower = faster turn taking
    "prefix_padding_ms": 300       # Audio to include before speech starts
}
```

### 2. Error Handling & Reconnection

**Files to modify**:
- `realtime_interview.py` - Add reconnection logic in WebSocket handler
- `InterviewPage.tsx` - Implement client-side reconnection

**Improvements needed**:
- Automatic reconnection on disconnect
- Graceful degradation if OpenAI is down
- Better error messages to user

### 3. Conversation Context

**Files to modify**:
- `openai_realtime_pipeline.py` - `_configure_session()` method
- `storage.py` - Enhance conversation history storage

**Enhancements**:
- Better system prompts for different case types
- Context window management (don't send too much history)
- Support for interruptions and corrections

### 4. Performance Monitoring

**New files to create**:
- Add logging for latency metrics
- Track audio chunk sizes and timing
- Monitor OpenAI API usage

---

### Voice Pipeline Issues

**Issue**: No audio playback
- Check browser permissions for microphone
- Verify audio format compatibility (PCM16)
- Check browser console for errors


---

## 📚 Additional Resources

- **OpenAI Realtime API Docs**: https://platform.openai.com/docs/guides/realtime
- **Deepgram API Docs**: https://developers.deepgram.com/
- **ElevenLabs API Docs**: https://docs.elevenlabs.io/
- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **WebSocket API**: https://developer.mozilla.org/en-US/docs/Web/API/WebSocket

