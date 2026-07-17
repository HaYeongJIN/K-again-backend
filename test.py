from PIL import Image

from app.services.embedding_service import (
    initialize_embedding_model,
    create_embedding,
)

from app.db.chroma import (
    initialize_chroma,
    get_collection,
)

# 모델 로드
initialize_embedding_model()

# ChromaDB 연결
initialize_chroma()

# 테스트 이미지
image = Image.open("test.jpg").convert("RGB")

# 임베딩 생성
embedding = create_embedding(image)

print(f"Vector Length : {len(embedding)}")
print(embedding[:10])

# DB 확인 
collection = get_collection()

result = collection.peek(limit=1)

print(f"DB Vector Length : {len(result['embeddings'][0])}")

from app.services.search_service import search_similar

results = search_similar(embedding)

print(results)

from app.db.chroma import get_collection

collection = get_collection()

print(collection.metadata)