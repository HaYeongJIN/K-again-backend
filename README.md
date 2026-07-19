# 🇰🇷 다시 만난 한국 (K-Again) Backend

> **2026 관광데이터 활용 공모전**
>
> 해외 여행지 사진 또는 여행 분위기를 기반으로 비슷한 국내 관광지를 추천하는 AI 기반 관광 추천 시스템의 Backend 프로젝트입니다.

---

# 📖 프로젝트 소개

**다시 만난 한국(K-Again)** 은 사용자가 해외 여행지 사진을 업로드하거나 여행 분위기를 입력하면,
AI가 이미지를 분석하여 비슷한 국내 관광지를 추천하는 서비스입니다.

Backend는 Android 애플리케이션과 AI 모델 사이에서 다음과 같은 역할을 수행합니다.

- REST API 제공
- 이미지 임베딩 생성
- 벡터 데이터베이스 검색
- 관광지 추천
- 한국관광공사 TourAPI 연동
- 관광지 상세 정보 제공

Android 애플리케이션은 AI 모델이나 TourAPI를 직접 사용하지 않으며,
모든 처리는 Backend를 통해 수행됩니다.

---

# 🎯 주요 기능

## 🖼️ 이미지 기반 관광지 추천

사용자가 업로드한 이미지를 DINOv3 모델을 이용하여 임베딩한 후,
ChromaDB에서 가장 유사한 관광지를 검색합니다.

---

## 📍 관광지 상세 정보 조회

추천된 관광지의 상세 정보를 한국관광공사 TourAPI를 통해 조회합니다.

---

## 🗺️ 주변 관광 정보 조회

선택한 관광지 주변의

- 관광지
- 음식점
- 편의시설

정보를 제공합니다.

---

## 🤖 AI 기반 추천

Backend에서

- 이미지 임베딩 생성
- 벡터 검색
- 추천 결과 생성

을 수행합니다.

---

# 🏗️ 시스템 구조

```text
                Android Application
                        │
                 REST API (HTTP)
                        │
                FastAPI Backend
                        │
      ┌─────────────────┼─────────────────┐
      │                 │                 │
      ▼                 ▼                 ▼
 Image Embedding   Recommendation     TourAPI
   (DINOv3)           Service         Integration
      │
      ▼
   ChromaDB
(Vector Database)
```

---

# 📂 프로젝트 구조

```text
app
├── api/            # REST API Router
├── core/           # 환경설정 및 서버 초기화
├── db/             # ChromaDB 관리
├── models/         # Request / Response Model
├── services/       # 비즈니스 로직
├── utils/          # 공통 유틸리티
└── main.py         # FastAPI Entry Point

Tourism_VectorDB/   # ChromaDB Persistent Database
```

---

# ⚙️ 기술 스택

## Backend

- Python 3.11.9
- FastAPI
- Uvicorn

## AI

- PyTorch
- HuggingFace Transformers
- DINOv3

## Database

- ChromaDB (PersistentClient)

## External API

- 한국관광공사 TourAPI

---

# 🚀 실행 방법

## 1. 저장소 Clone

```bash
git clone https://github.com/your-repository/K-again-backend.git
```

---

## 2. 가상환경 생성

```bash
python -m venv .venv
```

---

## 3. 패키지 설치

```bash
pip install -r requirements.txt
```

---

## 4. 환경 변수 설정

예시

```env
TOUR_API_KEY=YOUR_API_KEY
VECTOR_DB_PATH=./Tourism_VectorDB
```

---

## 5. 서버 실행

```bash
uvicorn app.main:app --reload
```

기본 주소

```
http://localhost:8000
```

Swagger

```
http://localhost:8000/docs
```

---

# 📚 프로젝트 문서

프로젝트의 자세한 내용은 아래 문서를 참고하세요.

| 문서 | 설명 |
|------|------|
| ARCHITECTURE.md | Backend 구조 및 설계 |
| API.md | REST API 명세 |
| MODEL.md | AI 모델 및 추천 알고리즘 |
| DATABASE.md | ChromaDB 및 데이터 구축 |
| DEPLOY.md | 실행 및 배포 |
| CONTRIBUTING.md | 개발 규칙 |
| CHANGELOG.md | 변경 내역 |

---

# 🤝 Android 프로젝트와의 관계

Backend는 Android 프로젝트와 완전히 분리되어 개발됩니다.

Android는 Backend API만 호출하며,

- AI 모델
- ChromaDB
- TourAPI

에는 직접 접근하지 않습니다.

Backend와 Android는 REST API Contract를 기준으로 통신합니다.

---

# 🛣️ 개발 로드맵

### 완료

- FastAPI 구축
- DINOv3 이미지 임베딩
- ChromaDB 연동
- 이미지 검색 API
- TourAPI 연동

### 진행 중

- Android 연동
- API 계약 확정
- 추천 알고리즘 개선

### 예정

- 텍스트 검색
- Image + Text Ensemble Search
- Docker 배포
- Cloud 배포
- 캐싱 적용
- 인증 기능 추가

---

# 📄 License

본 프로젝트는 2026 관광데이터 활용 공모전 출품작입니다.
