from datetime import datetime, timezone

from pymongo import MongoClient, DESCENDING

from config import MONGO_URI


client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
db = client.get_default_database() if "/" in MONGO_URI.rsplit("/", 1)[-1] else client.rentpi_agentic
sessions = db.sessions
messages = db.messages


def init_db():
    sessions.create_index("sessionId", unique=True)
    sessions.create_index([("lastMessageAt", DESCENDING)])
    messages.create_index([("sessionId", 1), ("timestamp", 1)])


def now_utc():
    return datetime.now(timezone.utc)


def iso(value):
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat().replace("+00:00", "Z")
