# API Documentation

K-Again Backend에서 제공하는 REST API 명세입니다.

Base URL

```
http://localhost:8000
```

개발 환경에서는 Swagger UI를 통해 API를 테스트할 수 있습니다.

```
/docs
```

---

# API 목록

| Method | Endpoint | 설명 |
|---------|----------|------|
| POST | `/search` | 이미지 기반 관광지 검색 |
| GET | `/places/{contentId}` | 관광지 상세 정보 조회 |

---

# POST /search

이미지를 업로드하여 유사한 국내 관광지를 검색합니다.

## Request

### Content-Type

```
multipart/form-data
```

### Body

| Name | Type | Required | Description |
|------|------|----------|-------------|
| file | Image | ✅ | 검색할 이미지 |

예시

```http
POST /search
```

---

## Response

```json
{
    "success": true,
    "count": 5,
    "results": [
        {
            "rank": 1,
            "content_id": "126508",
            "title": "경복궁",
            "address": "서울특별시 종로구",
            "distance": 0.142
        },
        {
            "rank": 2,
            "content_id": "127131",
            "title": "창덕궁",
            "address": "서울특별시 종로구",
            "distance": 0.151
        }
    ]
}
```

---

## Response Fields

| Field | Type | Description |
|--------|------|-------------|
| success | bool | 요청 성공 여부 |
| count | int | 검색 결과 개수 |
| results | array | 검색 결과 목록 |

### SearchResult

| Field | Type | Description |
|--------|------|-------------|
| rank | int | 검색 순위 |
| content_id | string | 관광지 ID |
| title | string | 관광지 이름 |
| address | string | 주소 |
| distance | float | 벡터 거리 |

---

# GET /places/{contentId}

TourAPI를 이용하여 관광지 상세 정보를 조회합니다.

## Request

```
GET /places/{contentId}
```

예시

```
GET /places/126508
```

---

## Response

```json
{
    "contentId": "126508",
    "title": "경복궁",
    "overview": "...",
    "addr1": "...",
    "addr2": "...",
    "firstImage": "...",
    "firstImage2": "...",
    "mapX": "126.976",
    "mapY": "37.579",
    "tel": "02-3700-3900"
}
```

---

## Response Fields

| Field | Description |
|---------|------------|
| contentId | 관광지 ID |
| title | 관광지 이름 |
| overview | 관광지 소개 |
| addr1 | 기본 주소 |
| addr2 | 상세 주소 |
| firstImage | 대표 이미지 |
| firstImage2 | 보조 이미지 |
| mapX | 경도 |
| mapY | 위도 |
| tel | 전화번호 |

---

# Error Response

`GET /places/{contentId}` API는 다음 상태 코드를 반환합니다.

| Status | Description |
|---------|-------------|
| 200 OK | 관광지 정보를 정상적으로 조회한 경우 |
| 404 Not Found | 해당 contentId의 관광지를 찾을 수 없는 경우 |
| 502 Bad Gateway | TourAPI 호출에 실패한 경우 |
| 503 Service Unavailable | TourAPI 서비스가 일시적으로 사용 불가능한 경우 |

오류 응답 예시

```json
{
    "detail": "Place not found"
}
```

# API Flow

## 이미지 검색

```text
Client

↓

POST /search

↓

Embedding 생성

↓

Vector Search

↓

Search Result 반환
```

---

## 관광지 조회

```text
Client

↓

GET /places/{contentId}

↓

TourAPI

↓

PlaceResponse 반환
```

---

# 향후 추가 예정 API

현재 개발 예정인 API입니다.

| Method | Endpoint | 설명 |
|---------|----------|------|
| GET | `/places/{contentId}/nearby` | 주변 관광지 조회 |
| GET | `/places/{contentId}/restaurants` | 주변 음식점 조회 |
| GET | `/places/{contentId}/convenience` | 주변 편의시설 조회 |
| POST | `/search/text` | 텍스트 기반 검색 |
| POST | `/search/ensemble` | 이미지 + 텍스트 검색 |