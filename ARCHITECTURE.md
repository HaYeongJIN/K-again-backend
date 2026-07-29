# Backend Architecture

## 개요

K-Again Backend는 **Layered Architecture**를 기반으로 설계되었습니다.

각 계층은 역할을 분리하여 유지보수성과 확장성을 높였으며, AI 추천 서비스와 인증 서비스를 독립적으로 관리할 수 있도록 구성했습니다.

현재 Backend는 Microsoft Azure Virtual Machine(Ubuntu)에 배포되어 Nginx와 Uvicorn을 통해 운영됩니다.

---

# 시스템 아키텍처

```text
Android Application
        │
 REST API (HTTPS)
        │
      Nginx
        │
     Uvicorn
        │
 FastAPI Backend
        │
 ┌──────┼────────┬─────────┐
 │      │        │         │
 ▼      ▼        ▼         ▼
Auth  Search   Place   TourAPI
Service Service Service
 │
 ▼
Google OAuth
 │
 ▼
JWT
```

---

# Layered Architecture

## API Layer

사용자의 HTTP 요청을 처리하는 계층입니다.

역할

- Request 검증
- Response 반환
- Service 호출

구성

```
app/api/
```

---

## Service Layer

비즈니스 로직을 수행하는 계층입니다.

역할

- 이미지 검색
- 관광지 추천
- TourAPI 호출
- Google 로그인
- JWT 발급

구성

```
app/services/
```

---

## Database Layer

데이터 저장소를 관리하는 계층입니다.

역할

- 사용자 정보 관리
- ChromaDB 검색
- SQLAlchemy ORM

구성

```
app/db/
```

---

## Model Layer

데이터 모델을 정의합니다.

역할

- SQLAlchemy Model
- Pydantic Schema

구성

```
app/models/
```

---

## Core Layer

프로젝트 전역 설정을 관리합니다.

역할

- 환경 변수
- JWT 설정
- FastAPI 초기화

구성

```
app/core/
```

---

# Authentication Architecture

Google OAuth 로그인 과정을 담당합니다.

```text
Android
    │
Google Login
    │
Google ID Token
    │
FastAPI
    │
GoogleService
    │
ID Token 검증
    │
AuthService
    │
회원 조회
 ├───────────────┐
 │               │
있음          없음
 │               │
로그인      회원가입
 │               │
 └──────┬────────┘
        │
     JWT 발급
        │
 Android
```

---

# Recommendation Flow

```text
Image Upload
      │
      ▼
DINOv3
      │
Image Embedding
      │
      ▼
ChromaDB
      │
Similarity Search
      │
      ▼
TourAPI
      │
      ▼
Recommendation Response
```

---

# 프로젝트 구조

```text
app
├── api/
│   ├── auth.py
│   ├── search.py
│   └── place.py
│
├── services/
│   ├── auth_service.py
│   ├── google_service.py
│   ├── recommendation_service.py
│   └── place_service.py
│
├── auth/
│   └── jwt.py
│
├── models/
├── db/
├── core/
├── utils/
└── main.py
```

---

# Deployment Architecture

운영 서버는 Microsoft Azure Virtual Machine(Ubuntu)에 배포되어 있습니다.

```text
Internet
    │
Nginx
    │
Uvicorn
    │
FastAPI
    │
├── Google OAuth
├── Recommendation
├── ChromaDB
└── TourAPI
```

### 구성 요소

- **Microsoft Azure Virtual Machine (Ubuntu)**
- **Nginx** : Reverse Proxy
- **Uvicorn** : ASGI Server
- **FastAPI** : Backend Framework
- **ChromaDB** : 벡터 데이터베이스
- **Google OAuth** : 사용자 인증
- **TourAPI** : 관광 데이터 제공

---

# Architecture Summary

| Layer | 역할 |
|--------|------|
| API | HTTP 요청 처리 |
| Service | 비즈니스 로직 |
| Authentication | Google OAuth 및 JWT |
| Database | SQLAlchemy, ChromaDB |
| AI | DINOv3 임베딩 및 벡터 검색 |
| External API | TourAPI 연동 |
| Infrastructure | Azure VM + Nginx + Uvicorn |