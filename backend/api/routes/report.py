"""
Report generation API routes.

Why this file exists:
    Generates professional PDF reports from assessment sessions.

Input: GET /report/{session_id}
Output: PDF file download
"""
from fastapi import APIRouter
from fastapi.responses import FileResponse
from backend.services.report_service import ReportService

router = APIRouter()
report_service = ReportService()

@router.get("/report/{session_id}")
async def get_report(session_id: str):
    """Generate and download assessment report."""
    pdf_path = await report_service.generate(session_id)
    return FileResponse(pdf_path, media_type="application/pdf", filename=f"report_{session_id}.pdf")
