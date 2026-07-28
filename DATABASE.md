# 데이터베이스 구조

## 개요

K-again Backend는 일반적인 관계형 데이터베이스(RDBMS)를 사용하지 않고, 이미지 임베딩을 저장하기 위한 Vector Database인 ChromaDB를 사용합니다.

관광지 이미지로부터 생성한 DINOv3 임베딩을 저장하며, 사용자가 업로드한 이미지와 가장 유사한 관광지를 검색하는 역할을 수행합니다.

관광지의 상세 정보는 한국관광공사 TourAPI를 통해 조회하므로 별도의 DB에 저장하지 않습니다.

---

# 데이터 저장 구조

```text
사용자 이미지

      │

      ▼

DINOv3

      │

      ▼

1024차원 임베딩 벡터 생성

      │

      ▼

ChromaDB 저장

      │

      ├── embedding
      ├── metadata
      └── image id
```

---

# ChromaDB

프로젝트에서는 PersistentClient를 사용하여 벡터 데이터를 디스크에 저장합니다.

```text
Tourism_VectorDB/
```

서버가 재시작되더라도 벡터 데이터는 유지됩니다.

---

# Collection

현재 하나의 Collection을 사용합니다.

| Collection | 설명 |
|------------|------|
| tourism_images | 관광지 이미지 임베딩 저장 |

---

# 저장 데이터

각 이미지마다 다음 정보를 저장합니다.

| 항목 | 설명 |
|------|------|
| id | 이미지 고유 ID |
| embedding | DINOv3 임베딩 벡터 |
| contentId | 관광지 ID |
| title | 관광지 이름 |
| addr1 | 주소 |
| addr2 | 상세 주소 |
| cat1 | 대분류 |
| cat2 | 중분류 |
| cat3 | 소분류 |
| mapx | 경도 |
| mapy | 위도 |

---

# 데이터 구축 과정

데이터 구축은 별도의 Dataset Builder를 통해 수행됩니다.

```text
TourAPI

      │

      ▼

관광지 목록 조회

      │

      ▼

대표 이미지 및 추가 이미지 수집

      │

      ▼

DINOv3 임베딩 생성

      │

      ▼

ChromaDB 저장
```

현재 관광지별로 여러 장의 이미지를 저장하여 검색 정확도를 높이고 있습니다.

---

# 검색 과정

```text
사용자 이미지

      │

      ▼

DINOv3 임베딩 생성

      │

      ▼

ChromaDB Similarity Search

      │

      ▼

유사 이미지 반환

      │

      ▼

contentId 추출

      │

      ▼

TourAPI 상세 조회

      │

      ▼

추천 결과 반환
```

---

# 메타데이터 활용

벡터 검색 결과와 함께 저장된 메타데이터를 이용하여 관광지 정보를 제공합니다.

활용되는 메타데이터는 다음과 같습니다.

- 관광지 ID(contentId)
- 관광지명
- 주소
- 카테고리
- 위치 정보(위도, 경도)

---

# 향후 개선 사항

## 검색 성능 개선

- 메타데이터 기반 검색 범위 축소
- 동일 관광지 이미지 결과 통합
- 검색 결과 재정렬(Re-ranking)

## 데이터 관리

- 이미지 임베딩과 텍스트 임베딩 분리 저장
- Collection 구조 개선
- Batch Insert를 통한 구축 속도 향상

## 성능 최적화

- ChromaDB 검색 속도 개선
- 캐싱 적용
- 벡터 검색 최적화