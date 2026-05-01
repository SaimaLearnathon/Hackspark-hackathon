import httpx

from config import GEMINI_API_KEY


async def generate_reply(message: str, context: str, history: list[dict]):
    if not GEMINI_API_KEY:
        return fallback_reply(context)

    prompt = build_prompt(message, context, history)
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
    except Exception:
        return fallback_reply(context)

    try:
        return data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        return fallback_reply(context)


async def generate_title(message: str):
    if not GEMINI_API_KEY:
        return fallback_title(message)

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": (
                            "Reply with only a short 3-5 word title, no punctuation, "
                            f"for this RentPi chat: {message}"
                        )
                    }
                ]
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"].strip()[:80]
    except Exception:
        return fallback_title(message)


def build_prompt(message: str, context: str, history: list[dict]):
    history_text = "\n".join(
        f"{item['role']}: {item['content']}" for item in history[-8:]
    )
    return f"""
You are RentPi's assistant. Answer only using the grounded context below.
If the context does not contain the answer, say what data is available instead.
Keep the answer concise and useful.

Conversation history:
{history_text}

Grounded context:
{context}

User message:
{message}
"""


def fallback_reply(context: str):
    return (
        "I checked the available RentPi data and found this grounded result:\n\n"
        f"{context}"
    )


def fallback_title(message: str):
    words = [word.strip(".,!?").title() for word in message.split() if word.strip(".,!?")]
    title = " ".join(words[:5])
    return title or "RentPi Chat"
