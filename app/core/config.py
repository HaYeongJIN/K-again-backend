import os
from dotenv import load_dotenv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

VECTOR_DB_PATH = BASE_DIR / "Tourism_VectorDB"

COLLECTION_NAME = "tourism_images"

TOP_K = 5

load_dotenv()

TOUR_API_KEY = os.getenv("TOUR_API_KEY")
TOUR_API_BASE_URL = os.getenv("TOUR_API_BASE_URL")