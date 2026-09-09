# Backend Architecture

## 1. 개요

K-Again Backend는 **Layered Architecture**를 기반으로 구성된 FastAPI 서버입니다.

Android 클라이언트의 요청을 API Layer에서 받고, Service Layer에서 비즈니스 로직을 수행합니다. 인증, 이미지 추천, 관광지 상세 조회, 지도 경로 조회를 각각의 기능으로 분리합니다.

운영 환경에서는 Azure VM(Ubuntu)에서 Uvicorn으로 FastAPI를 실행하고 Nginx를 Reverse Proxy로 사용합니다.

---

# 2. 시스템 아키텍처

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
 ┌──────┼──────────────┬──────────┐
 │      │              │          │
 ▼      ▼              ▼          ▼
Auth  Search         Place       Map
 │      │              │          │
 │      ▼              ▼          ▼
 │   DINOv3         TourAPI    Naver Maps
 │      │
 │      ▼
 │   ChromaDB
 │
 ▼
Google / Naver OAuth
 │
 ▼
JWT
```

FastAPI에는 Search, Place, Authentication, Map Router가 등록되어 있습니다.

---

# 3. Layered Architecture

## API Layer

HTTP 요청과 응답을 담당합니다.

```text
app/api/
├── search.py
├── place.py
└── map.py
```

Authentication API는 `app/auth/api/` 아래에 구성되어 있습니다.

---

## Service Layer

비즈니스 로직을 담당합니다.

```text
app/services/
├── embedding_service.py
├── recommendation_service.py
├── search_service.py
├── place_service.py
└── map_service.py
```

추천 흐름은 `recommendation_service`에서 임베딩을 생성하고 `search_service`에서 ChromaDB를 검색하는 구조입니다.

---

## Authentication Layer

OAuth 인증과 JWT 발급/검증을 담당합니다.

```text
app/auth/
├── api/
├── core/
├── entities/
├── models/
├── repositories/
└── services/
```

Google과 Naver 로그인을 지원하며 로그인 성공 후 JWT Access Token을 생성합니다.

---

## Database Layer

두 종류의 저장소를 사용합니다.

- SQLite + SQLAlchemy: 사용자 정보
- ChromaDB: 관광지 이미지 임베딩

ChromaDB는 `PersistentClient`로 연결하고 `tourism_images` collection을 사용합니다.

---

## Model Layer

Pydantic request/response model과 SQLAlchemy Entity를 정의합니다.

```text
app/models/
app/auth/models/
app/auth/entities/
```

검색 결과는 `SearchResponse` 안에 `SearchResult` 목록으로 반환됩니다.

---

## Core Layer

환경 변수, 상수, 서버 시작 시 초기화 로직을 관리합니다.

```text
app/core/
├── config.py
└── startup.py
```

서버 시작 시 ChromaDB, DINOv3, 사용자 DB를 초기화합니다.

---

# 4. Recommendation Architecture

```text
Image Upload
      │
      ▼
PIL Image → RGB
      │
      ▼
AutoImageProcessor
      │
      ▼
DINOv3 Large
      │
      ▼
CLS Token
      │
      ▼
L2 Normalization
      │
      ▼
Embedding
      │
      ▼
ChromaDB
      │
      ▼
Top-K Search
      │
      ▼
content_id
      │
      ▼
TourAPI detailCommon2
      │
      ▼
SearchResponse
```

현재 DINOv3 모델은 `facebook/dinov3-vitl16-pretrain-lvd1689m`을 사용하며 `outputs.last_hidden_state[:, 0]`의 CLS token을 임베딩으로 사용한 뒤 L2 normalization을 적용합니다.

현재 검색 개수는 `TOP_K = 5`입니다.

---

# 5. Authentication Architecture

## Google

```text
Android
   │
Google Login
   │
Google ID Token
   │
POST /auth/google/login
   │
GoogleService
   │
ID Token Verification
   │
AuthService
   │
UserRepository
   │
JWT Access Token
   │
Android
```

## Naver

```text
Client
   │
GET /auth/naver/login
   │
Naver Authorization
   │
GET /auth/naver/callback
   │
Naver Access Token
   │
Naver User Info
   │
UserRepository
   │
JWT Access Token
   │
KAgain Deep Link
```

현재 인증 Router에는 Android용 Bearer JWT 흐름과 웹용 HttpOnly cookie 흐름을 포함한
Google 로그인, Naver 로그인/Callback, JWT 기반 `/auth/me`, 웹 로그아웃이 구현되어 있습니다.

---

# 6. Place / External API Architecture

이미지 검색 결과의 `content_id`를 이용해 TourAPI에서 관광지 상세 정보를 조회합니다.

```text
ChromaDB Search
      │
      ▼
content_id
      │
      ▼
TourAPI detailCommon2
      │
      ▼
title / address / image
overview / homepage / coordinates
```

TourAPI 연결 실패는 503, TourAPI 자체 오류는 502, 관광지 미존재는 404로 처리합니다.
웹은 `/places/batch`로 최대 10개 장소를 부분 성공 방식으로 조회하고, 선택한 장소에 대해
`/places/{content_id}/detail`과 `/places/{content_id}/nearby`를 추가 호출합니다.

지도 경로 조회는 Naver Map Directions API를 사용합니다.

```text
GET /map/directions
        │
        ▼
MapService
        │
        ▼
Naver Map Directions API
```

---

# 7. 프로젝트 구조

```text
app/
├── api/
│   ├── search.py
│   ├── place.py
│   └── map.py
│
├── auth/
│   ├── api/
│   │   └── auth.py
│   ├── core/
│   ├── entities/
│   ├── models/
│   ├── repositories/
│   └── services/
│       ├── auth_service.py
│       ├── google_service.py
│       └── naver_service.py
│
├── core/
│   ├── config.py
│   └── startup.py
│
├── db/
│   └── chroma.py
│
├── models/
│   ├── place_response.py
│   └── search_response.py
│
├── services/
│   ├── embedding_service.py
│   ├── map_service.py
│   ├── place_service.py
│   ├── recommendation_service.py
│   └── search_service.py
│
└── main.py
```

---

# 8. Deployment Architecture

```text
Internet
   │
   ▼
 Nginx
   │
   ▼
Uvicorn
   │
   ▼
FastAPI
 ┌─┴───────────────┐
 │                 │
 ▼                 ▼
AI / Vector      External APIs
Search           ├── TourAPI
├── DINOv3       └── Naver Maps
└── ChromaDB
```

운영 환경은 Microsoft Azure Virtual Machine(Ubuntu)을 기반으로 합니다.

---

# 9. Architecture Summary

| 영역 | 구현 |
|---|---|
| API | FastAPI Router |
| Business Logic | Service Layer |
| Authentication | Google OAuth, Naver OAuth, JWT |
| User DB | SQLite + SQLAlchemy |
| Vector DB | ChromaDB PersistentClient |
| AI | DINOv3 Large |
| Tourism Data | 한국관광공사 TourAPI |
| Map | Naver Map Directions API |
| ASGI Server | Uvicorn |
| Reverse Proxy | Nginx |
| Infrastructure | Azure VM (Ubuntu) |