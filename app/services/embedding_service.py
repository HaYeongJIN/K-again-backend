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
    inputs = _move_inputs_to_model(get_processor()(images=image, return_tensors="pt"))
    with torch.no_grad():
        embedding = _feature_tensor(get_model().get_image_features(**inputs))
    return _normalized_list(embedding)


def create_text_embedding(text: str) -> list[float]:
    normalized = text.strip()
    if not normalized:
        raise ValueError("Search text must not be blank.")
    inputs = _move_inputs_to_model(
        get_processor()(
            text=[normalized],
            padding="max_length",
            truncation=True,
            max_length=64,
            return_tensors="pt",
        )
    )
    with torch.no_grad():
        embedding = _feature_tensor(get_model().get_text_features(**inputs))
    return _normalized_list(embedding)


def _normalized_list(embedding: torch.Tensor) -> list[float]:
    return F.normalize(embedding, p=2, dim=1).squeeze(0).cpu().tolist()


def _move_inputs_to_model(inputs):
    model_dtype = next(get_model().parameters()).dtype
    return {
        key: value.to(DEVICE, dtype=model_dtype) if value.is_floating_point() else value.to(DEVICE)
        for key, value in inputs.items()
    }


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
    model_dtype = torch.float16 if DEVICE.type == "cuda" else torch.float32
    try:
        if _processor is None:
            logger.info("Loading SigLIP2 processor: %s", SIGLIP2_MODEL_NAME)
            _processor = AutoProcessor.from_pretrained(SIGLIP2_MODEL_NAME, token=hf_token)
        if _model is None:
            logger.info("Loading SigLIP2 model: %s", SIGLIP2_MODEL_NAME)
            _model = AutoModel.from_pretrained(
                SIGLIP2_MODEL_NAME,
                token=hf_token,
                dtype=model_dtype,
                low_cpu_mem_usage=True,
            )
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
