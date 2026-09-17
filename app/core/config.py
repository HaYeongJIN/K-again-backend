import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

VECTOR_DB_PATH = BASE_DIR / "Tourism_VectorDB_SIGLIP2_v2_complete"

IMAGE_COLLECTION_NAME = "image"
TEXT_COLLECTION_NAME = "text"
SIGLIP2_MODEL_NAME = os.getenv("SIGLIP2_MODEL_NAME", "google/siglip2-base-patch16-224")

TOP_K = 5
# Retrieve enough individual image vectors before grouping them by tourist spot.
# A single spot can have many detail images, so TOP_K * 3 is not sufficient.
SEARCH_CANDIDATE_K = 100

load_dotenv()

# User/account data is stored separately from the vector database. Keeping the
# URL configurable supports SQLite in development and managed SQL in deploys.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./user.db")

# Tour API
TOUR_API_KEY = os.getenv("TOUR_API_KEY")
TOUR_API_BASE_URL = os.getenv("TOUR_API_BASE_URL")

# JWT
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60)
)

# Naver OAuth
NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET")
NAVER_REDIRECT_URI = os.getenv("NAVER_REDIRECT_URI")
NAVER_OAUTH_STATE_EXPIRE_SECONDS = int(
    os.getenv("NAVER_OAUTH_STATE_EXPIRE_SECONDS", 600)
)
LOGIN_EXCHANGE_EXPIRE_SECONDS = int(
    os.getenv("LOGIN_EXCHANGE_EXPIRE_SECONDS", 60)
)

#Naver Map API
NAVER_MAP_CLIENT_ID = os.getenv("NAVER_MAP_CLIENT_ID")
NAVER_MAP_CLIENT_SECRET = os.getenv("NAVER_MAP_CLIENT_SECRET")

# Google Oauth
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
