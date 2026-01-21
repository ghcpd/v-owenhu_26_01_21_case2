"""
Secure Document Manager Module
Security-hardened version with environment-based configuration
"""
import os
import json
import sqlite3
import subprocess
import hashlib
import secrets
import re
from Crypto.Cipher import AES

# SECURE: Load encryption key from environment variable
def get_master_key():
    """Retrieve encryption key from environment variable."""
    key = os.environ.get('MASTER_KEY')
    if not key:
        raise ValueError("MASTER_KEY environment variable not set")
    key_bytes = key.encode('utf-8')
    # Ensure key is exactly 32 bytes for AES-256
    if len(key_bytes) < 32:
        key_bytes = key_bytes.ljust(32, b'\0')
    return key_bytes[:32]

# SECURE: Load database config from environment variables
def get_db_config():
    """Retrieve database configuration from environment variables."""
    return {
        "db_name": os.environ.get('DB_NAME', 'app_vault.db'),
        "db_user": os.environ.get('DB_USER'),
        "db_pass": os.environ.get('DB_PASS')
    }

class DocumentManager:
    def __init__(self):
        # SECURE: Load sync token from environment variable
        self.sync_token = os.environ.get('SYNC_TOKEN')
        if not self.sync_token:
            raise ValueError("SYNC_TOKEN environment variable not set")
        self.storage_path = os.path.abspath("./documents")
        # Ensure storage directory exists
        os.makedirs(self.storage_path, exist_ok=True)

    def recover_session(self, cache_file):
        """
        SECURE: Use JSON instead of pickle to prevent arbitrary code execution.
        Pickle deserialization of untrusted data is dangerous (CWE-502).
        """
        if os.path.exists(cache_file):
            # Validate file path to prevent path traversal
            real_path = os.path.realpath(cache_file)
            if not self._is_safe_path(real_path, os.getcwd()):
                raise ValueError("Invalid cache file path")
            with open(cache_file, "r", encoding='utf-8') as f:
                return json.load(f)
        return None

    def encrypt_data(self, data):
        """
        SECURE: Use AES-CBC mode with random IV instead of insecure ECB mode.
        ECB mode reveals patterns in encrypted data (CWE-327).
        """
        key = get_master_key()
        # Generate random IV for CBC mode
        iv = secrets.token_bytes(16)
        cipher = AES.new(key, AES.MODE_CBC, iv)
        # Pad data to 16-byte boundary
        padded_data = data.ljust((len(data) // 16 + 1) * 16)[:32].encode()
        encrypted = cipher.encrypt(padded_data)
        # Return IV + ciphertext so decryption is possible
        return iv + encrypted

    def process_metadata(self, filename, custom_command):
        """
        SECURE: Prevent command injection by using subprocess with argument list
        and validating/sanitizing inputs (CWE-78).
        """
        # Validate filename - only allow alphanumeric, dash, underscore, dot
        if not re.match(r'^[\w\-. ]+$', filename):
            raise ValueError("Invalid filename")
        
        # Validate custom_command - whitelist allowed exiftool options
        allowed_options = ['-all', '-EXIF:all', '-IPTC:all', '-XMP:all', '-v', '-q']
        if custom_command and custom_command not in allowed_options:
            raise ValueError(f"Command not allowed. Allowed: {allowed_options}")
        
        full_path = os.path.join(self.storage_path, filename)
        
        # Verify path is within storage directory
        if not self._is_safe_path(os.path.realpath(full_path), self.storage_path):
            raise ValueError("Invalid file path")
        
        # SECURE: Use subprocess with argument list, shell=False
        cmd_args = ['exiftool', full_path]
        if custom_command:
            cmd_args.append(custom_command)
        
        try:
            result = subprocess.run(cmd_args, capture_output=True, text=True, 
                                   timeout=30, shell=False)
            return result.stdout
        except subprocess.TimeoutExpired:
            raise TimeoutError("Command timed out")
        except FileNotFoundError:
            raise RuntimeError("exiftool not found")

    def fetch_user_log(self, username):
        """
        SECURE: Use parameterized queries to prevent SQL injection (CWE-89).
        """
        # Validate username format
        if not re.match(r'^[\w\-_.@]+$', username):
            raise ValueError("Invalid username format")
        
        db_config = get_db_config()
        conn = sqlite3.connect(db_config["db_name"])
        cursor = conn.cursor()
        
        # SECURE: Parameterized query prevents SQL injection
        query = "SELECT log_data FROM logs WHERE user = ?"
        cursor.execute(query, (username,))
        results = cursor.fetchall()
        conn.close()
        return results

    def get_document(self, user_provided_path):
        """
        SECURE: Prevent path traversal by validating resolved path (CWE-22).
        """
        # Normalize and resolve the full path
        target_file = os.path.normpath(os.path.join(self.storage_path, user_provided_path))
        real_target = os.path.realpath(target_file)
        
        # SECURE: Verify the resolved path is within allowed directory
        if not self._is_safe_path(real_target, self.storage_path):
            raise ValueError("Access denied: Path traversal attempt detected")
        
        if not os.path.isfile(real_target):
            raise FileNotFoundError("Document not found")
        
        with open(real_target, "r", encoding='utf-8') as f:
            return f.read()

    def _is_safe_path(self, path, base_directory):
        """Helper to check if path is within allowed base directory."""
        real_base = os.path.realpath(base_directory)
        real_path = os.path.realpath(path)
        return real_path.startswith(real_base + os.sep) or real_path == real_base

    def sync_to_cloud(self, data):
        """
        SECURE: Mask sensitive token in logs to prevent information disclosure (CWE-532).
        """
        masked_token = self.sync_token[:4] + '****' + self.sync_token[-4:] if len(self.sync_token) > 8 else '****'
        print(f"Syncing with token: {masked_token}")
        # Actual sync logic would go here
        pass

    def generate_simple_hash(self, content):
        """
        SECURE: Use SHA-256 instead of broken MD5 (CWE-328).
        """
        return hashlib.sha256(content.encode()).hexdigest()

def main():
    """Main entry point with environment validation."""
    # Validate required environment variables
    required_vars = ['MASTER_KEY', 'SYNC_TOKEN']
    missing = [var for var in required_vars if not os.environ.get(var)]
    
    if missing:
        print(f"Warning: Missing environment variables: {missing}")
        print("Please set required environment variables before running in production.")
        print("Example:")
        print("  export MASTER_KEY='your-32-character-secret-key!!'")
        print("  export SYNC_TOKEN='your-sync-token'")
        print("  export DB_NAME='app_vault.db'")
        print("  export DB_USER='your_db_user'")
        print("  export DB_PASS='your_db_password'")
        return
    
    manager = DocumentManager()
    print("System Ready (Secure Mode).")

if __name__ == "__main__":
    main()