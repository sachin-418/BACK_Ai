from pydantic import BaseModel
from datetime import datetime
class ReportMetadata(BaseModel):
    session_id: str
    generated_at: datetime
    report_path: str
