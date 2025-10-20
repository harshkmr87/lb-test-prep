"""
OpenAI Realtime API Pipeline
Uses GPT-4o Realtime API for low-latency voice conversations
Supports WebSocket streaming for real-time audio input/output
"""

import asyncio
import json
import base64
from typing import Dict, Any, Optional
import logging
from openai import AsyncOpenAI
import websockets

from .base import VoicePipelineBase
from src.core.config import settings

logger = logging.getLogger(__name__)


class OpenAIRealtimePipeline(VoicePipelineBase):
    """
    Simplified pipeline using OpenAI Realtime API
    
    This handles audio streaming in real-time:
    - Client sends audio chunks via WebSocket
    - OpenAI processes: STT + AI reasoning + TTS in ONE call
    - Server streams audio response back to client
    
    Much simpler than the old 3-step process!
    """
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = config.get("model", "gpt-4o-realtime-preview-2024-10-01")  # Realtime model
        self.voice = config.get("voice", "alloy")
        
        # WebSocket connection to OpenAI Realtime API
        self.openai_ws = None
        self.is_connected = False
    
    async def connect_realtime_api(self, session_context: Dict[str, Any]) -> None:
        """
        Connect to OpenAI Realtime API via WebSocket
        
        This creates a persistent connection for streaming audio back and forth.
        Think of it like a phone call - the connection stays open for conversation.
        """
        try:
            # OpenAI Realtime API WebSocket URL with model parameter
            url = f"wss://api.openai.com/v1/realtime?model={self.model}"
            
            # Connect with authentication
            headers = {
                "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                "OpenAI-Beta": "realtime=v1"
            }
            
            self.openai_ws = await websockets.connect(url, extra_headers=headers)
            self.is_connected = True
            
            # Configure the session with system prompt
            await self._configure_session(session_context)
            
            logger.info("Connected to OpenAI Realtime API")
            
        except Exception as e:
            logger.error(f"Failed to connect to Realtime API: {e}")
            self.is_connected = False
            raise
    
    async def _configure_session(self, context: Dict[str, Any]) -> None:
        """
        Configure the AI session with instructions and settings
        
        This is like briefing the AI before the interview starts:
        - What role to play (interviewer)
        - What case they're working on
        - How to behave
        """
        case_info = context.get('case_info', {})
        
        # Get case-specific system prompt or use default
        system_prompt = case_info.get('system_prompt', """
        You are an experienced management consultant conducting a case interview.
        Guide the candidate through structured problem-solving.
        Ask clarifying questions when needed.
        Be professional, encouraging, and provide constructive feedback.
        """)
        
        # Send session configuration to OpenAI
        config_message = {
            "type": "session.update",
            "session": {
                "modalities": ["text", "audio"],  # We want both text and audio
                "instructions": system_prompt,
                "voice": self.voice,
                "input_audio_format": "pcm16",  # 16-bit PCM audio
                "output_audio_format": "pcm16",
                "turn_detection": {
                    "type": "server_vad",  # Server detects when user stops talking
                    "threshold": 0.5,
                    "prefix_padding_ms": 300,
                    "silence_duration_ms": 500
                }
            }
        }
        
        await self.openai_ws.send(json.dumps(config_message))
        logger.info("Session configured with system prompt")
    
    async def stream_audio_input(self, audio_chunk: bytes) -> None:
        """
        Send audio chunk to OpenAI for processing
        
        Args:
            audio_chunk: Raw audio bytes from the user's microphone
            
        This is like speaking into the phone - we send audio as we record it,
        rather than waiting for the user to finish speaking.
        """
        if not self.is_connected:
            raise Exception("Not connected to Realtime API")
        
        # Convert audio bytes to base64 (required by API)
        audio_base64 = base64.b64encode(audio_chunk).decode('utf-8')
        
        # Send audio chunk to OpenAI
        message = {
            "type": "input_audio_buffer.append",
            "audio": audio_base64
        }
        
        await self.openai_ws.send(json.dumps(message))
    
    async def commit_audio_input(self) -> None:
        """
        Tell OpenAI we're done sending audio and want a response
        
        This is like finishing your sentence and waiting for the interviewer
        to respond.
        """
        if not self.is_connected:
            raise Exception("Not connected to Realtime API")
        
        message = {"type": "input_audio_buffer.commit"}
        await self.openai_ws.send(json.dumps(message))
    
    async def receive_events(self):
        """
        Listen for events from OpenAI
        
        This is an async generator that yields events as they come in:
        - Transcription of what user said
        - AI's text response
        - AI's audio response (streamed in chunks)
        - Conversation updates
        
        Usage:
            async for event in pipeline.receive_events():
                if event['type'] == 'audio.delta':
                    # Play audio chunk to user
                    play_audio(event['audio'])
        """
        if not self.is_connected:
            raise Exception("Not connected to Realtime API")
        
        try:
            async for message in self.openai_ws:
                try:
                    event = json.loads(message)
                    yield event
                except json.JSONDecodeError:
                    logger.error("Failed to parse message from OpenAI")
                    continue
                    
        except websockets.exceptions.ConnectionClosed:
            logger.info("OpenAI Realtime API connection closed")
            self.is_connected = False
    
    async def disconnect(self) -> None:
        """Close the connection to OpenAI Realtime API"""
        if self.openai_ws:
            await self.openai_ws.close()
            self.is_connected = False
            logger.info("Disconnected from OpenAI Realtime API")
    
    # Required abstract methods from base class
    # These are NOT used in realtime streaming mode - use connect_realtime_api() instead
    
    async def speech_to_text(self, audio_data: bytes) -> str:
        """Not supported - use streaming mode with connect_realtime_api()"""
        raise NotImplementedError(
            "OpenAI Realtime Pipeline uses streaming mode. "
            "Use connect_realtime_api() and stream_audio_input() instead."
        )
    
    async def text_to_speech(self, text: str, voice_id: Optional[str] = None) -> bytes:
        """Not supported - use streaming mode with connect_realtime_api()"""
        raise NotImplementedError(
            "OpenAI Realtime Pipeline uses streaming mode. "
            "Use connect_realtime_api() and receive_events() instead."
        )
    
    async def get_ai_response(self, message: str, context: Dict[str, Any]) -> str:
        """Not supported - use streaming mode with connect_realtime_api()"""
        raise NotImplementedError(
            "OpenAI Realtime Pipeline uses streaming mode. "
            "Use connect_realtime_api() and stream_audio_input() instead."
        )
    
    async def process_voice_input(
        self, 
        audio_data: bytes, 
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Not supported - use streaming mode with connect_realtime_api()"""
        raise NotImplementedError(
            "OpenAI Realtime Pipeline uses streaming mode. "
            "Use connect_realtime_api(), stream_audio_input(), and receive_events() instead."
        )
    
    async def health_check(self) -> Dict[str, bool]:
        """Check if the Realtime API is accessible"""
        try:
            # Simple check - try to get models list
            models = await self.client.models.list()
            
            return {
                "realtime_available": True,
                "connected": self.is_connected
            }
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "realtime_available": False,
                "connected": False
            }
