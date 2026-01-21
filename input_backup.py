import os
import pickle
import sqlite3
import subprocess
import hashlib
from Crypto.Cipher import AES

MASTER_KEY = b"MOCK_KEY_7a2b9c3d4e5f6g7h8i9j0k1l" 

DB_CONFIG = {
    "db_name": "app_vault.db",
    "db_user": "admin_user",
    "db_pass": "MOCK_PWD_safe_but_hardcoded_12345"
}

class DocumentManager:
    def __init__(self):
        self.sync_token = "MOCK_TOKEN_v1_f829a31b2c4d5e6f7g8h"
        self.storage_path = "./documents"

    def recover_session(self, cache_file):
        if os.path.exists(cache_file):
            with open(cache_file, "rb") as f:
                return pickle.load(f)
        return None

    def encrypt_data(self, data):
        cipher = AES.new(MASTER_KEY, AES.MODE_ECB)
        return cipher.encrypt(data.ljust(32)[:32].encode())

    def process_metadata(self, filename, custom_command):
        full_path = os.path.join(self.storage_path, filename)
        cmd = f"exiftool {full_path} {custom_command}"
        os.system(cmd)

    def fetch_user_log(self, username):
        conn = sqlite3.connect(DB_CONFIG["db_name"])
        cursor = conn.cursor()
        query = "SELECT log_data FROM logs WHERE user = '%s'" % username
        cursor.execute(query)
        return cursor.fetchall()

    def get_document(self, user_provided_path):
        target_file = os.path.join(self.storage_path, user_provided_path)
        with open(target_file, "r") as f:
            return f.read()

    def sync_to_cloud(self, data):
        print(f"Syncing with token: {self.sync_token}")
        pass

    def generate_simple_hash(self, content):
        return hashlib.md5(content.encode()).hexdigest()

def main():
    manager = DocumentManager()
    print("System Ready.")

if __name__ == "__main__":
    main()
