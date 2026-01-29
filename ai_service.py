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

    async def analyze_image(self, image_data: bytes) -> str:
        """
        FastAPI 등에서 받은 이미지 바이트 데이터를 분석하여 텍스트로 반환
        """
        try:
            # 바이트 데이터를 PIL 이미지로 변환
            image = Image.open(io.BytesIO(image_data)).convert("RGB")

            # 3. 메시지 구성 (시각장애인 보조용 프롬프트)
            messages = [
                {
                    "role": "user",
                    "content": [
                        {"type": "image", "image": image},
                        {
                            "type": "text", 
                            "text": "Analyze this image and describe the surroundings and any hazards for a visually impaired person. 답변은 한국어로 해줘."
                        },
                    ],
                }
            ]

            # 4. 입력 데이터 전처리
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

            # 5. 비동기 환경에서 추론 실행 (Blocking 방지를 위해 run_in_executor 사용 고려 가능)
            with torch.no_grad():
                generated_ids = self.model.generate(
                    **inputs,
                    max_new_tokens=150,      # 너무 길어지면 반복될 확률이 높으므로 적당히 제한
                    do_sample=True,          # 약간의 창의성을 허용
                    temperature=0.7,         # 너무 높으면 헛소리, 너무 낮으면 반복
                    top_p=0.9,               # 상위 확률 단어들만 선택
                    repetition_penalty=1.2,  # 같은 단어 반복 시 감점 (반복 해결의 핵심!)
                    pad_token_id=self.processor.tokenizer.pad_token_id,
                    eos_token_id=self.processor.tokenizer.eos_token_id
                )
            
            # 결과 디코딩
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

# 싱글톤 패턴으로 서비스 인스턴스 생성
ai_service = AIService()