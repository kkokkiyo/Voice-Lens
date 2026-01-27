# 🎙️ Voice Lens (AI Visual Assistant)

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688?logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31.0-FF4B4B?logo=streamlit&logoColor=white)
![Gemini](https://img.shields.io/badge/AI-Gemini%202.5%20Flash-8E75B2?logo=google&logoColor=white)

> **"소리로 세상을 보다"** > 시각장애인을 위한 실시간 AI 이미지 해설 및 음성 안내 서비스

## 📖 프로젝트 개요
**Voice Lens**는 시각장애인이 주변 환경을 파악하고 위험 요소를 피할 수 있도록 돕는 보조 공학 솔루션입니다. 사용자가 촬영한 이미지를 **생성형 AI(Google Gemini)**가 분석하고, 이를 **음성(TTS)**으로 즉시 변환하여 들려줍니다.

## 🚀 주요 기능
* **📸 상황 인지 분석:** 단순 객체 인식을 넘어, "바닥에 전선이 널려 있어 위험합니다"와 같은 맥락 중심의 해설 제공
* **🔊 실시간 음성 안내:** 분석된 텍스트를 즉시 MP3 스트리밍으로 제공 (TTS)
* **⚡ 고성능 비동기 서버:** FastAPI의 `Async/Await` 및 `Non-blocking I/O`를 적용하여 다중 접속 환경에서도 지연 없는 처리

## 🛠️ 기술 스택 (Tech Stack)
| 분류 | 기술 | 비고 |
| :--- | :--- | :--- |
| **Backend** | Python, FastAPI | REST API 서버, 비동기 처리 |
| **Frontend** | Streamlit | 사용자 인터페이스 (Web) |
| **AI Model** | Google Gemini 2.5 Flash | Image-to-Text (Vision) |
| **TTS** | gTTS (Google TTS) | Text-to-Speech |
| **Infra** | Local Server | `aiofiles` 기반 비동기 파일 시스템 |

## 🏗️ 시스템 아키텍처
```mermaid
graph LR
    A["User (Streamlit)"] -->|Upload Image| B["FastAPI Server"]
    B -->|"Save File (Async)"| C["Local Storage"]
    B -->|"Request Analysis"| D["Google Gemini API"]
    D -->|"Return Description"| B
    B -->|"Convert to Audio"| E["TTS Engine"]
    E -->|"Save MP3"| C
    B -->|"Return JSON + Audio URL"| A
    A -->|"Play Audio"| User

```

## 💾 설치 및 실행 방법

### 1. 프로젝트 클론

```bash
git clone [https://github.com/your-repo/Voice-Lens.git](https://github.com/your-repo/Voice-Lens.git)
cd Voice-Lens

```

### 2. 가상환경 설정 및 패키지 설치

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

```

### 3. 환경 변수 설정 (.env)

루트 디렉토리에 `.env` 파일을 생성하고 API 키를 입력하세요.

```env
GOOGLE_API_KEY=your_google_api_key_here

```

### 4. 서버 실행

**터미널 1 (Backend):**

```bash
uvicorn main:app --reload

```

**터미널 2 (Frontend):**

```bash
streamlit run app.py

```

## 📂 API 명세 (Swagger UI)

서버 실행 후 아래 주소에서 API 문서를 확인할 수 있습니다.

* **URL:** `http://127.0.0.1:8000/docs`
* **Test:** `/analyze` 엔드포인트에서 이미지 업로드 테스트 가능

## 👨‍💻 팀원 (Contributors)

* **Team Leader & Backend:** [이름] - 아키텍처 설계, API 개발
* **AI Engineer:** [이름] - 프롬프트 엔지니어링, 모델 연동
* **Frontend:** [이름] - UI/UX 구현

---

© 2026 Voice Lens Team. All Rights Reserved.