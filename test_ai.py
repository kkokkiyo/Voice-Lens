import asyncio
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
from ai_service import ai_service  # 작성한 ai_service.py에서 인스턴스 가져오기

async def test_inference():
    print("=== Voice-Lens AI Service Test ===")
    
    # 1. 테스트할 이미지 경로 설정 (본인 환경의 이미지 경로로 수정하세요)
    # 현재 디렉토리에 test_image.jpg가 있다고 가정합니다.
    image_path = "제목 없음.png" 
    
    if not os.path.exists(image_path):
        print(f"오류: {image_path} 파일이 없습니다. 테스트용 이미지를 준비해주세요.")
        return

    # 2. 이미지를 바이트로 읽기 (FastAPI가 받는 형식과 동일하게 시뮬레이션)
    with open(image_path, "rb") as f:
        image_bytes = f.read()

    print("이미지 분석 시작... (첫 실행 시 모델 로딩으로 인해 시간이 걸릴 수 있습니다)")
    
    # 3. 분석 함수 호출
    result = await ai_service.analyze_image(image_bytes)

    print("\n" + "="*30)
    print("분석 결과:")
    print(result)
    print("="*30 + "\n")

if __name__ == "__main__":
    # 비동기 함수 실행
    asyncio.run(test_inference())