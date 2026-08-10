# 🇰🇷 다시 만난 한국 (K-Again) Backend

> **2026 관광데이터 활용 공모전**
>
> 해외 여행지 이미지 또는 여행 분위기를 기반으로 비슷한 국내 관광지를 추천하는 AI 기반 Backend입니다.

## 1. 역할

Backend는 Android 클라이언트와 AI/외부 데이터 사이의 REST API 계층을 담당합니다.

- 이미지 검색 API
- DINOv3 이미지 임베딩
- ChromaDB 벡터 검색
- 한국관광공사 TourAPI 연동
- 관광지 상세 정보 조회
- Naver Map Directions 연동
- Google / Naver OAuth 로그인
- JWT Access Token 발급 및 사용자 조회

현재 Backend는 **Microsoft Azure Virtual Machine(Ubuntu)** 환경에서 Nginx와 Uvicorn을 통해 운영 테스트 중입니다.

## 2. 현재 구현 상태

### 완료

- FastAPI Backend 구축
- DINOv3 기반 이미지 임베딩
- CLS token 기반 embedding + L2 normalization
- ChromaDB PersistentClient 연결
- `tourism_images` collection 검색
- 이미지 검색 `POST /search`
- 검색 결과별 TourAPI `detailCommon2` 조회
- 관광지 상세 `GET /places/{content_id}`
- Naver Map Directions `GET /map/directions`
- Google OAuth 로그인
- Naver OAuth 로그인 및 callback
- JWT Access Token 발급
- JWT 기반 `/auth/me` 사용자 조회
- Azure VM 배포
- Nginx Reverse Proxy / Uvicorn 운영 구성

### 진행 중 / 예정

- 텍스트 검색
- Image + Text Ensemble Search
- 검색 결과 재정렬(Reranking)
- 주변 관광지/음식점/편의시설 API
- 카카오 로그인
- Docker 배포
- Refresh Token
- 권한(Role) 관리
- 성능 최적화

> 현재 `/places/{content_id}/nearby`, `/restaurants`, `/convenience`는 문서상 목표 기능이 아니라 실제 Router 구현이 완료된 상태인지 별도로 확인해야 합니다. 현재 코드 기준으로 구현된 Place API는 관광지 상세 조회입니다.

## 3. 시스템 구조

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
 ┌──────┼─────────────┬───────────┐
 │      │             │           │
 ▼      ▼             ▼           ▼
Auth  Recommendation  Place      Map
 │      │             │           │
 ▼      ▼             ▼           ▼
OAuth  DINOv3       TourAPI    Naver Maps
JWT    ChromaDB
```

## 4. 추천 검색 흐름

```text
Image Upload
      │
      ▼
PIL RGB Image
      │
      ▼
DINOv3 Image Processor
      │
      ▼
DINOv3
      │
      ▼
CLS Token Embedding
      │
      ▼
L2 Normalize
      │
      ▼
ChromaDB
      │
      ▼
Top-K Similarity Search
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

현재 `TOP_K`은 **5**입니다.

## 5. 프로젝트 구조

```text
app/
├── api/
│   ├── search.py
│   ├── place.py
│   └── map.py
│
├── auth/
│   ├── api/
│   ├── core/
│   ├── entities/
│   ├── models/
│   ├── repositories/
│   └── services/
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

Tourism_VectorDB/
user.db
```

## 6. 기술 스택

### Backend

- Python 3.11
- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy

### AI / Vector Search

- PyTorch
- HuggingFace Transformers
- DINOv3
- ChromaDB

### Authentication

- Google OAuth
- Naver OAuth
- JWT
- `python-jose`

### External API / Infrastructure

- 한국관광공사 TourAPI
- Naver Maps Directions API
- Microsoft Azure VM (Ubuntu)
- Nginx

## 7. 로컬 실행

### Clone

```bash
git clone https://github.com/HaYeongJIN/K-again-backend.git
cd K-again-backend
```

### Virtual Environment

```bash
python -m venv .venv
```

Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Install

```bash
pip install -r requirements.txt
```

### Environment Variables

```env
TOUR_API_KEY=
TOUR_API_BASE_URL=

SECRET_KEY=
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

GOOGLE_CLIENT_ID=

NAVER_CLIENT_ID=
NAVER_CLIENT_SECRET=
NAVER_REDIRECT_URI=

NAVER_MAP_CLIENT_ID=
NAVER_MAP_CLIENT_SECRET=

HF_TOKEN=
```

> 실제 Secret, OAuth credential, API key는 저장소에 커밋하지 않습니다.

### Run

```bash
uvicorn app.main:app --reload
```

Swagger UI:

```text
http://localhost:8000/docs
```

서버 시작 시 ChromaDB, DINOv3, 사용자 DB가 초기화됩니다.

## 8. 운영 환경

```text
Internet
   │
 Nginx
   │
 Uvicorn
   │
 FastAPI
 ├── Authentication
 ├── DINOv3
 ├── ChromaDB
 ├── TourAPI
 └── Naver Map API
```

운영 환경에서는 Azure VM의 Ubuntu에서 FastAPI를 실행하고 Nginx가 Reverse Proxy 역할을 수행합니다.

## 9. 문서

| 문서 | 내용 |
|---|---|
| `README.md` | 프로젝트 개요 및 실행 방법 |
| `ARCHITECTURE.md` | 실제 Backend 구조와 계층 설계 |
| `API.md` | 현재 구현된 REST API |
| `DATABASE.md` | SQL 사용자 DB 및 ChromaDB |
| `MODEL.md` | DINOv3 임베딩 및 검색 구조 |

## 10. 주요 원칙

- Android에는 TourAPI Key를 넣지 않습니다.
- AI/Vector Search/TourAPI 로직은 Backend가 담당합니다.
- 환경 변수로 비밀 값을 관리합니다.
- 검색 결과의 관광지 상세 정보는 `content_id`를 이용해 TourAPI에서 조회합니다.
- 현재 추천은 이미지 기반 검색이며 텍스트/앙상블은 향후 확장 대상입니다.

## License

본 프로젝트는 **2026 관광데이터 활용 공모전** 출품작입니다.
