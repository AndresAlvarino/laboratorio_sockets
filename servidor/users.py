# users.py - almacenamiento simple con hashing PBKDF2 + salt
import json, os, hashlib, secrets

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

def _hash(password: str, salt: bytes) -> str:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000, dklen=32).hex()

def load_users():
    if not os.path.isfile(USERS_FILE):
        salt = secrets.token_bytes(16)
        demo = {"salt": salt.hex(), "hash": _hash("demo123", salt)}
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump({"karen": demo}, f)
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_users(data: dict):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f)

def create_user(username: str, password: str):
    users = load_users()
    if username in users:
        raise ValueError("Usuario ya existe")
    salt = secrets.token_bytes(16)
    users[username] = {"salt": salt.hex(), "hash": _hash(password, salt)}
    save_users(users)

def verify(username: str, password: str) -> bool:
    users = load_users()
    data = users.get(username)
    if not data:
        return False
    salt = bytes.fromhex(data["salt"])
    return _hash(password, salt) == data["hash"]
