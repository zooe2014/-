"""Password and session helpers for the local account login flow."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets


PASSWORD_ITERATIONS = 600_000
USERNAME_PATTERN = re.compile(r"[a-zA-Z0-9_.-]{3,32}\Z")


def normalize_username(value: object) -> str:
    username = str(value or "").strip().lower()
    if not USERNAME_PATTERN.fullmatch(username):
        raise ValueError("帳號需為 3–32 個英文字母、數字或 . _ -")
    return username


def validate_password(value: object) -> str:
    if not isinstance(value, str) or len(value) < 10 or len(value) > 128:
        raise ValueError("密碼長度需為 10–128 個字元")
    if not value.strip():
        raise ValueError("密碼不能只有空白")
    return value


def hash_password(password: str, salt_hex: str | None = None) -> tuple[str, str]:
    salt = bytes.fromhex(salt_hex) if salt_hex else secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PASSWORD_ITERATIONS)
    return salt.hex(), digest.hex()


def verify_password(password: str, salt_hex: str, expected_hash: str) -> bool:
    salt, actual_hash = hash_password(password, salt_hex)
    return hmac.compare_digest(actual_hash, expected_hash)


def new_session_token() -> str:
    return secrets.token_urlsafe(32)


def hash_session_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
