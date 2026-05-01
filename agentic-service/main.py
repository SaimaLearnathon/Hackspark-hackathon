from fastapi import FastAPI, HTTPException
from pymongo.errors import PyMongoError

from config import SERVICE_NAME
from database import init_db, iso, messages, now_utc, sessions
from grounding import build_context, is_on_topic
from llm import generate_reply, generate_title
from schemas import ChatRequest

app = FastAPI()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/status")
def status():
    return {"service": SERVICE_NAME, "status": "OK"}


@app.post("/chat")
async def chat(payload: ChatRequest):
    session_id = payload.sessionId.strip()
    user_message = payload.message.strip()

    if not is_on_topic(user_message):
        return {
            "sessionId": session_id,
            "reply": "I can only help with RentPi rentals, products, categories, availability, trends, and discounts.",
        }

    try:
        existing_session = sessions.find_one({"sessionId": session_id})
        history = list(
            messages.find({"sessionId": session_id}, {"_id": 0}).sort("timestamp", 1)
        )

        context = await build_context(user_message)
        reply = await generate_reply(user_message, context, history)
        timestamp = now_utc()

        if not existing_session:
            title = await generate_title(user_message)
            sessions.insert_one(
                {
                    "sessionId": session_id,
                    "name": title,
                    "createdAt": timestamp,
                    "lastMessageAt": timestamp,
                }
            )
        else:
            sessions.update_one(
                {"sessionId": session_id},
                {"$set": {"lastMessageAt": timestamp}},
            )

        messages.insert_many(
            [
                {
                    "sessionId": session_id,
                    "role": "user",
                    "content": user_message,
                    "timestamp": timestamp,
                },
                {
                    "sessionId": session_id,
                    "role": "assistant",
                    "content": reply,
                    "timestamp": now_utc(),
                },
            ]
        )

        return {"sessionId": session_id, "reply": reply}
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Chat database is unavailable")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to ground chat response: {type(exc).__name__}")


@app.get("/chat/sessions")
def list_sessions():
    try:
        rows = sessions.find({}, {"_id": 0}).sort("lastMessageAt", -1)
        return {
            "sessions": [
                {
                    "sessionId": row["sessionId"],
                    "name": row.get("name", "RentPi Chat"),
                    "lastMessageAt": iso(row.get("lastMessageAt")),
                }
                for row in rows
            ]
        }
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Chat database is unavailable")


@app.get("/chat/{session_id}/history")
def session_history(session_id: str):
    try:
        session = sessions.find_one({"sessionId": session_id}, {"_id": 0})
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        rows = messages.find({"sessionId": session_id}, {"_id": 0}).sort("timestamp", 1)
        return {
            "sessionId": session_id,
            "name": session.get("name", "RentPi Chat"),
            "messages": [
                {
                    "role": row["role"],
                    "content": row["content"],
                    "timestamp": iso(row.get("timestamp")),
                }
                for row in rows
            ],
        }
    except HTTPException:
        raise
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Chat database is unavailable")


@app.delete("/chat/{session_id}")
def delete_session(session_id: str):
    try:
        sessions.delete_one({"sessionId": session_id})
        messages.delete_many({"sessionId": session_id})
        return {"sessionId": session_id, "deleted": True}
    except PyMongoError:
        raise HTTPException(status_code=503, detail="Chat database is unavailable")
