# Database Documentation

## 1. 개요

K-Again Backend는 사용자 정보와 이미지 검색 데이터를 목적에 따라 분리하여 관리합니다.

- **SQLite + SQLAlchemy**: OAuth 사용자 정보
- **ChromaDB**: 관광지 이미지 임베딩 및 검색 metadata
- **TourAPI**: 서버에 저장하지 않고 관광지 상세 정보를 외부 API에서 조회

```text
                    FastAPI
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
 SQLite + SQLAlchemy             ChromaDB
 (User Information)          (Image Embeddings)
```

---

# 2. User Database

현재 사용자 DB는 SQLite를 사용하며 연결 문자열은 `sqlite:///./user.db`입니다.

```text
user.db
```

SQLAlchemy의 `SessionLocal`을 통해 요청 단위 DB Session을 생성합니다.

## User Entity

현재 코드에서 사용자 정보에는 다음 필드가 사용됩니다.

| Column | Type | Description |
|---|---|---|
| id | Integer | Primary Key |
| provider | String | OAuth 제공자 (`GOOGLE`, `NAVER`) |
| social_id | String | OAuth 제공자의 사용자 ID |
| email | String | 이메일 |
| nickname | String | 사용자 이름 |
| profile_image | String | 프로필 이미지 URL |
| created_at | DateTime | 생성 시각 |

Google/Naver 로그인 시 `provider + social_id` 조합으로 사용자를 조회하고, 신규 사용자면 생성합니다.

---

# 3. ChromaDB

ChromaDB는 관광지 이미지의 embedding vector를 저장하고 이미지 유사도 검색에 사용합니다.

## Persistent Client

```python
PersistentClient(
    path="Tourism_VectorDB"
)
```

실제 설정에서는 프로젝트 루트의 `Tourism_VectorDB` 경로를 사용합니다.

## Collection

```text
tourism_images
```

---

# 4. ChromaDB Data Structure

## ID

ChromaDB document의 ID는 검색 결과의 `content_id`로 사용됩니다.

현재 검색 코드는 ChromaDB에서 반환된 `ids`를 `SearchResult.content_id`에 저장합니다.

## Embedding

DINOv3에서 생성한 이미지 embedding vector입니다.

```text
float[]
```

검색 시 업로드 이미지의 embedding을 `query_embeddings`로 전달합니다.

## Metadata

현재 Backend 검색 코드에서 직접 사용하는 metadata는 다음과 같습니다.

| Key | 용도 |
|---|---|
| `title` | 검색 결과의 관광지 이름 |
| `addr1` | 검색 결과의 주소 |

검색 이후 최종적인 상세 정보는 ChromaDB metadata가 아니라 TourAPI `detailCommon2`에서 조회합니다.

따라서 이전 문서의 `imageUrl`, `address`, `mapX`, `mapY`를 필수 ChromaDB metadata로 정의하지 않습니다.

---

# 5. Image Search Flow

```text
Image Upload
      │
      ▼
DINOv3 Embedding
      │
      ▼
ChromaDB query_embeddings
      │
      ▼
Top-K Results
      │
      ├── id
      ├── metadata
      └── distance
      │
      ▼
content_id
      │
      ▼
TourAPI detailCommon2
      │
      ▼
Final SearchResponse
```

현재 `TOP_K`은 5입니다.

검색 서비스는 `metadatas`, `distances`, `ids`를 받아 `SearchResult`로 변환합니다.

---

# 6. Search Result Data

검색 결과 모델은 다음 구조를 사용합니다.

```text
SearchResponse
├── success
├── count
└── results[]
    ├── rank
    ├── content_id
    ├── title
    ├── address
    ├── distance
    ├── overview
    ├── image
    ├── homepage
    ├── latitude
    └── longitude
```

`title`, `address`, `distance`는 검색 단계에서 설정되고, `overview`, `image`, `homepage`, 좌표 등은 TourAPI 조회 후 채워집니다.

---

# 7. Place Data Flow

```text
ChromaDB
   │
   ▼
content_id
   │
   ▼
TourAPI detailCommon2
   │
   ▼
PlaceDetail
   ├── contentId
   ├── contentTypeId
   ├── title
   ├── addr1
   ├── addr2
   ├── firstImage
   ├── firstImage2
   ├── mapX
   ├── mapY
   ├── overview
   ├── tel
   └── homepage
```

TourAPI 데이터는 현재 Backend DB에 저장하지 않고 요청 시 조회합니다.

---

# 8. Authentication Data Flow

```text
Google / Naver OAuth
        │
        ▼
Provider User Information
        │
        ▼
UserRepository
        │
        ├── Existing User → Update / Login
        │
        └── New User → Create
        │
        ▼
JWT Access Token
```

로그인 과정에서 사용자 정보는 SQLite에 저장됩니다.

---

# 9. Database Access Structure

```text
API
 │
 ▼
Service
 │
 ├───────────────┐
 ▼               ▼
UserRepository   ChromaDB
 │               │
 ▼               ▼
SQLite         tourism_images
```

사용자 DB는 Repository를 통해 접근하고, 이미지 검색은 ChromaDB collection을 직접 사용합니다.

---

# 10. Storage Structure

```text
Project
├── app/
├── Tourism_VectorDB/
│   ├── chroma.sqlite3
│   └── ...
└── user.db
```

`uploads/` 디렉터리는 현재 확인된 Backend 코드에서 이미지 영구 저장 용도로 사용되지 않습니다. 업로드된 이미지는 요청 처리 중 메모리에서 PIL Image로 변환되어 embedding 생성에 사용됩니다.

---

# 11. Database Summary

| Storage | Purpose | Access |
|---|---|---|
| SQLite (`user.db`) | OAuth 사용자 정보 | SQLAlchemy |
| ChromaDB (`Tourism_VectorDB`) | 이미지 embedding / 검색 metadata | ChromaDB PersistentClient |
| TourAPI | 관광지 상세 정보 | HTTP API |

---

# 12. Future Improvements

- Refresh Token 저장
- 사용자 검색 기록 저장
- 즐겨찾기 기능
- 추천 결과 캐싱
- 검색 로그 분석
- 검색 metadata 구조 표준화