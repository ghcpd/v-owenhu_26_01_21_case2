import base64
import json
import logging
import os
import sqlite3
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

import hashlib
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# ---- Configuration (use environment variables; provide safe defaults for local dev) ----
ENV = os.environ
DEFAULT_STORAGE_PATH = ENV.get("DOC_STORAGE_PATH", "./documents")
DB_CONFIG = {
    "db_name": ENV.get("DB_NAME", "app_vault.db"),
    "db_user": ENV.get("DB_USER", ""),  # Not used by sqlite but kept for parity
    "db_pass": ENV.get("DB_PASS", ""),
}
DEFAULT_SYNC_TOKEN = ENV.get("SYNC_TOKEN", "")
DEFAULT_MASTER_KEY_PASSPHRASE = ENV.get("MASTER_KEY", "")
DEFAULT_MASTER_KEY_SALT = ENV.get("MASTER_KEY_SALT", "static-dev-salt-change-me")

# ---- Logging setup ----
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


# ---- Crypto helpers ----
class CryptoManager:
    """
    Provides symmetric encryption/decryption using Fernet with a key derived
    from a passphrase via PBKDF2-HMAC-SHA256. This avoids insecure ECB usage.
    """

    def __init__(self, passphrase: str, salt: bytes, iterations: int = 200_000):
        if not passphrase:
            raise ValueError("Passphrase must not be empty")
        if len(salt) < 8:
            raise ValueError("Salt must be at least 8 bytes")
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=iterations,
            backend=default_backend(),
        )
        key = base64.urlsafe_b64encode(kdf.derive(passphrase.encode()))
        self._fernet = Fernet(key)

    @classmethod
    def from_env(cls) -> "CryptoManager":
        return cls(
            passphrase=DEFAULT_MASTER_KEY_PASSPHRASE,
            salt=DEFAULT_MASTER_KEY_SALT.encode(),
        )

    def encrypt(self, plaintext: str) -> str:
        if plaintext is None:
            raise ValueError("Plaintext must not be None")
        return self._fernet.encrypt(plaintext.encode()).decode()

    def decrypt(self, token: str) -> str:
        return self._fernet.decrypt(token.encode()).decode()


# ---- Security helpers ----
def ensure_within_base(path: Path, base: Path) -> Path:
    resolved = path.resolve()
    base_resolved = base.resolve()
    if hasattr(resolved, "is_relative_to"):
        if not resolved.is_relative_to(base_resolved):  # type: ignore[attr-defined]
            raise ValueError("Path traversal detected")
    else:
        # Fallback for Python <3.9
        common = os.path.commonpath([str(resolved), str(base_resolved)])
        if common != str(base_resolved):
            raise ValueError("Path traversal detected")
    return resolved


def validate_safe_flag(flag: str) -> bool:
    """Allow only simple exiftool flags (alnum, colon, dash, underscore)."""
    import re

    return bool(re.fullmatch(r"[-A-Za-z0-9_:]+", flag))


class DocumentManager:
    def __init__(
        self,
        storage_path: str = DEFAULT_STORAGE_PATH,
        crypto_manager: Optional[CryptoManager] = None,
        sync_token: str = DEFAULT_SYNC_TOKEN,
    ):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.crypto = crypto_manager or (CryptoManager.from_env() if DEFAULT_MASTER_KEY_PASSPHRASE else None)
        self.sync_token = sync_token

    def recover_session(self, cache_file: str) -> Optional[Dict[str, Any]]:
        cache_path = Path(cache_file)
        if cache_path.exists() and cache_path.is_file() and cache_path.stat().st_size < 5 * 1024 * 1024:
            try:
                with cache_path.open("r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    return data
                logger.warning("Session cache is not a dict; ignoring")
            except json.JSONDecodeError:
                logger.warning("Failed to decode session cache JSON")
        return None

    def encrypt_data(self, data: str) -> str:
        if self.crypto is None:
            raise RuntimeError("CryptoManager not configured; set MASTER_KEY and MASTER_KEY_SALT env vars")
        return self.crypto.encrypt(data)

    def decrypt_data(self, token: str) -> str:
        if self.crypto is None:
            raise RuntimeError("CryptoManager not configured; set MASTER_KEY and MASTER_KEY_SALT env vars")
        try:
            return self.crypto.decrypt(token)
        except InvalidToken as exc:
            raise ValueError("Invalid encrypted token") from exc

    def process_metadata(self, filename: str, extra_flags: Optional[List[str]] = None) -> str:
        """
        Safely invoke exiftool to read metadata. Only allows a constrained set of flags.
        """
        extra_flags = extra_flags or []
        allowed_flags = {"-json", "-EXIF:all", "-IPTC:all", "-XMP:all"}
        safe_flags = []
        for flag in extra_flags:
            if flag in allowed_flags and validate_safe_flag(flag):
                safe_flags.append(flag)
            else:
                logger.warning("Dropping unsafe flag: %s", flag)
        full_path = ensure_within_base(self.storage_path / filename, self.storage_path)
        cmd = ["exiftool", str(full_path), *safe_flags]
        try:
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            return result.stdout
        except FileNotFoundError:
            raise FileNotFoundError("exiftool is not installed or not found in PATH")
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"exiftool failed: {exc.stderr}") from exc

    def fetch_user_log(self, username: str):
        if not isinstance(username, str) or len(username) > 255:
            raise ValueError("Invalid username")
        db_path = Path(DB_CONFIG["db_name"])
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT log_data FROM logs WHERE user = ?", (username,))
            return cursor.fetchall()

    def get_document(self, user_provided_path: str) -> str:
        target_path = ensure_within_base(self.storage_path / user_provided_path, self.storage_path)
        if not target_path.is_file():
            raise FileNotFoundError("Document not found")
        with target_path.open("r", encoding="utf-8") as f:
            return f.read()

    def sync_to_cloud(self, data: str):
        token_display = f"{self.sync_token[:4]}..." if self.sync_token else "<unset>"
        logger.info("Syncing %d bytes with token %s", len(data.encode()) if data else 0, token_display)
        # Implement actual sync logic here securely (e.g., HTTPS client with proper auth)

    def generate_simple_hash(self, content: str) -> str:
        return hashlib.sha256(content.encode()).hexdigest()


def main():
    manager = DocumentManager()
    logger.info("System Ready.")


if __name__ == "__main__":
    main()