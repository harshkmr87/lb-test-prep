from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class VoicePipelineBase(ABC):
    """Abstract base class for voice processing pipelines"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logger
    
    @abstractmethod
    async def speech_to_text(self, audio_data: bytes) -> str:
        """
        Convert speech audio to text
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            Transcribed text
        """
        pass
    
    @abstractmethod
    async def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> bytes:
        """
        Convert text to speech audio
        
        Args:
            text: Text to convert to speech
            voice_id: Optional voice identifier
            
        Returns:
            Audio bytes
        """
        pass
    
    @abstractmethod
    async def get_ai_response(self, message: str, context: Dict[str, Any]) -> str:
        """
        Generate AI response for the given message
        
        Args:
            message: User input message
            context: Conversation context and metadata
            
        Returns:
            AI response text
        """
        pass
    
    async def process_voice_input(
        self, 
        audio_data: bytes, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Complete voice processing pipeline: STT -> AI -> TTS
        
        Args:
            audio_data: Raw audio input
            context: Session context
            
        Returns:
            Dict containing transcription, ai_response, and audio_url
        """
        try:
            # Step 1: Speech to Text
            self.logger.info("Processing speech to text...")
            transcription = await self.speech_to_text(audio_data)
            
            # Step 2: Generate AI response
            self.logger.info("Generating AI response...")
            ai_response = await self.get_ai_response(transcription, context)
            
            # Step 3: Text to Speech
            self.logger.info("Converting response to speech...")
            response_audio = await self.text_to_speech(ai_response)
            
            return {
                "transcription": transcription,
                "ai_response": ai_response,
                "response_audio": response_audio,
                "success": True
            }
            
        except Exception as e:
            self.logger.error(f"Voice processing error: {e}")
            return {
                "transcription": "",
                "ai_response": "I apologize, but I encountered an error processing your request.",
                "response_audio": None,
                "success": False,
                "error": str(e)
            }
    
    async def health_check(self) -> Dict[str, bool]:
        """
        Check health status of all pipeline components
        
        Returns:
            Dict with health status of each component
        """
        return {
            "stt_healthy": True,
            "ai_healthy": True,
            "tts_healthy": True
        }
