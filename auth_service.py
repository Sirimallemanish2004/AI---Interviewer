import hashlib
import hmac
import re
import secrets
import sqlite3
import uuid
from typing import Optional

from utils import DATABASE


_EMAIL_PATTERN = re.compile(
    r"^[A-Z0-9.!#$%&'*+/=?^_`{|}~-]+@"
    r"[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?"
    r"(?:\.[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?)+$",
    re.IGNORECASE,
)
_PASSWORD_ITERATIONS = 600_000
_DUMMY_SALT = bytes(16)


def init_auth_database() -> None:
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS accounts (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                hash_iterations INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def _normalise_email(email: str) -> str:
    normalized = email.strip().lower()
    if len(normalized) > 254 or not _EMAIL_PATTERN.fullmatch(normalized):
        raise ValueError("Enter a valid email address.")
    return normalized


def _hash_password(password: str, salt: bytes, iterations: int = _PASSWORD_ITERATIONS) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


def _validate_password(password: str) -> None:
    if len(password) < 8:
        raise ValueError("Use a password with at least 8 characters.")
    if len(password) > 128:
        raise ValueError("Password must be 128 characters or fewer.")


def create_account(email: str, password: str) -> dict[str, str]:
    normalized_email = _normalise_email(email)
    _validate_password(password)
    salt = secrets.token_bytes(16)
    password_hash = _hash_password(password, salt).hex()
    account_id = str(uuid.uuid4())
    init_auth_database()

    try:
        with sqlite3.connect(DATABASE) as db:
            db.execute(
                """
                INSERT INTO accounts (id, email, password_hash, password_salt, hash_iterations)
                VALUES (?, ?, ?, ?, ?)
                """,
                (account_id, normalized_email, password_hash, salt.hex(), _PASSWORD_ITERATIONS),
            )
    except sqlite3.IntegrityError as exc:
        if "UNIQUE constraint failed: accounts.email" in str(exc):
            raise ValueError("An account with this email already exists. Please sign in instead.") from exc
        raise

    return {"id": account_id, "email": normalized_email}


def authenticate_account(email: str, password: str) -> Optional[dict[str, str]]:
    if len(password) > 128:
        _hash_password("", _DUMMY_SALT)
        return None

    try:
        normalized_email = _normalise_email(email)
    except ValueError:
        normalized_email = ""

    init_auth_database()
    with sqlite3.connect(DATABASE) as db:
        db.row_factory = sqlite3.Row
        account = db.execute(
            "SELECT id, email, password_hash, password_salt, hash_iterations "
            "FROM accounts WHERE email = ?",
            (normalized_email,),
        ).fetchone()

    if account is None:
        _hash_password(password, _DUMMY_SALT)
        return None

    candidate_hash = _hash_password(
        password,
        bytes.fromhex(account["password_salt"]),
        account["hash_iterations"],
    )
    stored_hash = bytes.fromhex(account["password_hash"])
    if not hmac.compare_digest(candidate_hash, stored_hash):
        return None

    return {"id": account["id"], "email": account["email"]}
