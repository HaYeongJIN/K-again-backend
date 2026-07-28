# API 명세

## 개요

K-again Backend는 FastAPI 기반의 REST API를 제공합니다.

현재 구현된 API는 다음과 같습니다.

- 이미지 기반 관광지 검색
- 관광지 상세 정보 조회

향후 Google 로그인 및 사용자 기능이 추가될 예정입니다.

---

# API 목록

| Method | Endpoint | 설명 |
|---------|----------|------|
| POST | /search | 이미지 기반 관광지 검색 |
| GET | /places/{contentId} | 관광지 상세 정보 조회 |

---

# 1. 이미지 검색

## POST /search

사용자가 업로드한 이미지를 기반으로 가장 유사한 관광지를 검색합니다.

### Request

Content-Type

```
multipart/form-data
```

Parameter

| 이름 | 타입 | 설명 |
|------|------|------|
| file | Image | 검색할 이미지 |

---

### 처리 과정

```text
이미지 업로드

      │

      ▼

DINOv3 임베딩 생성

      │

      ▼

ChromaDB 검색

      │

      ▼

TourAPI 조회

      │

      ▼

검색 결과 반환
```

---

### Response

```json
[
  {
    "contentId": "126508",
    "title": "경복궁",
    "addr1": "서울특별시 종로구 사직로 161",
    "distance": 0.214
  }
]
```

---

### Response Field

| 필드 | 설명 |
|------|------|
| contentId | 관광지 고유 ID |
| title | 관광지 이름 |
| addr1 | 주소 |
| distance | 검색 유사도 |

---

# 2. 관광지 상세 조회

## GET /places/{contentId}

검색된 관광지의 상세 정보를 조회합니다.

### Path Parameter

| 이름 | 설명 |
|------|------|
| contentId | 관광지 ID |

---

### 처리 과정

```text
contentId

      │

      ▼

TourAPI

      │

      ▼

상세 정보 조회

      │

      ▼

결과 반환
```

---

### Response

```json
{
  "contentId": "126508",
  "title": "경복궁",
  "overview": "...",
  "homepage": "...",
  "addr1": "...",
  "mapx": 126.977,
  "mapy": 37.579
}
```

---

# 응답 코드

| 코드 | 설명 |
|------|------|
| 200 | 요청 성공 |
| 400 | 잘못된 요청 |
| 404 | 관광지 정보를 찾을 수 없음 |
| 500 | 서버 내부 오류 |

---

# API 처리 흐름

```text
Client

   │

   ▼

FastAPI

   │

   ├── SearchService

   │         │

   │         ▼

   │      DINOv3

   │         │

   │         ▼

   │      ChromaDB

   │

   └── PlaceService

             │

             ▼

          TourAPI

             │

             ▼

      Response
```

---

# 향후 추가 예정 API

향후 다음 API를 추가할 예정입니다.

| Method | Endpoint | 설명 |
|---------|----------|------|
| POST | /auth/google | Google 로그인 |
| GET | /users/me | 사용자 정보 조회 |
| GET | /favorites | 즐겨찾기 조회 |
| POST | /favorites | 즐겨찾기 등록 |
| DELETE | /favorites/{id} | 즐겨찾기 삭제 |

---

# 향후 개선 사항

- Google OAuth 로그인
- JWT 기반 인증
- 검색 결과 개인화
- 검색 성능 최적화
- 벡터 검색 정확도 향상