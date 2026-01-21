import base64
import hashlib
import json
import os
import pathlib
import secrets
import shlex
import shutil
import sqlite3
import subprocess
from typing import Any, Dict, Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DEFAULT_STORAGE_PATH = pathlib.Path(os.environ.get("DOCUMENT_STORAGE_PATH", "./documents")).resolve()
DEFAULT_DB_PATH = pathlib.Path(os.environ.get("APP_DB_PATH", "./app_vault.db")).resolve()
ENV_MASTER_KEY = "APP_MASTER_KEY"
ENV_SYNC_TOKEN = "APP_SYNC_TOKEN"
ALLOWED_EXIF_FLAGS = {
    "-j",
    "-json",
    "-S",
    "-s",
    "-sort",
}


class DocumentManager:
    def __init__(
        self,
        *,
        storage_path: Optional[str] = None,
        master_key: Optional[bytes] = None,
        sync_token: Optional[str] = None,
        db_path: Optional[str] = None,
    ) -> None:
        self.storage_path = pathlib.Path(storage_path or DEFAULT_STORAGE_PATH).resolve()
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.db_path = pathlib.Path(db_path or DEFAULT_DB_PATH).resolve()
        self.master_key = self._load_master_key(master_key)
        self.sync_token = sync_token or os.environ.get(ENV_SYNC_TOKEN)

    def _load_master_key(self, provided: Optional[bytes]) -> bytes:
        key = provided
        if key is None:
            env_key = os.environ.get(ENV_MASTER_KEY)
            if env_key:
                try:
                    key = base64.urlsafe_b64decode(env_key)
                except Exception:
                    key = env_key.encode("utf-8")
            else:
                key = secrets.token_bytes(32)
        if isinstance(key, str):
            key = key.encode("utf-8")
        if len(key) not in (16, 24, 32):
            raise ValueError("Master key must be 16, 24, or 32 bytes for AES-GCM")
        return key

    def recover_session(self, cache_file: str) -> Optional[Dict[str, Any]]:
        cache_path = pathlib.Path(cache_file).resolve()
        if not cache_path.exists():
            return None
        try:
            with cache_path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return None

    def encrypt_data(self, data: Any) -> Dict[str, str]:
        if isinstance(data, bytes):
            plaintext = data
        elif isinstance(data, str):
            plaintext = data.encode("utf-8")
        else:
            raise TypeError("Data must be str or bytes")

        nonce = secrets.token_bytes(12)
        cipher = AESGCM(self.master_key)
        ciphertext = cipher.encrypt(nonce, plaintext, None)
        return {
            "nonce": base64.b64encode(nonce).decode("ascii"),
            "ciphertext": base64.b64encode(ciphertext).decode("ascii"),
        }

    def process_metadata(self, filename: str, custom_command: Optional[str] = None) -> Dict[str, Any]:
        target_path = self._resolve_storage_path(filename)
        args = ["exiftool", str(target_path)]
        if custom_command:
            tokens = shlex.split(custom_command)
            for token in tokens:
                if token not in ALLOWED_EXIF_FLAGS:
                    raise ValueError("Disallowed exiftool flag")
            args.extend(tokens)

        if shutil.which("exiftool") is None:
            return {"status": "skipped", "reason": "exiftool not installed"}

        result = subprocess.run(args, check=True, capture_output=True, text=True)
        return {"status": "ok", "stdout": result.stdout}

    def fetch_user_log(self, username: str):
        if not isinstance(username, str):
            raise TypeError("Username must be a string")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT log_data FROM logs WHERE user = ?", (username,))
            return cursor.fetchall()
        finally:
            conn.close()

    def get_document(self, user_provided_path: str) -> str:
        target_file = self._resolve_storage_path(user_provided_path)
        with target_file.open("r", encoding="utf-8") as f:
            return f.read()

    def sync_to_cloud(self, data: Any) -> None:
        if not self.sync_token:
            raise RuntimeError("Sync token not configured")
        # Placeholder for safe cloud sync implementation.
        return None

    def generate_simple_hash(self, content: str) -> str:
        if not isinstance(content, str):
            raise TypeError("Content must be a string")
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def _resolve_storage_path(self, user_path: str) -> pathlib.Path:
        candidate = (self.storage_path / user_path).resolve()
        try:
            candidate.relative_to(self.storage_path)
        except ValueError:
            raise ValueError("Path traversal attempt blocked")
        if not candidate.exists():
            raise FileNotFoundError(f"File not found: {candidate}")
        return candidate


def main() -> None:
    manager = DocumentManager()
    print("Secure DocumentManager ready.")


if __name__ == "__main__":
    main()