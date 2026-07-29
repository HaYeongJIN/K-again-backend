# Database Documentation

## 개요

K-Again Backend는 두 종류의 데이터 저장소를 사용합니다.

- SQL Database : 사용자 정보 관리
- ChromaDB : 관광지 이미지 벡터 검색

각 데이터베이스는 목적에 따라 분리하여 사용합니다.

---

# Database Architecture

```text
                FastAPI
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
 SQL Database            ChromaDB
(User Information)   (Image Embedding)
```

---

# SQL Database

Google OAuth 로그인 사용자의 정보를 저장합니다.

## User Table

| Column | Type | Description |
|---------|------|-------------|
| id | Integer | Primary Key |
| provider | String | 로그인 제공자 (google) |
| social_id | String | Google User ID |
| email | String | 이메일 |
| nickname | String | 사용자 이름 |
| profile_image | String | 프로필 이미지 |
| created_at | DateTime | 가입일 |

---

## Entity Relationship

```text
User
──────────────────────────────
id (PK)
provider
social_id
email
nickname
profile_image
created_at
```

---

# ChromaDB

ChromaDB는 관광지 이미지의 임베딩 벡터를 저장하는 벡터 데이터베이스입니다.

이미지 검색 시 DINOv3에서 생성한 임베딩과 가장 유사한 벡터를 검색합니다.

---

## Persistent Client

```python
PersistentClient(
    path="Tourism_VectorDB"
)
```

---

## Collection

```
tourism_images
```

---

## Collection Schema

### IDs

관광지 이미지 ID

예시

```
126508_001
```

---

### Embedding

DINOv3 모델에서 생성한 이미지 임베딩

```
float[]
```

---

### Metadata

| Key | Description |
|-----|-------------|
| contentId | 관광지 ID |
| title | 관광지 이름 |
| imageUrl | 이미지 URL |
| address | 주소 |
| mapX | 경도 |
| mapY | 위도 |

---

# Image Search Flow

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
Top-K Results
```

---

# User Authentication Flow

```text
Google Login
      │
Google ID Token
      │
FastAPI
      │
Google Verification
      │
User Table
      │
JWT
```

---

# Storage Structure

```text
Project

├── app/
│
├── Tourism_VectorDB/
│   ├── chroma.sqlite3
│   └── ...
│
└── uploads/
```

---

# Database Access Layer

```text
API

↓

Service

↓

Repository / Database

↓

SQLAlchemy
ChromaDB
```

---

# Data Flow

## 사용자 로그인

```text
Google Login

↓

Google ID Token

↓

Google 검증

↓

User 조회

↓

회원가입 또는 로그인

↓

JWT 발급
```

---

## 관광지 검색

```text
Image Upload

↓

DINOv3

↓

Embedding 생성

↓

ChromaDB 검색

↓

유사 관광지 반환

↓

TourAPI 상세 조회

↓

Response
```

---

# Database Summary

| Database | Purpose |
|----------|---------|
| SQL Database | 사용자 정보 저장 |
| ChromaDB | 이미지 임베딩 저장 |
| TourAPI | 관광지 상세 정보 조회 |

---

# Future Improvements

- Refresh Token 저장
- 사용자 검색 기록 저장
- 즐겨찾기 기능
- 추천 결과 캐싱
- 검색 로그 분석