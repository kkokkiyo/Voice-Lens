# main.py

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.concurrency import run_in_threadpool
import aiofiles
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import uuid

# 모듈 import
from ai_service import ai_service, AIServiceError # ai_service 객체와 에러 클래스
from tts_service import text_to_speech
from schemas import AnalyzeResponse

# 1. API 태그 메타데이터 정의 (문서 그룹화)
tags_metadata = [
    {
        "name": "Analysis",
        "description": "이미지 분석 및 음성 변환 핵심 로직",
    },
    {
        "name": "Health Check",
        "description": "서버 상태 확인",
    },
]

# 2. 앱 생성 시 메타데이터 주입
app = FastAPI(
    title="Voice-Lens API",
    description="""
    ## Voice-Lens: 시각장애인을 위한 AI 이미지 해설 서비스
    
    이 API는 시각장애인의 정보 접근성을 높이기 위해 개발되었습니다.
    이미지를 업로드하면 **Google Gemini 2.5**가 상황을 분석하고, 
    **TTS(Text-to-Speech)** 엔진이 음성으로 안내합니다.
    
    ### 주요 기능
    * **이미지 분석:** 위험 요소 및 상황 묘사
    * **음성 변환:** 텍스트 결과를 MP3 음성 파일로 변환
    * **비동기 처리:** Non-blocking I/O를 통한 고성능 처리
    """,
    version="1.0.0",
    openapi_tags=tags_metadata,
    contact={
        "name": "Voice-Lens Team",
        "email": "team @voicelens.com",
    },
)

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

@app.get("/", tags=["Health Check"])
async def read_root():
    return {"message": "Voice-Lens API is running!"}

@app.post(
    "/analyze", 
    response_model=AnalyzeResponse, 
    tags=["Analysis"], # 그룹 지정
    summary="이미지 분석 및 음성 생성", # 짧은 요약
    description="이미지 파일을 받아 AI 분석 결과(텍스트)와 TTS 음성 파일 URL을 반환합니다." # 상세 설명
)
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
            # [수정] ai_service.get_image_description은 비동기 함수이므로 await로 직접 호출합니다.
            # run_in_threadpool을 사용하면 Coroutine 객체가 반환되어 TTS에서 오류가 발생합니다.
            description = await ai_service.get_image_description(file_path)
            
            # [유지] TTS 변환은 일반(동기) 함수이므로 run_in_threadpool을 그대로 사용합니다.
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
            print(f"AI 분석 실패: {e}")
            return AnalyzeResponse(
                status="error",
                description="AI 분석에 실패했습니다.",
                audio_url=None,
                message=str(e)
            )

    except HTTPException as http_e:
        raise http_e
    except Exception as e:
        raise e