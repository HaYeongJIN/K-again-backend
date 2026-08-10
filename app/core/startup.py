import logging

from app.db.chroma import initialize_chroma
from app.services.embedding_service import initialize_embedding_model
from app.auth.core.init_db import init_db

logger = logging.getLogger(__name__)


def startup():
    logger.info("Server startup initiated")

    initialize_chroma()

    initialize_embedding_model()

    init_db()
    
    logger.info("Server startup completed")
