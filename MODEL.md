# AI Model Documentation

## 1. Overview

K-Again Backend는 **DINOv3 기반 이미지 임베딩 + ChromaDB 벡터 검색**을 이용해 이미지와 유사한 국내 관광지를 검색합니다.

현재 추천은 이미지 유사도 기반이며, 검색 결과의 `content_id`를 이용해 한국관광공사 TourAPI에서 상세 정보를 조회합니다.

---

# 2. Recommendation Pipeline

```text
Image Upload
      │
      ▼
PIL Image → RGB
      │
      ▼
AutoImageProcessor
      │
      ▼
DINOv3 Large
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
Recommendation Response
```

---

# 3. DINOv3

## Model

현재 Backend는 다음 Hugging Face 모델을 사용합니다.

```text
facebook/dinov3-vitl16-pretrain-lvd1689m
```

DINOv3는 Self-Supervised Vision Transformer 기반 이미지 표현 학습 모델입니다.

---

## Input

`/search` API로 업로드된 이미지 파일을 PIL Image로 읽은 뒤 RGB로 변환합니다.

```python
image = Image.open(
    BytesIO(image_bytes)
).convert("RGB")
```

---

## Preprocessing

`AutoImageProcessor`가 모델 입력에 필요한 이미지 전처리와 Tensor 변환을 수행합니다.

```text
PIL RGB Image
      ↓
AutoImageProcessor
      ↓
PyTorch Tensor
```

현재 코드에서 Resize/Normalize의 세부 파라미터를 직접 지정하지 않고 Hugging Face processor에 위임합니다.

---

# 4. Embedding Generation

DINOv3 출력의 CLS token을 이미지 embedding으로 사용합니다.

```python
embedding = outputs.last_hidden_state[:, 0]
```

그 후 L2 normalization을 적용합니다.

```python
embedding = F.normalize(
    embedding,
    p=2,
    dim=1
)
```

최종적으로 Python `list[float]` 형태로 변환하여 검색 서비스에 전달합니다.

---

# 5. Model Initialization

서버 시작 시 embedding model을 한 번 로드합니다.

```text
FastAPI Startup
      ↓
initialize_embedding_model()
      ↓
AutoImageProcessor
      ↓
DINOv3 Model
      ↓
model.eval()
```

모델과 processor는 module-level 변수에 저장하여 요청마다 다시 로드하지 않습니다.

Hugging Face 인증이 필요한 경우 `HF_TOKEN` 환경 변수를 사용합니다.

---

# 6. ChromaDB Search

embedding 생성 후 ChromaDB의 `tourism_images` collection을 검색합니다.

```text
Embedding
    ↓
ChromaDB query_embeddings
    ↓
Top-K Results
    ↓
ids / metadatas / distances
```

현재 설정:

```text
TOP_K = 5
```

검색 결과는 `SearchResult` 모델로 변환됩니다.

---

# 7. Distance and Ranking

ChromaDB에서 반환한 `distances`를 검색 결과의 `distance` 필드에 저장합니다.

```text
rank 1
rank 2
rank 3
...
rank 5
```

현재 Backend에서는 distance 값을 별도의 similarity score로 변환하지 않습니다. 따라서 문서나 API 예시에서 `similarity`라고 표현하지 않고 실제 응답 필드인 `distance`를 사용합니다.

---

# 8. Recommendation Service

추천 서비스 자체는 두 단계를 연결합니다.

```text
recommend(image)
      │
      ├── create_embedding(image)
      │
      └── search_similar(embedding)
```

즉, 모델 추론과 벡터 검색은 각각의 service로 분리되어 있습니다.

---

# 9. TourAPI Integration

ChromaDB 검색 결과는 `content_id`를 기준으로 관광지를 식별합니다.

각 검색 결과에 대해 TourAPI `detailCommon2`를 호출하여 다음 정보를 가져옵니다.

- 관광지 이름
- 주소
- 대표 이미지
- 소개
- 홈페이지
- 좌표
- 전화번호
- 콘텐츠 타입 ID

이를 최종 `SearchResponse`에 포함합니다.

---

# 10. End-to-End Flow

```text
User Image
    ↓
POST /search
    ↓
PIL RGB
    ↓
DINOv3 Large
    ↓
CLS Embedding
    ↓
L2 Normalization
    ↓
ChromaDB
    ↓
Top-5 Results
    ↓
content_id
    ↓
TourAPI detailCommon2
    ↓
SearchResponse
```

---

# 11. Current Limitations

현재 추천 시스템은 이미지 기반 검색만 지원합니다.

현재 구현에서 확인되지 않는 기능:

- 텍스트 기반 검색
- Image + Text Ensemble Search
- 사용자 선호도 기반 추천
- Reranking
- Personalized Recommendation

---

# 12. Future Improvements

향후 확장 가능한 방향:

- Text Embedding 추가
- Multi-modal Retrieval
- Hybrid Search
- Ensemble Ranking
- Recommendation Reranking
- Personalized Recommendation
- Embedding/Search 성능 최적화

---

# 13. Model Summary

| Component | Role |
|---|---|
| DINOv3 Large | 이미지 embedding 생성 |
| AutoImageProcessor | 이미지 전처리 |
| CLS Token | 최종 이미지 representation |
| L2 Normalize | embedding 정규화 |
| ChromaDB | 벡터 검색 |
| Top-K | 유사 이미지 후보 선택 |
| TourAPI | 관광지 상세 정보 제공 |
| FastAPI | 추천 API 제공 |