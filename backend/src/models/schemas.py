from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Case Models
class CaseType(str, Enum):
    MARKET_SIZING = "market_sizing"
    PROFITABILITY = "profitability"
    STRATEGY = "strategy"
    OPERATIONS = "operations"

class CaseDifficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class Case(BaseModel):
    id: str
    title: str
    case_type: CaseType
    difficulty: CaseDifficulty
    estimated_duration: int  # in minutes
    system_prompt: str
    created_at: datetime
    updated_at: datetime

class CaseCreate(BaseModel):
    title: str
    case_type: CaseType
    difficulty: CaseDifficulty
    estimated_duration: int
    system_prompt: str

# Interview Models
class InterviewStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class InterviewSession(BaseModel):
    id: str
    user_id: str
    case_id: str
    status: InterviewStatus
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    duration: Optional[int] = None  # in seconds
    transcript: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class InterviewSessionCreate(BaseModel):
    case_id: str

class InterviewMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime
    audio_url: Optional[str] = None

class VoicePipeline(str, Enum):
    OPENAI = "openai"
    DEEPGRAM_ELEVENLABS = "deepgram_elevenlabs"

class InterviewConfig(BaseModel):
    voice_pipeline: VoicePipeline = VoicePipeline.OPENAI
    voice_enabled: bool = True

# Audio Models
class AudioProcessRequest(BaseModel):
    audio_data: str  # base64 encoded audio
    session_id: str

class AudioProcessResponse(BaseModel):
    transcription: str
    ai_response: str
    audio_url: Optional[str] = None

class TTSRequest(BaseModel):
    text: str
    voice_id: Optional[str] = None

class STTRequest(BaseModel):
    audio_data: str  # base64 encoded

# Report Models
class PerformanceMetrics(BaseModel):
    total_duration: int  # seconds
    speaking_time: int  # seconds
    pause_count: int
    average_response_time: float  # seconds
    words_per_minute: float
    structure_score: float  # 0-10
    logic_score: float  # 0-10
    communication_score: float  # 0-10
    overall_score: float  # 0-10

class InterviewReport(BaseModel):
    id: str
    session_id: str
    user_id: str
    case_id: str
    performance_metrics: PerformanceMetrics
    transcript: str
    key_insights: List[str]
    improvement_suggestions: List[str]
    strengths: List[str]
    areas_for_improvement: List[str]
    created_at: datetime

class ReportCreate(BaseModel):
    session_id: str

# WebSocket Models
class WSMessage(BaseModel):
    type: str
    data: Dict[str, Any]

class WSAudioMessage(BaseModel):
    type: str = "audio"
    audio_data: str
    session_id: str

class WSTextMessage(BaseModel):
    type: str = "text"
    message: str
    session_id: str

class WSResponse(BaseModel):
    type: str
    data: Dict[str, Any]
    timestamp: datetime = datetime.utcnow()
