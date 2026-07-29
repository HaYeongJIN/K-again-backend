# AI Model Documentation

## Overview

K-Again Backend는 이미지 기반 관광지 추천을 위해 DINOv3 기반 이미지 임베딩 모델과 ChromaDB 벡터 검색을 사용합니다.

사용자가 업로드한 이미지를 임베딩 벡터로 변환한 후, ChromaDB에서 가장 유사한 관광지 이미지를 검색하여 추천 결과를 제공합니다.

---

# Recommendation Pipeline

```text
Image Upload
      │
      ▼
Preprocessing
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
      │
      ▼
TourAPI
      │
Recommendation Response
```

---

# DINOv3

## Overview

DINOv3(Self-Distillation with No Labels v3)는 Meta AI에서 개발한 Self-Supervised Vision Transformer 기반 이미지 표현 학습 모델입니다.

라벨 없이 이미지의 특징을 학습하며, 다양한 이미지 검색 및 분류 작업에서 높은 성능을 제공합니다.

K-Again에서는 관광지 이미지의 특징 벡터를 생성하는 데 사용합니다.

---

## Input

이미지 파일

```
JPG
PNG
JPEG
```

---

## Output

Image Embedding

```
float[]
```

임베딩 벡터는 ChromaDB에 저장되며 이미지 유사도 검색에 사용됩니다.

---

# Image Preprocessing

검색 전 입력 이미지는 다음과 같은 전처리를 수행합니다.

- Resize
- Normalize
- Tensor 변환

전처리 후 DINOv3 모델에 입력됩니다.

---

# Embedding Generation

```text
Image

↓

Resize

↓

Normalize

↓

DINOv3

↓

Embedding Vector
```

---

# Similarity Search

생성된 임베딩 벡터를 ChromaDB에 저장된 관광지 임베딩과 비교하여 가장 유사한 관광지를 검색합니다.

검색 과정

```text
Embedding

↓

ChromaDB

↓

Vector Similarity

↓

Top-K Results
```

---

# Recommendation Flow

```text
User

↓

Image Upload

↓

Embedding Generation

↓

Similarity Search

↓

TourAPI

↓

Recommendation Response
```

---

# TourAPI Integration

ChromaDB 검색 결과는 관광지 ID(contentId)만 포함합니다.

추천 결과를 사용자에게 제공하기 위해 한국관광공사 TourAPI를 호출하여 다음 정보를 조회합니다.

- 관광지 이름
- 주소
- 대표 이미지
- 소개
- 좌표

---

# Model Performance

현재 추천 시스템은 다음 과정을 수행합니다.

- DINOv3 이미지 특징 추출
- ChromaDB 벡터 검색
- Top-K 유사 관광지 검색
- TourAPI 상세 정보 조회

---

# Current Limitations

현재 추천은 이미지 유사도만 사용합니다.

다음 기능은 향후 추가 예정입니다.

- 텍스트 기반 검색
- 이미지 + 텍스트 Ensemble Search
- 사용자 선호도 반영
- 추천 결과 재정렬(Reranking)

---

# Future Improvements

향후 모델 개선 계획

- CLIP 기반 Text Embedding 추가
- Multi-modal Retrieval
- Hybrid Search
- Ensemble Ranking
- Personalized Recommendation

---

# Model Summary

| Component | Description |
|----------|-------------|
| DINOv3 | 이미지 임베딩 생성 |
| ChromaDB | 벡터 데이터베이스 |
| Similarity Search | 유사 관광지 검색 |
| TourAPI | 관광지 상세 정보 조회 |
| FastAPI | 추천 API 제공 |