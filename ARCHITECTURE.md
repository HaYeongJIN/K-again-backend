# Backend Architecture

## 개요

K-Again Backend는 **Layered Architecture**를 기반으로 설계되었습니다.

각 계층은 하나의 책임만 가지도록 분리하여 유지보수성과 확장성을 높였으며,
Android 애플리케이션은 Backend의 REST API만 호출하도록 구성했습니다.

AI 모델(DINOv3), Vector Database(ChromaDB), TourAPI는 모두 Backend 내부에서 관리됩니다.

---

# 시스템 구조

```text
                Android Application
                        │
                  HTTP REST API
                        │
                        ▼
               FastAPI Backend
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
 Search API       Place API       Startup
        │               │               │
        ▼               ▼               ▼
Recommendation   Place Service   Model Loading
   Service              │
        │               ▼
        ▼           TourAPI
Embedding Service
        │
        ▼
 Search Service
        │
        ▼
     ChromaDB
```

---

# 프로젝트 구조

```text
app
├── api
│   ├── search.py
│   └── place.py
│
├── core
│   ├── config.py
│   └── startup.py
│
├── db
│   └── chroma.py
│
├── models
│   ├── request.py
│   ├── search_response.py
│   └── place_response.py
│
├── services
│   ├── embedding_service.py
│   ├── recommendation_service.py
│   ├── search_service.py
│   └── place_service.py
│
└── main.py
```

---

# 계층별 역할

## API Layer

**위치**

```text
app/api
```

REST API Endpoint를 제공합니다.

현재 제공하는 API는 다음과 같습니다.

- POST `/search`
- GET `/places/{content_id}`

API Layer는

- Request 수신
- 입력 검증
- Service 호출
- Response 반환

만 수행하며, 비즈니스 로직은 포함하지 않습니다.

---

## Service Layer

**위치**

```text
app/services
```

Backend의 핵심 비즈니스 로직을 담당합니다.

현재 4개의 서비스로 구성되어 있습니다.

### Recommendation Service

이미지 검색의 전체 흐름을 제어합니다.

처리 순서

```text
Image

↓

Embedding 생성

↓

Vector Search

↓

검색 결과 반환
```

사용 함수

```python
recommend(image)
```

---

### Embedding Service

이미지를 AI 모델(DINOv3)로 변환하여 임베딩 벡터를 생성합니다.

모델

```
facebook/dinov3-vitl16-pretrain-lvd1689m
```

동작 과정

```text
Image

↓

AutoImageProcessor

↓

DINOv3

↓

CLS Token

↓

L2 Normalize

↓

Embedding Vector
```

생성된 벡터는 Search Service에서 사용됩니다.

---

### Search Service

Embedding Vector를 이용하여 ChromaDB에서
가장 유사한 관광지를 검색합니다.

검색 결과에는

- content_id
- title
- address
- distance

정보가 포함됩니다.

검색 개수는

```python
TOP_K
```

설정을 사용합니다.

---

### Place Service

한국관광공사 TourAPI를 호출하여
관광지 상세 정보를 조회합니다.

현재 사용하는 API

```
detailCommon2
```

예외 상황

- TourAPI 연결 실패
- 응답 오류
- 관광지 없음

등을 처리합니다.

---

# Database Layer

**위치**

```text
app/db
```

ChromaDB 연결을 담당합니다.

Backend에서는

```
PersistentClient
```

를 사용하여 Vector Database를 관리합니다.

검색 과정

```text
Embedding

↓

Collection Query

↓

Top-K 검색

↓

SearchResult 반환
```

---

# Model Layer

**위치**

```text
app/models
```

REST API에서 사용하는 Request / Response 모델을 관리합니다.

대표 모델

- SearchResult
- PlaceResponse
- PlaceDetail

Pydantic을 사용하여

- 타입 검증
- Response 직렬화
- Swagger 문서 생성

을 지원합니다.

---

# Core Layer

**위치**

```text
app/core
```

프로젝트 전역 설정을 담당합니다.

현재 포함된 기능

- 환경 변수 관리
- 서버 시작 시 초기화
- AI 모델 로딩
- ChromaDB 초기화

Startup 과정

```text
Server Start

↓

initialize_chroma()

↓

initialize_embedding_model()

↓

API Ready
```

---

# 요청 처리 흐름

## 이미지 검색

```text
Android

↓

POST /search

↓

search.py

↓

recommendation_service

↓

embedding_service

↓

DINOv3

↓

search_service

↓

ChromaDB

↓

SearchResult

↓

Android
```

---

## 관광지 상세 조회

```text
Android

↓

GET /places/{content_id}

↓

place.py

↓

place_service

↓

TourAPI

↓

PlaceResponse

↓

Android
```

---

# 설계 원칙

## 1. 계층 분리

API는 HTTP 요청만 처리합니다.

비즈니스 로직은 Service Layer에서 수행합니다.

---

## 2. AI 독립성

AI 모델은 Backend 내부에서만 실행됩니다.

Android는 AI 모델을 직접 호출하지 않습니다.

---

## 3. 데이터 독립성

Vector Database는 Backend에서만 접근합니다.

Frontend는 ChromaDB를 직접 사용할 수 없습니다.

---

## 4. 외부 API 추상화

TourAPI 호출은 Place Service에서만 수행합니다.

외부 API가 변경되더라도 다른 계층은 영향을 받지 않습니다.

---

## 5. 확장성

새로운 AI 모델이나 검색 알고리즘을 추가하더라도
API Layer의 수정 없이 Service Layer만 변경하도록 설계했습니다.