from fastapi import APIRouter, HTTPException, status
from typing import List
import uuid
from datetime import datetime
from src.core.storage import storage
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/")
async def generate_report(session_id: str):
    """Generate performance report for an interview session"""
    try:
        session = storage.sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        interactions = storage.interactions.get(session_id, [])
        case = storage.cases.get(session["case_id"])
        
        # Simple report generation
        user_messages = [i for i in interactions if i["role"] == "user"]
        total_words = sum(len(msg["content"].split()) for msg in user_messages)
        
        report = {
            "id": str(uuid.uuid4()),
            "session_id": session_id,
            "case_id": session["case_id"],
            "case_title": case["title"] if case else "Unknown Case",
            "performance_metrics": {
                "total_duration": 0,  # TODO: Calculate from timestamps
                "total_words": total_words,
                "response_count": len(user_messages),
                "overall_score": 7.5  # Placeholder score
            },
            "transcript": _build_transcript(interactions),
            "key_insights": [
                "Good problem-solving approach",
                "Clear communication style",
                "Structured thinking demonstrated"
            ],
            "improvement_suggestions": [
                "Practice quantitative estimation",
                "Work on synthesizing insights",
                "Consider business implications more"
            ],
            "created_at": datetime.utcnow()
        }
        
        storage.reports[report["id"]] = report
        return report
        
    except Exception as e:
        logger.error(f"Generate report error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate report"
        )

def _build_transcript(interactions):
    """Build a simple transcript from interactions"""
    transcript_lines = []
    for interaction in interactions:
        role = "Candidate" if interaction["role"] == "user" else "Interviewer"
        content = interaction["content"]
        timestamp = interaction["timestamp"].strftime("%H:%M:%S")
        transcript_lines.append(f"[{timestamp}] {role}: {content}")
    return "\n".join(transcript_lines)

@router.get("/{report_id}")
async def get_report(report_id: str):
    """Get a specific report by ID"""
    try:
        report = storage.reports.get(report_id)
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get report error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve report"
        )

@router.get("/session/{session_id}")
async def get_report_by_session(session_id: str):
    """Get report for a specific session"""
    try:
        # Find report by session_id
        report = None
        for r in storage.reports.values():
            if r["session_id"] == session_id:
                report = r
                break
        
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found for this session"
            )
        return report
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get report by session error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve report"
        )
