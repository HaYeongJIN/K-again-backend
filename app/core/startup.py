from app.db.chroma import initialize_chroma
from app.services.embedding_service import initialize_embedding_model
from app.auth.core.init_db import init_db

def startup():
    print("========== Server Startup ==========")

    initialize_chroma()

    initialize_embedding_model()

    init_db()
    
    print("========== Startup Complete ==========")