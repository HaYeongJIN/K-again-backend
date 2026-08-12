import logging
import os

import torch
import torch.nn.functional as F
from PIL import Image
from transformers import AutoModel, AutoProcessor

from app.core.config import SIGLIP2_MODEL_NAME

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
_processor = None
_model = None
logger = logging.getLogger(__name__)


class EmbeddingModelNotInitializedError(RuntimeError):
    pass


def create_image_embedding(image: Image.Image) -> list[float]:
    inputs = get_processor()(images=image, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        embedding = _feature_tensor(get_model().get_image_features(**inputs))
    return _normalized_list(embedding)


def create_text_embedding(text: str) -> list[float]:
    normalized = text.strip()
    if not normalized:
        raise ValueError("Search text must not be blank.")
    inputs = get_processor()(text=[normalized], padding="max_length", truncation=True, return_tensors="pt").to(DEVICE)
    with torch.no_grad():
        embedding = _feature_tensor(get_model().get_text_features(**inputs))
    return _normalized_list(embedding)


def _normalized_list(embedding: torch.Tensor) -> list[float]:
    return F.normalize(embedding, p=2, dim=1).squeeze(0).cpu().tolist()


def _feature_tensor(features) -> torch.Tensor:
    """Accept both tensor and ModelOutput return values across Transformers versions."""
    if isinstance(features, torch.Tensor):
        return features
    pooled = getattr(features, "pooler_output", None)
    if isinstance(pooled, torch.Tensor):
        return pooled
    raise TypeError("SigLIP2 did not return a pooled feature tensor.")


def initialize_embedding_model():
    global _processor, _model
    hf_token = os.getenv("HF_TOKEN")
    try:
        if _processor is None:
            logger.info("Loading SigLIP2 processor: %s", SIGLIP2_MODEL_NAME)
            _processor = AutoProcessor.from_pretrained(SIGLIP2_MODEL_NAME, token=hf_token)
        if _model is None:
            logger.info("Loading SigLIP2 model: %s", SIGLIP2_MODEL_NAME)
            _model = AutoModel.from_pretrained(SIGLIP2_MODEL_NAME, token=hf_token)
        _model.to(DEVICE)
        _model.eval()
    except Exception:
        logger.exception("SigLIP2 model initialization failed")
        raise
    logger.info("SigLIP2 is ready: device=%s", DEVICE)


def get_processor():
    if _processor is None:
        raise EmbeddingModelNotInitializedError("SigLIP2 processor is not initialized.")
    return _processor


def get_model():
    if _model is None:
        raise EmbeddingModelNotInitializedError("SigLIP2 model is not initialized.")
    return _model
