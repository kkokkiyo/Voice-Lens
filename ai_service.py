# ai_service.py
import PIL.Image
from google import genai
from config import GOOGLE_API_KEY, GEMINI_MODEL

class AIServiceError(Exception):
    """Custom exception for AI service errors."""
    pass

class AI_Service:
    _client = None

    @classmethod
    def get_client(cls):
        if cls._client is None:
            if not GOOGLE_API_KEY:
                raise AIServiceError("GOOGLE_API_KEY가 설정되지 않았습니다.")
            
            try:
                cls._client = genai.Client(api_key=GOOGLE_API_KEY)
            except Exception as e:
                raise AIServiceError(f"Google AI 클라이언트 초기화 실패: {e}")
        return cls._client

    def get_image_description(self, image_path: str) -> str:
        """
        Analyzes an image and returns a description for the visually impaired.
        """
        try:
            client = self.get_client()
            img = PIL.Image.open(image_path)
            prompt = (
                "이 이미지는 시각장애인을 위해 묘사되어야 해. "
                "눈앞에 무엇이 있는지, 위험 요소는 없는지 한국어로 구체적으로 설명해줘."
            )
            response = client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[prompt, img]
            )
            
            # 결과 텍스트 반환
            if response.text:
                return response.text
            else:
                return "AI가 설명을 생성하지 못했습니다."
        except AIServiceError as e:
            # Re-raise the specific error for the caller to handle
            raise e
        except Exception as e:
            # For other unexpected errors, wrap them in our custom exception
            print(f"AI Error: {e}")
            raise AIServiceError(f"AI 분석 오류: {str(e)}")

# Create a single instance of the service
ai_service = AI_Service()