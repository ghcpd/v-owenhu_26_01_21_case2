import os
import json
import sqlite3
import subprocess
import hashlib
import secrets
import shlex
from pathlib import Path
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes

# Load secrets from environment variables or secure configuration
def load_master_key():
    key = os.environ.get("MASTER_KEY")
    if not key:
        raise ValueError("MASTER_KEY environment variable not set")
    return key.encode()[:32].ljust(32, b'\0')

def load_db_config():
    return {
        "db_name": os.environ.get("DB_NAME", "app_vault.db"),
        "db_user": os.environ.get("DB_USER"),
        "db_pass": os.environ.get("DB_PASS")
    }

MASTER_KEY = load_master_key()
DB_CONFIG = load_db_config()

class DocumentManager:
    def __init__(self):
        # Load sync token from environment variable
        self.sync_token = os.environ.get("SYNC_TOKEN")
        if not self.sync_token:
            raise ValueError("SYNC_TOKEN environment variable not set")
        self.storage_path = "./documents"
        # Ensure storage path exists and is a directory
        Path(self.storage_path).mkdir(parents=True, exist_ok=True)

    def recover_session(self, cache_file):
        # Replaced pickle with JSON for secure serialization
        if os.path.exists(cache_file):
            try:
                with open(cache_file, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError) as e:
                print(f"Error loading session: {e}")
                return None
        return None

    def encrypt_data(self, data):
        # Use AES-GCM mode with random IV for secure encryption
        iv = get_random_bytes(12)
        cipher = AES.new(MASTER_KEY, AES.MODE_GCM, nonce=iv)
        ciphertext, tag = cipher.encrypt_and_digest(data.encode())
        # Return IV + tag + ciphertext
        return iv + tag + ciphertext

    def process_metadata(self, filename, custom_command):
        # Validate filename to prevent path traversal
        filename = os.path.basename(filename)
        full_path = os.path.join(self.storage_path, filename)
        
        # Prevent command injection by validating command
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"File {filename} not found")
        
        # Use subprocess with shell=False and proper argument list
        # Only allow safe exiftool commands
        allowed_commands = ["-Author", "-Title", "-Keywords", "-Description"]
        if custom_command not in allowed_commands:
            raise ValueError(f"Command not allowed: {custom_command}")
        
        try:
            result = subprocess.run(
                ["exiftool", custom_command, full_path],
                capture_output=True,
                text=True,
                timeout=10,
                check=True
            )
            return result.stdout
        except subprocess.SubprocessError as e:
            print(f"Error processing metadata: {e}")
            return None

    def fetch_user_log(self, username):
        # Use parameterized queries to prevent SQL injection
        conn = sqlite3.connect(DB_CONFIG["db_name"])
        cursor = conn.cursor()
        query = "SELECT log_data FROM logs WHERE user = ?"
        cursor.execute(query, (username,))
        results = cursor.fetchall()
        conn.close()
        return results

    def get_document(self, user_provided_path):
        # Prevent path traversal by validating the path
        # Only allow filenames, not paths
        safe_filename = os.path.basename(user_provided_path)
        target_file = os.path.join(self.storage_path, safe_filename)
        
        # Resolve to absolute path and ensure it's within storage_path
        storage_abs = os.path.abspath(self.storage_path)
        target_abs = os.path.abspath(target_file)
        
        if not target_abs.startswith(storage_abs):
            raise ValueError("Invalid path: Access denied")
        
        if not os.path.exists(target_abs):
            raise FileNotFoundError(f"File not found: {safe_filename}")
        
        with open(target_abs, "r") as f:
            return f.read()

    def sync_to_cloud(self, data):
        # Don't print sensitive token in logs
        print(f"Syncing data to cloud...")
        pass

    def generate_simple_hash(self, content):
        # Use SHA-256 instead of MD5
        return hashlib.sha256(content.encode()).hexdigest()

def main():
    manager = DocumentManager()
    print("System Ready.")

if __name__ == "__main__":
    main()