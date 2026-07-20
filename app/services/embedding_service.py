import os
import torch
import torch.nn.functional as F
from PIL import Image
from transformers import AutoImageProcessor, AutoModel

MODEL_NAME = "facebook/dinov3-vitl16-pretrain-lvd1689m"

_processor = None
_model = None


def create_embedding(image: Image.Image) -> list[float]:
    """
    PIL 이미지를 DINOv3 임베딩 벡터로 변환한다.
    """

    processor = get_processor()
    model = get_model()

    # 전처리
    inputs = processor(
        images=image,
        return_tensors="pt"
    )

    # 추론
    with torch.no_grad():
        outputs = model(**inputs)

    # CLS Token based embedding
    embedding = outputs.last_hidden_state[:, 0]

    # L2 Normalize
    embedding = F.normalize(embedding, p=2, dim=1)

    # list 변환
    return embedding.squeeze(0).cpu().tolist()


def initialize_embedding_model():
    global _processor, _model

    hf_token = os.getenv("HF_TOKEN")

    if _processor is None:
        print("Loading DINOv3 Large Processor...")
        _processor = AutoImageProcessor.from_pretrained(
            MODEL_NAME,
            token=hf_token
        )

    if _model is None:
        print("Loading DINOv3 Large Model...")
        _model = AutoModel.from_pretrained(
            MODEL_NAME,
            token=hf_token
        )
        _model.eval()

    print("DINOv3 Large Ready")


def get_processor():
    return _processor


def get_model():
    return _model