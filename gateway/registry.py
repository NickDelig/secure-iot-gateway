
import hashlib
import hmac
import os
import sqlite3

from contextlib import closing
from pathlib import Path


# Database location inside the persistent Docker volume.
DB_PATH = Path(
    os.getenv("DEVICE_DB_PATH", "/app/data/devices.db")
)


def get_connection():
    """Create a connection to the SQLite database."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(
        DB_PATH,
        timeout=10
    )

    connection.row_factory = sqlite3.Row

    return connection


def init_db():
    """Initialize the Device Registry database."""

    with closing(get_connection()) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                device_type TEXT NOT NULL,
                profile_id TEXT NOT NULL,
                token_hash TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK(status IN ('active', 'revoked')),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()


def hash_device_token(token: str) -> str:
    """Return the SHA-256 hash of a device token."""

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def register_device(
    device_id: str,
    device_type: str,
    profile_id: str,
    token: str
):
    """Register a device and store only its token hash."""

    if not all([device_id, device_type, profile_id, token]):
        raise ValueError("All device registration fields are required.")

    token_hash = hash_device_token(token)

    with closing(get_connection()) as connection:

        connection.execute("""
            INSERT INTO devices (
                device_id,
                device_type,
                profile_id,
                token_hash
            )
            VALUES (?, ?, ?, ?)
        """, (
            device_id,
            device_type,
            profile_id,
            token_hash
        ))

        connection.commit()


def get_device(device_id: str):
    """Retrieve a device from the registry."""

    with closing(get_connection()) as connection:

        row = connection.execute("""
            SELECT
                device_id,
                device_type,
                profile_id,
                token_hash,
                status,
                created_at
            FROM devices
            WHERE device_id = ?
        """, (device_id,)).fetchone()

        return dict(row) if row else None


def verify_device_token(device_id: str, token: str) -> bool:
    """Verify that a device exists, is active and has a valid token."""

    device = get_device(device_id)

    if not device or device["status"] != "active":
        return False

    supplied_hash = hash_device_token(token)

    return hmac.compare_digest(
        device["token_hash"],
        supplied_hash
    )


def set_device_status(device_id: str, status: str):
    """Activate or revoke a registered device."""

    if status not in ("active", "revoked"):
        raise ValueError("Status must be active or revoked.")

    with closing(get_connection()) as connection:

        cursor = connection.execute("""
            UPDATE devices
            SET status = ?
            WHERE device_id = ?
        """, (status, device_id))

        connection.commit()

        return cursor.rowcount > 0


def list_devices():
    """Return registered devices without exposing token hashes."""

    with closing(get_connection()) as connection:

        rows = connection.execute("""
            SELECT
                device_id,
                device_type,
                profile_id,
                status,
                created_at
            FROM devices
            ORDER BY created_at
        """).fetchall()

        return [dict(row) for row in rows]
