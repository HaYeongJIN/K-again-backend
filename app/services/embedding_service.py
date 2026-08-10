import logging
import os

import torch
import torch.nn.functional as F
from PIL import Image
from transformers import AutoImageProcessor, AutoModel

MODEL_NAME = "facebook/dinov3-vitl16-pretrain-lvd1689m"
DEVICE = torch.device("cpu")

_processor = None
_model = None
logger = logging.getLogger(__name__)


class EmbeddingModelNotInitializedError(RuntimeError):
    pass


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
    inputs = inputs.to(DEVICE)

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

    try:
        if _processor is None:
            logger.info("Loading DINOv3 Large processor")
            _processor = AutoImageProcessor.from_pretrained(
                MODEL_NAME,
                token=hf_token
            )

        if _model is None:
            logger.info("Loading DINOv3 Large model")
            _model = AutoModel.from_pretrained(
                MODEL_NAME,
                token=hf_token
            )

        _model.to(DEVICE)
        _model.eval()
    except Exception:
        logger.exception("DINOv3 model initialization failed")
        raise

    logger.info("DINOv3 Large model is ready: device=%s", DEVICE)


def get_processor():
    if _processor is None:
        raise EmbeddingModelNotInitializedError(
            "DINOv3 processor is not initialized."
        )
    return _processor


def get_model():
    if _model is None:
        raise EmbeddingModelNotInitializedError(
            "DINOv3 model is not initialized."
        )
    return _model
