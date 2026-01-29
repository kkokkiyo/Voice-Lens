import torch
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor, BitsAndBytesConfig
from qwen_vl_utils import process_vision_info
import io
import asyncio

class AIService:
    def __init__(self):
        self.model_id = "Qwen/Qwen2-VL-2B-Instruct"
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        # 1. 온디바이스 최적화: 4-bit 양자화 설정 (메모리 부족 'Killed' 방지)
        self.bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16
        )

        print(f"Loading model: {self.model_id} on {self.device}...")
        
        # 2. 모델 및 프로세서 로드
        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            self.model_id,
            quantization_config=self.bnb_config,
            device_map="auto"
        )
        
        # 이미지 해상도 제한 (온디바이스 성능 및 메모리 최적화)
        self.processor = AutoProcessor.from_pretrained(
            self.model_id,
            min_pixels=256*28*28,
            max_pixels=512*28*28
        )
        print("Model loaded successfully.")

    async def analyze_image(self, image_path: str) -> str:
        """
        main.py에서 받은 이미지 파일 경로를 읽어 분석한 후 텍스트로 반환
        """
        try:
            # 1. 파일 경로로부터 이미지 로드 (PIL Image 사용)
            # 이제 bytes-like object 에러가 발생하지 않습니다.
            image = Image.open(image_path).convert("RGB")

            # 2. 메시지 구성 (Qwen2-VL 전용 포맷)
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": image},
                        {
                            "type": "text", 
                            "text": "당신은 시각장애인을 돕는 친절한 안내 AI입니다. "
                                    "사진 속의 주요 상황과 눈에 띄는 위험 요소가 있다면 자세히 설명해 주세요."
                        },
                    ],
                }
            ]

            # 3. 전처리 및 추론 (이전 코드와 동일)
            text = self.processor.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            image_inputs, video_inputs = process_vision_info(messages)
            
            inputs = self.processor(
                text=[text],
                images=image_inputs,
                videos=video_inputs,
                padding=True,
                return_tensors="pt",
            ).to(self.device)

            with torch.no_grad():
                generated_ids = self.model.generate(
                    **inputs, 
                    max_new_tokens=256,
                    repetition_penalty=1.2 # 반복 방지 추가
                )
            
            generated_ids_trimmed = [
                out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            output_text = self.processor.batch_decode(
                generated_ids_trimmed, 
                skip_special_tokens=True, 
                clean_up_tokenization_spaces=False
            )

            return output_text[0]

        except Exception as e:
            return f"이미지 분석 중 오류가 발생했습니다: {str(e)}"
            
    # main.py에서 사용하는 별칭
    async def get_image_description(self, image_path: str) -> str:
        return await self.analyze_image(image_path)
        
class AIServiceError(Exception):
    """AI 서비스 처리 중 발생하는 커스텀 에러 클래스"""
    pass

# 싱글톤 패턴으로 서비스 인스턴스 생성
ai_service = AIService()
ai_service.get_image_description = ai_service.analyze_image