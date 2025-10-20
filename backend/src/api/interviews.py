from fastapi import APIRouter, HTTPException, status, WebSocket, WebSocketDisconnect
from typing import List
import json
import base64
import uuid
from datetime import datetime
from src.models.schemas import (
    InterviewSession, InterviewSessionCreate, AudioProcessRequest, 
    AudioProcessResponse, WSMessage, InterviewConfig
)
from src.core.storage import storage
from src.voice_pipelines.factory import get_voice_pipeline
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/")
async def create_interview_session(session_data: InterviewSessionCreate):
    """Create a new interview session"""
    try:
        session_id = str(uuid.uuid4())
        session = {
            "id": session_id,
            "case_id": session_data.case_id,
            "status": "pending",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        storage.sessions[session_id] = session
        storage.interactions[session_id] = []
        return session
    except Exception as e:
        logger.error(f"Create interview session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create interview session"
        )

@router.get("/{session_id}")
async def get_interview_session(session_id: str):
    """Get interview session details"""
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview session not found"
            )
        return session
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get interview session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve interview session"
        )

@router.post("/{session_id}/start")
async def start_interview_session(session_id: str, config: InterviewConfig):
    """Start an interview session"""
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session["status"] = "in_progress"
        session["started_at"] = datetime.utcnow()
        session["updated_at"] = datetime.utcnow()
        
        return {"message": "Interview session started", "session": session}
    except Exception as e:
        logger.error(f"Start interview session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start interview session"
        )

@router.post("/{session_id}/end")
async def end_interview_session(session_id: str):
    """End an interview session"""
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session["status"] = "completed"
        session["ended_at"] = datetime.utcnow()
        session["updated_at"] = datetime.utcnow()
        
        return {"message": "Interview session ended", "session": session}
    except Exception as e:
        logger.error(f"End interview session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to end interview session"
        )

@router.post("/{session_id}/audio")
async def process_audio(session_id: str, audio_request: AudioProcessRequest):
    """Process audio input for interview session"""
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        # Decode base64 audio data
        audio_data = base64.b64decode(audio_request.audio_data)
        
        # Get voice pipeline
        voice_pipeline = get_voice_pipeline()
        
        # Get session context
        case = storage.cases.get(session["case_id"])
        interactions = storage.interactions.get(session_id, [])
        
        context = {
            "session_id": session_id,
            "case_info": case,
            "conversation_history": interactions
        }
        
        # Process audio through voice pipeline
        result = await voice_pipeline.process_voice_input(audio_data, context)
        
        # Save interaction
        interaction = {
            "role": "user",
            "content": result["transcription"],
            "timestamp": datetime.utcnow()
        }
        storage.interactions[session_id].append(interaction)
        
        ai_interaction = {
            "role": "assistant", 
            "content": result["ai_response"],
            "timestamp": datetime.utcnow()
        }
        storage.interactions[session_id].append(ai_interaction)
        
        return {
            "transcription": result["transcription"],
            "ai_response": result["ai_response"],
            "audio_url": None
        }
        
    except Exception as e:
        logger.error(f"Audio processing error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process audio"
        )

# WebSocket endpoint for real-time interview
@router.websocket("/ws/{session_id}")
async def websocket_interview(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time interview communication"""
    await websocket.accept()
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process based on message type
            if message["type"] == "audio":
                # Process audio input
                audio_data = base64.b64decode(message["audio_data"])
                voice_pipeline = get_voice_pipeline()
                
                # TODO: Get proper context and user validation
                context = {"session_id": session_id}
                result = await voice_pipeline.process_voice_input(audio_data, context)
                
                # Send response back to client
                response = {
                    "type": "audio_response",
                    "transcription": result["transcription"],
                    "ai_response": result["ai_response"],
                    "success": result["success"]
                }
                await websocket.send_text(json.dumps(response))
                
            elif message["type"] == "text":
                # Process text input
                voice_pipeline = get_voice_pipeline()
                context = {"session_id": session_id}
                
                ai_response = await voice_pipeline.get_ai_response(
                    message["content"], 
                    context
                )
                
                response = {
                    "type": "text_response",
                    "ai_response": ai_response
                }
                await websocket.send_text(json.dumps(response))
                
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.close(code=1000)
