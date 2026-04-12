import re
from collections.abc import Iterable
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from pwdlib.hashers.bcrypt import BcryptHasher

from app.core.config import settings

password_hash = PasswordHash(
    (
        Argon2Hasher(),
        BcryptHasher(),
    )
)


ALGORITHM = "HS256"
PASSWORD_MIN_LENGTH = 12
PASSWORD_MAX_LENGTH = 128
_COMMON_PASSWORD_BLOCKLIST = {
    "123456",
    "12345678",
    "123456789",
    "admin123",
    "changeme",
    "changethis",
    "iloveyou",
    "letmein",
    "password",
    "password1",
    "password123",
    "qwerty",
    "qwerty123",
    "welcome",
}


def _extract_personal_tokens(values: Iterable[str] | None) -> set[str]:
    if not values:
        return set()

    tokens: set[str] = set()
    for value in values:
        normalized = value.strip().casefold()
        if not normalized:
            continue

        parts = re.split(r"[^a-z0-9]+", normalized)
        tokens.update(part for part in parts if len(part) >= 3)

    return tokens


def validate_password_strength(
    password: str, *, user_inputs: Iterable[str] | None = None
) -> str:
    if len(password) < PASSWORD_MIN_LENGTH:
        raise ValueError(
            f"Password must be at least {PASSWORD_MIN_LENGTH} characters long."
        )
    if len(password) > PASSWORD_MAX_LENGTH:
        raise ValueError(
            f"Password must be at most {PASSWORD_MAX_LENGTH} characters long."
        )
    if any(char.isspace() for char in password):
        raise ValueError("Password cannot contain whitespace characters.")
    if not any(char.islower() for char in password):
        raise ValueError("Password must include at least one lowercase letter.")
    if not any(char.isupper() for char in password):
        raise ValueError("Password must include at least one uppercase letter.")
    if not any(char.isdigit() for char in password):
        raise ValueError("Password must include at least one number.")
    if not any(not char.isalnum() for char in password):
        raise ValueError("Password must include at least one special character.")

    normalized_password = password.casefold()
    if normalized_password in _COMMON_PASSWORD_BLOCKLIST:
        raise ValueError(
            "Password is too common. Please choose a more unique password."
        )
    if re.search(r"(.)\1{3,}", password):
        raise ValueError(
            "Password cannot contain a character repeated four or more times in a row."
        )

    personal_tokens = _extract_personal_tokens(user_inputs)
    for token in personal_tokens:
        if token in normalized_password:
            raise ValueError(
                "Password cannot include parts of your personal information."
            )

    return password


def create_access_token(subject: str | Any, expires_delta: timedelta) -> str:
    expire = datetime.now(timezone.utc) + expires_delta
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_password(
    plain_password: str, hashed_password: str
) -> tuple[bool, str | None]:
    return password_hash.verify_and_update(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    return password_hash.hash(password)
