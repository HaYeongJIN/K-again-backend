import logging

import chromadb

from app.core.config import VECTOR_DB_PATH
from app.core.config import IMAGE_COLLECTION_NAME, TEXT_COLLECTION_NAME

client = None
image_collection = None
text_collection = None
logger = logging.getLogger(__name__)


def initialize_chroma():
    global client
    global image_collection
    global text_collection

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_PATH)
    )

    image_collection = client.get_collection(IMAGE_COLLECTION_NAME)
    text_collection = client.get_collection(TEXT_COLLECTION_NAME)

    logger.info("ChromaDB collections connected: image=%s text=%s", IMAGE_COLLECTION_NAME, TEXT_COLLECTION_NAME)

def get_client():
    return client


def get_image_collection():
    if image_collection is None:
        raise RuntimeError("Image collection is not initialized.")
    return image_collection


def get_text_collection():
    if text_collection is None:
        raise RuntimeError("Text collection is not initialized.")
    return text_collection
