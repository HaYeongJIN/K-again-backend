# Database

## 개요

K-Again Backend는 이미지 기반 유사도 검색을 위해 **ChromaDB**를 Vector Database로 사용합니다.

관광지 이미지를 DINOv3 모델을 통해 임베딩한 후 ChromaDB에 저장하며,
사용자가 업로드한 이미지와 가장 유사한 관광지를 빠르게 검색합니다.

---

# Database 구성

현재 프로젝트는 Persistent 방식의 ChromaDB를 사용합니다.

```
Tourism_VectorDB/
```

서버를 재시작하더라도 데이터는 유지됩니다.

---

# Database 구조

```text
Tourism_VectorDB
│
├── chroma.sqlite3
├── ...
└── Collection
     └── tourism_images
```

Backend는 서버 시작 시 ChromaDB에 연결하고,
기존 Collection을 재사용합니다.

---

# Collection

현재 사용 중인 Collection

```
tourism_images
```

Collection에는 관광지별 임베딩 벡터와 메타데이터가 저장됩니다.

---

# 저장 데이터

각 관광지는 다음 정보를 포함합니다.

| 항목 | 설명 |
|------|------|
| ID | 관광지(Content ID) |
| Embedding | DINOv3 임베딩 벡터 |
| Metadata | 관광지 정보 |
| Document | 검색에 필요한 문자열 정보 |

---

# Metadata

현재 메타데이터에는 TourAPI에서 제공하는 주요 정보가 저장됩니다.

예시

```text
contentId
title
addr1
addr2
contentTypeId
firstImage
firstImage2
mapX
mapY
```

필요에 따라 추가 정보를 저장할 수 있도록 설계되어 있습니다.

---

# 데이터 구축 과정

벡터 데이터베이스는 다음 과정을 통해 생성됩니다.

```text
TourAPI(detailCommon2)

↓

관광지 메타데이터 수집

↓

대표 이미지 URL 확보

↓

이미지 다운로드

↓

DINOv3 임베딩 생성

↓

ChromaDB 저장
```

---

# 검색 과정

사용자가 이미지를 업로드하면 동일한 방식으로 임베딩을 생성합니다.

```text
Upload Image

↓

DINOv3

↓

Embedding 생성

↓

ChromaDB Query

↓

Top-K 검색

↓

추천 결과 반환
```

---

# Similarity Search

검색은 벡터 간 유사도를 기반으로 수행됩니다.

```text
Query Embedding

↓

Vector Distance

↓

Top-K Selection

↓

Search Result
```

검색 개수는 Backend 설정(`TOP_K`)에 따라 결정됩니다.

---

# ChromaDB 초기화

서버 시작 시 ChromaDB를 초기화합니다.

```text
Server Start

↓

PersistentClient 생성

↓

Collection 연결

↓

Ready
```

Collection이 존재하지 않는 경우 생성하며,
존재하는 경우 기존 데이터를 그대로 사용합니다.

---

# 데이터 관리

현재 데이터는 Persistent Storage에 저장됩니다.

장점

- 서버 재시작 후에도 유지
- 빠른 검색 속도
- 별도 데이터베이스 서버 불필요

---

# 향후 개선 계획

향후에는 다음 기능을 추가할 예정입니다.

- 텍스트 임베딩 Collection 추가
- Image + Text Ensemble 검색
- 메타데이터 확장
- 데이터 자동 갱신
- 벡터 인덱스 최적화