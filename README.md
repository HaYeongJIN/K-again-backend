# 🇰🇷 다시 만난 한국 (K-Again) Backend

> **2026 관광데이터 활용 공모전**
>
> 해외 여행지 사진 또는 여행 분위기를 기반으로 비슷한 국내 관광지를 추천하는 AI 기반 관광 추천 시스템의 Backend 프로젝트입니다.

---

# 프로젝트 소개

**다시 만난 한국(K-Again)** 은 사용자가 해외 여행지 사진을 업로드하거나 여행 분위기를 입력하면 AI가 이미지를 분석하여 비슷한 국내 관광지를 추천하는 서비스입니다.

Backend는 Android 애플리케이션과 AI 모델 사이에서 다음과 같은 역할을 수행합니다.

- REST API 제공
- Google OAuth 인증
- JWT 기반 사용자 인증
- 이미지 임베딩 생성
- 벡터 데이터베이스 검색
- 관광지 추천
- 한국관광공사 TourAPI 연동
- 관광지 상세 정보 및 주변 관광 정보 제공

현재 Backend는 **Microsoft Azure Virtual Machine(Ubuntu)** 에 배포되어 Android 애플리케이션과 연동하여 운영 환경에서 테스트하고 있습니다.

---

# 주요 기능

## 이미지 기반 관광지 추천

- DINOv3 기반 이미지 임베딩 생성
- ChromaDB 벡터 검색
- 유사한 국내 관광지 추천

---

## 관광지 상세 정보 조회

- 한국관광공사 TourAPI 연동
- 관광지 상세 정보 제공

---

## 주변 관광 정보 조회

선택한 관광지 주변의

- 관광지
- 음식점
- 편의시설

정보를 제공합니다.

---

## Google OAuth 로그인

Google Identity Services(GIS)를 이용한 OAuth 로그인을 지원합니다.

Backend에서는

- Google ID Token 검증
- 회원 자동 가입
- 기존 회원 로그인
- JWT Access Token 발급

과정을 수행합니다.

Android와 Web 모두 동일한 Backend 인증 API를 사용합니다.

---

# 시스템 구조

```text
                Android Application
                        │
                 REST API (HTTP)
                        │
                    Nginx
                        │
                     Uvicorn
                        │
                FastAPI Backend
                        │
      ┌─────────────────┼─────────────────┐
      │                 │                 │
      ▼                 ▼                 ▼
 Authentication   Recommendation     TourAPI
     Service          Service      Integration
      │                 │
      ▼                 ▼
 Google OAuth      Image Embedding
      │                 │
      ▼                 ▼
   JWT 발급          ChromaDB
```

---

# 프로젝트 구조

```text
app
├── api/            # REST API Router
├── auth/           # JWT 인증
├── core/           # 설정 및 초기화
├── db/             # Database
├── models/         # SQLAlchemy / Pydantic
├── services/       # Business Logic
├── utils/          # Utility
└── main.py

Tourism_VectorDB/
```

---

# 기술 스택

## Backend

- Python 3.11
- FastAPI
- SQLAlchemy
- Uvicorn
- Pydantic

## AI

- PyTorch
- HuggingFace Transformers
- DINOv3

## Database

- ChromaDB (PersistentClient)

## Authentication

- Google OAuth 2.0
- Google Identity Services
- JWT

## Infrastructure

- Microsoft Azure Virtual Machine (Ubuntu)
- Nginx

## External API

- 한국관광공사 TourAPI

---

# 실행 및 배포

## 로컬 개발

### 저장소 Clone

```bash
git clone https://github.com/HaYeongJIN/K-again-backend.git
```

### 가상환경

```bash
python -m venv .venv
```

### 패키지 설치

```bash
pip install -r requirements.txt
```

### 환경 변수

```env
TOUR_API_KEY=

VECTOR_DB_PATH=

GOOGLE_CLIENT_ID=

JWT_SECRET_KEY=

JWT_ALGORITHM=HS256

ACCESS_TOKEN_EXPIRE_MINUTES=60
```

### 개발 서버 실행

```bash
uvicorn app.main:app --reload
```

Swagger

```
http://localhost:8000/docs
```

---

## 운영 환경

현재 Backend는 **Microsoft Azure Virtual Machine(Ubuntu)** 에 배포되어 운영 중입니다.

### 서버 구성

```text
Android
    │
Internet
    │
Nginx
    │
Uvicorn
    │
FastAPI
 ├── Google OAuth
 ├── ChromaDB
 ├── DINOv3
 └── TourAPI
```

### 운영 서버 실행

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

운영 환경에서는 Nginx가 Reverse Proxy 역할을 수행하며,
Azure VM에서는 systemd를 통해 FastAPI 서버를 관리합니다.

---

# 프로젝트 문서

| 문서 | 설명 |
|------|------|
| README.md | 프로젝트 소개 |
| ARCHITECTURE.md | 시스템 구조 |
| API.md | REST API 명세 |
| DATABASE.md | 데이터베이스 구조 |
| MODEL.md | AI 모델 및 추천 알고리즘 |

---

# 개발 로드맵

## 완료

- FastAPI 구축
- DINOv3 이미지 임베딩
- ChromaDB 연동
- 이미지 검색 API
- TourAPI 연동
- Google OAuth 로그인
- Google ID Token 검증
- JWT 인증
- 회원 자동 가입
- Azure VM 배포
- Nginx Reverse Proxy 구성

---

## 진행 중

- 카카오 로그인
- 네이버 로그인

---

## 예정

- 텍스트 검색
- Image + Text Ensemble Search
- Docker 배포
- Refresh Token
- 권한(Role) 관리
- 성능 최적화

---

# License

본 프로젝트는 **2026 관광데이터 활용 공모전** 출품작입니다.