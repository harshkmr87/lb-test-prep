"""
Real-time Interview API using OpenAI Realtime API
Handles WebSocket connections for streaming audio interviews
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
import json
import base64
import logging
from datetime import datetime

from src.voice_pipelines.openai_realtime_pipeline import OpenAIRealtimePipeline
from src.core.storage import storage

logger = logging.getLogger(__name__)
router = APIRouter()


@router.websocket("/realtime/{session_id}")
async def realtime_interview_stream(websocket: WebSocket, session_id: str):
    """
    WebSocket endpoint for real-time audio streaming interview
    
    How this works:
    1. Client connects via WebSocket
    2. Server connects to OpenAI Realtime API
    3. Client streams audio chunks -> Server -> OpenAI
    4. OpenAI processes and streams back audio response
    5. Server forwards audio to client
    6. Repeat until interview ends
    
    Message format from client:
    {
        "type": "audio",          # Message type
        "audio": "base64data",    # Audio chunk in base64
        "completed": false        # True when user stops speaking
    }
    
    Message format to client:
    {
        "type": "audio_delta",           # Chunk of audio response
        "audio": "base64data",           # Audio chunk in base64
        "transcript": "text",            # What user said (when available)
        "response_text": "text"          # What AI is saying (when available)
    }
    """
    
    # Accept the WebSocket connection
    await websocket.accept()
    logger.info(f"WebSocket connected for session {session_id}")
    
    # Initialize the pipeline
    pipeline = None
    
    try:
        # Get session info from storage
        session = storage.sessions.get(session_id)
        if not session:
            await websocket.send_json({
                "type": "error",
                "message": "Session not found"
            })
            await websocket.close()
            return
        
        # Get case information
        case = storage.cases.get(session["case_id"])
        interactions = storage.interactions.get(session_id, [])
        
        # Create context for the AI
        context = {
            "session_id": session_id,
            "case_info": case,
            "conversation_history": interactions
        }
        
        # Create and connect the pipeline to OpenAI
        pipeline = OpenAIRealtimePipeline(config={})
        await pipeline.connect_realtime_api(context)
        
        # Send confirmation to client
        await websocket.send_json({
            "type": "connected",
            "message": "Ready for audio streaming",
            "session_id": session_id
        })
        
        # Create task to listen to OpenAI responses
        async def forward_openai_events():
            """
            Listen for events from OpenAI and forward to client
            
            This runs in parallel with receiving audio from the client.
            It's like having two phones:
            - One listening to the client (main loop below)
            - One listening to OpenAI (this function)
            """
            transcript_buffer = ""
            response_buffer = ""
            
            async for event in pipeline.receive_events():
                event_type = event.get("type")
                
                # User's speech was transcribed
                if event_type == "conversation.item.input_audio_transcription.completed":
                    transcript = event.get("transcript", "")
                    transcript_buffer = transcript
                    
                    # Save to storage
                    storage.interactions[session_id].append({
                        "role": "user",
                        "content": transcript,
                        "timestamp": datetime.utcnow()
                    })
                    
                    # Send to client
                    await websocket.send_json({
                        "type": "transcript",
                        "text": transcript,
                        "role": "user"
                    })
                
                # AI's response text (as it's being generated)
                if event_type == "response.text.delta":
                    delta = event.get("delta", "")
                    response_buffer += delta
                    
                    await websocket.send_json({
                        "type": "response_text_delta",
                        "text": delta
                    })
                
                # AI's response text completed
                if event_type == "response.text.done":
                    text = event.get("text", response_buffer)
                    
                    # Save to storage
                    storage.interactions[session_id].append({
                        "role": "assistant",
                        "content": text,
                        "timestamp": datetime.utcnow()
                    })
                    
                    response_buffer = ""
                
                # AI's audio response (streamed in chunks)
                if event_type == "response.audio.delta":
                    audio_chunk = event.get("delta", "")
                    
                    # Forward audio to client
                    await websocket.send_json({
                        "type": "audio_response",
                        "audio": audio_chunk  # Already in base64
                    })
                
                # Response completed
                if event_type == "response.done":
                    await websocket.send_json({
                        "type": "response_completed"
                    })
                
                # Error from OpenAI
                if event_type == "error":
                    error_msg = event.get("error", {}).get("message", "Unknown error")
                    logger.error(f"OpenAI error: {error_msg}")
                    
                    await websocket.send_json({
                        "type": "error",
                        "message": error_msg
                    })
        
        # Start listening to OpenAI in the background
        import asyncio
        openai_task = asyncio.create_task(forward_openai_events())
        
        # Main loop: Receive audio from client and forward to OpenAI
        while True:
            # Receive message from client
            message = await websocket.receive_text()
            data = json.loads(message)
            
            message_type = data.get("type")
            
            if message_type == "audio":
                # Client is sending audio
                audio_base64 = data.get("audio", "")
                audio_bytes = base64.b64decode(audio_base64)
                
                # Stream to OpenAI
                await pipeline.stream_audio_input(audio_bytes)
                
                # Check if user finished speaking
                if data.get("completed", False):
                    # Tell OpenAI to process and respond
                    await pipeline.commit_audio_input()
            
            elif message_type == "stop":
                # Client wants to end the interview
                logger.info(f"Client requested stop for session {session_id}")
                break
            
            elif message_type == "ping":
                # Keep-alive ping
                await websocket.send_json({"type": "pong"})
    
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
    
    except Exception as e:
        logger.error(f"Error in realtime interview: {e}", exc_info=True)
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e)
            })
        except:
            pass
    
    finally:
        # Clean up: disconnect from OpenAI
        if pipeline:
            await pipeline.disconnect()
        
        # Cancel the OpenAI listening task
        if 'openai_task' in locals():
            openai_task.cancel()
        
        logger.info(f"Cleaned up session {session_id}")


@router.post("/realtime/session/{session_id}/start")
async def start_realtime_session(session_id: str):
    """
    Start a real-time interview session
    
    This is called before opening the WebSocket connection.
    It prepares the session and returns connection info.
    """
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Update session status
        session["status"] = "in_progress"
        session["started_at"] = datetime.utcnow()
        session["updated_at"] = datetime.utcnow()
        
        return {
            "session_id": session_id,
            "websocket_url": f"/api/interviews/realtime/{session_id}",
            "status": "ready",
            "message": "Connect to WebSocket to start streaming"
        }
    
    except Exception as e:
        logger.error(f"Failed to start realtime session: {e}")
        raise HTTPException(status_code=500, detail=str(e))
