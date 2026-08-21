"""
Assessment history API routes.

Why this file exists:
    Lists previous assessment sessions for the user.

Input: GET /history
Output: List of past assessments
"""
from fastapi import APIRouter, Query
from typing import List

router = APIRouter()

@router.get("/history")
async def get_history(limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)):
    """List previous assessment sessions."""
    # Simplified: in production, query from database
    return {"total": 0, "items": []}
