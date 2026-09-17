import logging

from app.db.chroma import initialize_chroma
from app.services.embedding_service import initialize_embedding_model
from app.auth.core.init_db import init_db

logger = logging.getLogger(__name__)


def startup():
    logger.info("Server startup initiated")

    # Fail before loading large embedding models when a deploy has not yet
    # applied its SQL migration.
    init_db()

    initialize_chroma()

    initialize_embedding_model()
    
    logger.info("Server startup completed")
