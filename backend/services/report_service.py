class ReportService:
    async def generate(self, session_id: str):
        return f"/tmp/report_{session_id}.pdf"
