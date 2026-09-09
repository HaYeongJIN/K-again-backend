# API Documentation

## 개요

K-Again Backend는 REST API를 통해 Android 애플리케이션과 통신합니다.

Base URL

```
http://<SERVER_IP>:8000
```

Content-Type

```
application/json
```

인증이 필요한 API는 Android의 Authorization Header 또는 웹의 HttpOnly `kagain_session` 쿠키를 사용합니다.

```
Authorization: Bearer <ACCESS_TOKEN>
```

---

# Authentication API

## Google 로그인

Google OAuth 로그인 후 전달받은 ID Token을 검증하고 JWT를 발급합니다.

### Request

```
POST /auth/google/login
```

Request Body

```json
{
  "id_token": "GOOGLE_ID_TOKEN"
}
```

### Response

```json
{
  "access_token": "JWT_TOKEN",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "example@gmail.com",
    "nickname": "홍길동",
    "profile_image": "https://..."
  }
}
```

### Process

1. Google ID Token 검증
2. 사용자 조회
3. 회원이 없으면 자동 가입
4. JWT 발급

---

# Recommendation API

## 이미지 검색

업로드한 이미지와 가장 유사한 국내 관광지를 검색합니다.

### Request

```
POST /search
```

Request

```
multipart/form-data
```

Body

| Field | Type | Description |
|--------|------|-------------|
| image | File | 검색할 이미지 |

### Response

```json
[
  {
    "contentId": "126508",
    "title": "경복궁",
    "similarity": 0.94
  }
]
```

---

# Place API

## 관광지 상세 조회

추천된 관광지의 상세 정보를 조회합니다.

### Request

```

## 관광지 상세 일괄 조회

### Request

```
POST /places/batch
```

```json
{
  "content_ids": ["126508", "2715601"]
}
```

최대 10개의 숫자형 content ID를 입력하며, 일부 조회 실패 시 `failedContentIds`에 실패한 ID가 반환됩니다.

## 관광지 상세 보강 조회

```
GET /places/{content_id}/detail?matched_image_index=0
```

공통 상세와 추가 이미지·이용 정보를 반환합니다. 선택적 보강 조회가 실패해도 `failedEnrichments`와 함께 공통 상세를 반환합니다.
GET /places/{contentId}
```

### Path Parameter

| Name | Description |
|------|-------------|
| contentId | 관광지 ID |

### Response

```json
{
  "contentId": "126508",
  "title": "경복궁",
  "overview": "...",
  "address": "...",
  "image": "...",
  "mapX": 126.977,
  "mapY": 37.579
}
```

---

## 주변 관광지 조회

선택한 관광지 주변 관광지를 조회합니다.

### Request

```
GET /places/{contentId}/nearby
```

### Query

| Name | Type | Description |
|------|------|-------------|
| category | string | `restaurant`, `amenity`, `attraction` |
| longitude | float | 선택 장소의 경도 |
| latitude | float | 선택 장소의 위도 |

---

# Response Code

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Bad Request |
| 401 | Unauthorized |
| 404 | Not Found |
| 500 | Internal Server Error |

---

# Authentication Flow

```
Android

↓

Google Login

↓

Google ID Token

↓

POST /auth/google/login

↓

JWT Access Token

↓

Authorization Header

↓

Protected API
```

---

# API Summary

| Method | Endpoint | Description |
|---------|----------|-------------|
| POST | /auth/google/login | Google 로그인 |
| POST | /auth/web/google/login | 웹 Google 로그인 및 HttpOnly 세션 발급 |
| POST | /auth/logout | 웹 세션 종료 |
| POST | /search | 이미지 기반 관광지 검색 |
| GET | /places/{contentId} | 관광지 상세 조회 |
| POST | /places/batch | 관광지 상세 일괄 조회 |
| GET | /places/{contentId}/detail | 관광지 상세 보강 조회 |
| GET | /places/{contentId}/nearby | 주변 관광지 조회 |