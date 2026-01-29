from pydantic import BaseModel
from typing import Optional

class AnalyzeResponse(BaseModel):
    status: str
    description: str
    audio_url: Optional[str] = None
    message: str

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "description": "바닥에 전선이 널려 있어 위험합니다.",
                "audio_url": "[http://127.0.0.1:8000/audio/example.mp3](http://127.0.0.1:8000/audio/example.mp3)",
                "message": "처리가 완료되었습니다."
            }
        }
