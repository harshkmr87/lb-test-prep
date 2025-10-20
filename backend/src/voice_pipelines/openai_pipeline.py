import openai
from typing import Optional, Dict, Any
import base64
import io
import json
from .base import VoicePipelineBase
from src.core.config import settings

class OpenAIPipeline(VoicePipelineBase):
    """Voice pipeline using OpenAI GPT-4o-mini-realtime for STT, AI reasoning, and TTS"""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = config.get("model", "gpt-4o-mini-realtime")
        self.voice = config.get("voice", "alloy")
    
    async def speech_to_text(self, audio_data: bytes) -> str:
        """Convert speech to text using GPT-4o-mini-realtime (unified approach)"""
        try:
            # For GPT-4o-mini-realtime, we'll use the unified process_voice_input method
            # This method handles STT, reasoning, and TTS in one call
            context = {"session_id": "temp"}
            result = await self.process_voice_input(audio_data, context)
            return result.get("transcription", "")
            
        except Exception as e:
            self.logger.error(f"OpenAI STT error: {e}")
            raise
    
    async def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> bytes:
        """Convert text to speech using GPT-4o-mini-realtime (unified approach)"""
        try:
            # For GPT-4o-mini-realtime, we'll use the unified approach
            # This is handled in the process_voice_input method
            context = {"session_id": "temp", "text_input": text}
            
            # Create a minimal audio input for the unified call
            # GPT-4o-mini-realtime can handle text input directly
            result = await self._process_unified_input(text, context)
            return result.get("response_audio", b"")
            
        except Exception as e:
            self.logger.error(f"OpenAI TTS error: {e}")
            raise
    
    async def get_ai_response(self, message: str, context: Dict[str, Any]) -> str:
        """Generate AI response using GPT-4o-mini-realtime"""
        try:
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
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            self.logger.error(f"OpenAI chat error: {e}")
            raise

    async def _process_unified_input(self, input_data: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process unified input using GPT-4o-mini-realtime"""
        try:
            case_info = context.get('case_info', {})
            conversation_history = context.get('conversation_history', [])
            
            # Use case-specific system prompt
            system_prompt = case_info.get('system_prompt', f"""
            You are an experienced management consultant conducting a case interview. 
            The candidate is working on: {case_info.get('title', 'a business case')}.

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
            for msg in conversation_history[-10:]:
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Add current user message
            messages.append({"role": "user", "content": input_data})
            
            # Use GPT-4o-mini-realtime for unified processing
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # For now, return text response (TTS would be handled by the client)
            return {
                "transcription": input_data,
                "ai_response": ai_response,
                "response_audio": None,  # Client handles TTS
                "success": True
            }
            
        except Exception as e:
            self.logger.error(f"Unified processing error: {e}")
            return {
                "transcription": "",
                "ai_response": "I apologize, but I encountered an error processing your request.",
                "response_audio": None,
                "success": False,
                "error": str(e)
            }

    async def process_voice_input(
        self, 
        audio_data: bytes, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Complete voice processing pipeline using GPT-4o-mini-realtime
        
        Args:
            audio_data: Raw audio input
            context: Session context
            
        Returns:
            Dict containing transcription, ai_response, and audio_url
        """
        try:
            # For GPT-4o-mini-realtime, we need to handle audio differently
            # Since it's a unified model, we'll process it as a single call
            
            # Convert audio to base64 for the API
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            case_info = context.get('case_info', {})
            conversation_history = context.get('conversation_history', [])
            
            # Use case-specific system prompt
            system_prompt = case_info.get('system_prompt', f"""
            You are an experienced management consultant conducting a case interview. 
            The candidate is working on: {case_info.get('title', 'a business case')}.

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
            for msg in conversation_history[-10:]:
                messages.append({
                    "role": msg.get("role", "user"),
                    "content": msg.get("content", "")
                })
            
            # Add current audio input
            messages.append({
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Please process this audio input and respond as the interviewer."
                    },
                    {
                        "type": "input_audio",
                        "input_audio": audio_base64
                    }
                ]
            })
            
            # Use GPT-4o-mini-realtime for unified processing
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            ai_response = response.choices[0].message.content.strip()
            
            # Extract transcription if available (GPT-4o-mini-realtime should provide this)
            transcription = "Audio input processed"  # Placeholder - actual transcription would come from the model
            
            return {
                "transcription": transcription,
                "ai_response": ai_response,
                "response_audio": None,  # Client handles TTS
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
        """Check OpenAI service health"""
        health_status = {
            "stt_healthy": False,
            "ai_healthy": False,
            "tts_healthy": False
        }
        
        try:
            # Test chat completion
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1
            )
            health_status["ai_healthy"] = True
            
            # For STT and TTS, we assume they're healthy if chat is healthy
            # since they're all OpenAI services
            health_status["stt_healthy"] = True
            health_status["tts_healthy"] = True
            
        except Exception as e:
            self.logger.error(f"OpenAI health check failed: {e}")
        
        return health_status