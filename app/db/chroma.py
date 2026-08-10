import logging

import chromadb

from app.core.config import VECTOR_DB_PATH
from app.core.config import COLLECTION_NAME

client = None
collection = None
logger = logging.getLogger(__name__)


def initialize_chroma():
    global client
    global collection

    client = chromadb.PersistentClient(
        path=str(VECTOR_DB_PATH)
    )

    collection = client.get_collection(
        COLLECTION_NAME
    )

    logger.info("ChromaDB collection connected: %s", COLLECTION_NAME)

def get_client():
    return client


def get_collection():
    return collection
