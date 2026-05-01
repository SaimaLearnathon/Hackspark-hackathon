import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://rentpi:localpassword@localhost:5432/rentpi_local"
)
JWT_SECRET = os.getenv("JWT_SECRET", "change_this_to_something_long_and_random")
JWT_ALGORITHM = "HS256"
TOKEN_EXPIRE_HOURS = 24
SERVICE_NAME = os.getenv("SERVICE_NAME", "user-service")
CENTRAL_API_URL = os.getenv("CENTRAL_API_URL", "https://technocracy.brittoo.xyz")
CENTRAL_API_TOKEN = os.getenv("CENTRAL_API_TOKEN", "")
