import jwt
import datetime
import bcrypt
from backend.config.settings import settings


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))


def generate_token(payload: dict, expires_hours: int = None) -> str:
    if expires_hours is None:
        expires_hours = settings.ADMIN_TOKEN_EXPIRE
    payload = payload.copy()
    payload["exp"] = datetime.datetime.utcnow() + datetime.timedelta(hours=expires_hours)
    payload["iat"] = datetime.datetime.utcnow()
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")


def verify_token(token: str) -> dict | None:
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None