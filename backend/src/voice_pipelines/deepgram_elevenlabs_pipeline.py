from deepgram import DeepgramClient, PrerecordedOptions, FileSource
from elevenlabs import generate, set_api_key, Voice, VoiceSettings
import openai
from typing import Optional, Dict, Any
import base64
import io
from .base import VoicePipelineBase
from src.core.config import settings

class DeepgramElevenLabsPipeline(VoicePipelineBase):
    """Voice pipeline using Deepgram STT + OpenAI reasoning + ElevenLabs TTS"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        
        # Initialize clients
        self.deepgram = DeepgramClient(settings.DEEPGRAM_API_KEY)
        self.openai_client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Configure ElevenLabs
        if settings.ELEVENLABS_API_KEY:
            set_api_key(settings.ELEVENLABS_API_KEY)
        
        self.model = config.get("model", "gpt-4")
        self.voice_id = config.get("voice_id", settings.ELEVENLABS_VOICE_ID)
    
    async def speech_to_text(self, audio_data: bytes) -> str:
        """Convert speech to text using Deepgram"""
        try:
            # Prepare audio for Deepgram
            source = FileSource(
                {
                    "buffer": audio_data,
                    "mimetype": "audio/wav"
                }
            )
            
            options = PrerecordedOptions(
                model="nova-2",
                smart_format=True,
                language="en-US"
            )
            
            response = self.deepgram.listen.prerecorded.v("1").transcribe_file(
                source, options
            )
            
            # Extract transcription
            transcript = response.results.channels[0].alternatives[0].transcript
            return transcript.strip()
            
        except Exception as e:
            self.logger.error(f"Deepgram STT error: {e}")
            raise
    
    async def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> bytes:
        """Convert text to speech using ElevenLabs"""
        try:
            voice_to_use = voice_id or self.voice_id
            
            if not voice_to_use:
                raise ValueError("No voice_id configured for ElevenLabs TTS")
            
            # Generate audio using ElevenLabs
            audio = generate(
                text=text,
                voice=Voice(
                    voice_id=voice_to_use,
                    settings=VoiceSettings(
                        stability=0.71,
                        similarity_boost=0.5,
                        style=0.0,
                        use_speaker_boost=True
                    )
                ),
                model="eleven_monolingual_v1"
            )
            
            return audio
            
        except Exception as e:
            self.logger.error(f"ElevenLabs TTS error: {e}")
            raise
    
    async def get_ai_response(self, message: str, context: Dict[str, Any]) -> str:
        """Generate AI response using OpenAI GPT (same as OpenAI pipeline)"""
        try:
            # Build conversation context
            case_info = context.get('case_info', {})
            conversation_history = context.get('conversation_history', [])
            
            # Use case-specific system prompt if available, otherwise fall back to generic one
            system_prompt = case_info.get('system_prompt', f"""
    You are an experienced management consultant conducting a case interview. 
    The candidate is working on: {case_info.get('title', 'a business case')}.

    Case Description: {case_info.get('description', '')}

    Your role:
    1. Guide the candidate through structured problem-solving
    2. Ask clarifying questions when needed
    3. Provide hints if the candidate is stuck
    4. Challenge assumptions and reasoning
    5. Keep the conversation focused and productive

    Be professional, encouraging, and provide constructive feedback.
    Respond naturally as if speaking in person.
    """)
            
            # Build messages for API
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add conversation history
            for msg in conversation_history[-10:]:  # Last 10 messages for context
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Add current user message
            messages.append({"role": "user", "content": message})
            
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.logger.error(f"OpenAI chat error: {e}")
            raise

    async def health_check(self) -> Dict[str, bool]:
        """Check health status of all pipeline components"""
        health_status = {
            "stt_healthy": False,
            "ai_healthy": False,
            "tts_healthy": False
        }
        
        # Test OpenAI (AI component)
        try:
            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
            health_status["ai_healthy"] = True
        except Exception as e:
            self.logger.error(f"OpenAI health check failed: {e}")
        
        # Test Deepgram (STT component)
        try:
            # Simple test - this would need actual audio data in real implementation
            health_status["stt_healthy"] = bool(settings.DEEPGRAM_API_KEY)
        except Exception as e:
            self.logger.error(f"Deepgram health check failed: {e}")
        
        # Test ElevenLabs (TTS component)
        try:
            health_status["tts_healthy"] = bool(settings.ELEVENLABS_API_KEY and self.voice_id)
        except Exception as e:
            self.logger.error(f"ElevenLabs health check failed: {e}")
        
        return health_status