from typing import Annotated

from fastapi import APIRouter, Header, HTTPException, status as http_status

from central_api import get_central_user
from database import get_connection
from schemas import LoginRequest, RegisterRequest
from security import create_token, decode_authorization_header, hash_password, verify_password

router = APIRouter(prefix="/users")


def normalize_email(email: str):
    return email.strip().lower()


def public_user(row):
    return {"id": row[0], "name": row[1], "email": row[2]}


def token_response(user):
    return {
        "token": create_token(user["id"], user["email"]),
        "user": user,
    }


def discount_from_security_score(score: int):
    if score >= 80:
        return 20
    if score >= 60:
        return 15
    if score >= 40:
        return 10
    if score >= 20:
        return 5
    return 0


@router.post("/register", status_code=http_status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    email = normalize_email(payload.email)

    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = %s", (email,)).fetchone()
        if existing:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )

        row = conn.execute(
            """
            INSERT INTO users (name, email, password_hash)
            VALUES (%s, %s, %s)
            RETURNING id, name, email
            """,
            (payload.name.strip(), email, hash_password(payload.password)),
        ).fetchone()

    return token_response(public_user(row))


@router.post("/login")
def login(payload: LoginRequest):
    email = normalize_email(payload.email)

    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = %s",
            (email,),
        ).fetchone()

    if not row or not verify_password(payload.password, row[3]):
        raise HTTPException(
            status_code=http_status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    return token_response(public_user(row))


@router.get("/me")
def me(authorization: Annotated[str | None, Header()] = None):
    payload = decode_authorization_header(authorization)
    user_id = payload.get("sub")

    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, name, email FROM users WHERE id = %s",
            (user_id,),
        ).fetchone()

    if not row:
        raise HTTPException(
            status_code=http_status.HTTP_401_UNAUTHORIZED,
            detail="Token user no longer exists",
        )

    return public_user(row)


@router.get("/{user_id}/discount")
async def discount(user_id: int):
    central_user = await get_central_user(user_id)
    security_score = central_user.get("securityScore")

    if security_score is None:
        raise HTTPException(
            status_code=http_status.HTTP_502_BAD_GATEWAY,
            detail="Central API user response is missing securityScore",
        )

    return {
        "userId": user_id,
        "securityScore": security_score,
        "discountPercent": discount_from_security_score(security_score),
    }
