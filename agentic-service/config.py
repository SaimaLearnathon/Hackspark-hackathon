import os


SERVICE_NAME = os.getenv("SERVICE_NAME", "agentic-service")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/rentpi_agentic")
CENTRAL_API_URL = os.getenv("CENTRAL_API_URL", "https://technocracy.brittoo.xyz")
CENTRAL_API_TOKEN = os.getenv("CENTRAL_API_TOKEN", "")
ANALYTICS_SERVICE_URL = os.getenv("ANALYTICS_SERVICE_URL", "http://localhost:8003")
ANALYTICS_GRPC_URL = os.getenv("ANALYTICS_GRPC_URL", "localhost:50051")
RENTAL_SERVICE_URL = os.getenv("RENTAL_SERVICE_URL", "http://localhost:8002")
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://localhost:8001")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
