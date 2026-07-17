from app.db.chroma import initialize_chroma
from app.services.embedding_service import initialize_embedding_model

def startup():
    print("========== Server Startup ==========")

    initialize_chroma()

    initialize_embedding_model()
    
    print("========== Startup Complete ==========")