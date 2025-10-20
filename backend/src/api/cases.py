from fastapi import APIRouter, HTTPException, status
from typing import List
from src.core.storage import storage
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/")
async def get_cases():
    """Get all available cases"""
    try:
        cases = list(storage.cases.values())
        return cases
    except Exception as e:
        logger.error(f"Get cases error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cases"
        )

@router.get("/{case_id}")
async def get_case(case_id: str):
    """Get a specific case by ID"""
    try:
        case = storage.cases.get(case_id)
        if not case:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Case not found"
            )
        return case
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get case error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve case"
        )

@router.get("/category/{case_type}")
async def get_cases_by_type(case_type: str):
    """Get cases filtered by type"""
    try:
        cases = [case for case in storage.cases.values() if case["case_type"] == case_type]
        return cases
    except Exception as e:
        logger.error(f"Get cases by type error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cases by type"
        )

@router.get("/difficulty/{difficulty}")
async def get_cases_by_difficulty(difficulty: str):
    """Get cases filtered by difficulty"""
    try:
        cases = [case for case in storage.cases.values() if case["difficulty"] == difficulty]
        return cases
    except Exception as e:
        logger.error(f"Get cases by difficulty error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve cases by difficulty"
        )
