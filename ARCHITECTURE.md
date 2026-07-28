# 시스템 아키텍처

## 개요

K-again Backend는 사용자가 업로드한 이미지를 기반으로 관광지를 추천하는 AI 기반 백엔드 서버입니다.

FastAPI를 기반으로 REST API를 제공하며, DINOv3 모델을 이용하여 이미지 임베딩을 생성하고 ChromaDB에서 유사한 관광지 이미지를 검색합니다. 검색된 결과는 한국관광공사 TourAPI와 연동하여 관광지의 상세 정보를 반환합니다.

---

# 시스템 구성도

```text
                 Android Client

                        │
                        ▼

               FastAPI Backend
        ┌──────────────────────────┐
        │        API 계층          │
        │                          │
        │  /search                 │
        │  /places/{contentId}     │
        └─────────────┬────────────┘
                      │
                      ▼

        ┌──────────────────────────┐
        │      서비스 계층         │
        │                          │
        │ SearchService            │
        │ PlaceService             │
        │ ChromaService            │
        └─────────────┬────────────┘
                      │
      ┌───────────────┴───────────────┐
      ▼                               ▼

 DINOv3 이미지 임베딩 생성        ChromaDB 검색

      │                               │
      ▼                               ▼

 이미지 특징 벡터 생성          유사 이미지 검색

      └───────────────┬───────────────┘
                      ▼

            한국관광공사 TourAPI

                      │
                      ▼

              관광지 정보 반환
```

---

# 프로젝트 구조

```text
backend/
│
├── app/
│   ├── api/
│   │   ├── search.py
│   │   ├── place.py
│   │   └── startup.py
│   │
│   ├── services/
│   │   ├── search_service.py
│   │   ├── place_service.py
│   │   ├── chroma_service.py
│   │   └── model_service.py
│   │
│   ├── db/
│   │   └── chroma.py
│   │
│   ├── core/
│   ├── models/
│   └── main.py
│
├── dataset/
├── Tourism_VectorDB/
└── requirements.txt
```

---

# 이미지 검색 처리 과정

사용자가 이미지를 업로드하면 다음 순서로 추천이 진행됩니다.

```text
사용자 이미지

      │

      ▼

POST /search

      │

      ▼

SearchService

      │

      ▼

DINOv3

      │

      ▼

이미지 임베딩 생성

      │

      ▼

ChromaDB 유사도 검색

      │

      ▼

contentId 추출

      │

      ▼

TourAPI 상세 정보 조회

      │

      ▼

추천 결과 반환
```

---

# 관광지 상세 조회 과정

```text
GET /places/{contentId}

        │

        ▼

PlaceService

        │

        ▼

TourAPI

        │

        ▼

관광지 상세 정보 반환
```

---

# 서버 시작 과정

서버가 실행되면 다음 순서로 초기화됩니다.

1. 환경 변수 및 설정을 불러옵니다.
2. ChromaDB를 초기화합니다.
3. DINOv3 모델을 메모리에 로드합니다.
4. API Router를 등록합니다.
5. 클라이언트 요청을 대기합니다.

---

# 주요 구성 요소

| 구성 요소 | 역할 |
|------------|------|
| FastAPI | REST API 서버 |
| DINOv3 | 이미지 특징 벡터 생성 |
| ChromaDB | 이미지 임베딩 저장 및 유사도 검색 |
| TourAPI | 관광지 상세 정보 조회 |
| SearchService | 이미지 검색 서비스 |
| PlaceService | 관광지 상세 정보 서비스 |

---

# 향후 개발 계획

## 사용자 기능

- Google OAuth 로그인
- JWT 기반 사용자 인증
- 사용자 정보 관리

## 검색 기능 개선

- 메타데이터 기반 검색 범위 축소
- 검색 결과 재정렬(Re-ranking)
- 동일 관광지 이미지 결과 통합
- 이미지 + 텍스트 기반 멀티모달 검색

## 성능 개선

- ChromaDB 검색 성능 최적화
- 벡터 검색 속도 개선
- Batch 처리 최적화
- 검색 결과 캐싱