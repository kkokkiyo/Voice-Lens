# main.py

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
import aiofiles
import os
import uuid

# 모듈 import
from ai_service import ai_service, AIServiceError # ai_service 객체와 에러 클래스
from tts_service import text_to_speech
from schemas import AnalyzeResponse

# 앱 생성
app = FastAPI(title="Voice-Lens API")

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 폴더 생성
UPLOAD_DIR = "temp_images"
AUDIO_DIR = "temp_audio"
for dir_path in [UPLOAD_DIR, AUDIO_DIR]:
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)

# 정적 파일 마운트
app.mount("/audio", StaticFiles(directory=AUDIO_DIR), name="audio")

# ---------------------------------------------------------
# ★ [복구] 글로벌 에러 핸들러 (서버 안전장치)
# ---------------------------------------------------------
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    print(f"서버 내부 오류: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "description": "서버 내부 오류로 인해 요청을 처리할 수 없습니다.",
            "audio_url": None,
            "message": f"Critical Server Error: {str(exc)}"
        },
    )

@app.get("/")
async def read_root():
    return {"message": "Voice-Lens API is running!"}

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_image(request: Request, file: UploadFile = File(...)):
    # 1. 파일 타입 검사
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="이미지 파일만 업로드 가능합니다.")

    try:
        # 2. 파일 저장 (비동기)
        file_extension = file.filename.split(".")[-1]
        unique_filename = f"{uuid.uuid4()}.{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        async with aiofiles.open(file_path, "wb") as out_file:
            content = await file.read()
            await out_file.write(content)

        # 3. 비즈니스 로직 (Threadpool 격리)
        try:
            # AI 분석
            description = await run_in_threadpool(ai_service.get_image_description, file_path)
            
            # TTS 변환
            audio_path = await run_in_threadpool(text_to_speech, description)
            
            # URL 생성
            audio_filename = os.path.basename(audio_path)
            audio_url = f"{str(request.base_url).rstrip('/')}/audio/{audio_filename}"

            return AnalyzeResponse(
                status="success",
                description=description,
                audio_url=audio_url,
                message="분석이 완료되었습니다."
            )
        
        except AIServiceError as e:
            # AI 서비스에서 의도적으로 발생시킨 에러 처리
            print(f"AI 분석 실패: {e}")
            return AnalyzeResponse(
                status="error", # 부분 실패
                description="AI 분석에 실패했습니다.",
                audio_url=None,
                message=str(e)
            )

    except HTTPException as http_e:
        raise http_e
    except Exception as e:
        # 예상치 못한 에러는 글로벌 핸들러로 던짐
        raise e