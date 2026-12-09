"""Local application configuration; signing keys are supplied by the environment."""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")
SECRET = os.environ.get("JWT_SECRET", "")
if len(SECRET) < 32:
    raise RuntimeError("Set JWT_SECRET to at least 32 random characters in backend/.env")
ORIGIN = os.getenv("FRONTEND_ORIGIN", "http://localhost:3000")
URI = os.getenv("MONGO_URI", "mongodb://127.0.0.1:27017")
DATABASE = os.getenv("MONGO_DB", "autoval")
