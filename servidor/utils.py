# utils.py - utilidades del servidor
import threading, os, datetime

LOGS_DIR = os.path.join(os.path.dirname(__file__), "..", "logs")
os.makedirs(LOGS_DIR, exist_ok=True)
CHAT_LOG = os.path.join(LOGS_DIR, "chat.log")

clientes = []
nombres = {}  # socket -> username
lock = threading.Lock()

def log_line(txt: str):
    ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] {txt}\n"
    with open(CHAT_LOG, "a", encoding="utf-8") as f:
        f.write(line)
    print(line, end="")

def broadcast(data: bytes, exclude=None):
    with lock:
        for c in list(clientes):
            if c is exclude:
                continue
            try:
                c.sendall(data)
            except:
                try:
                    c.close()
                finally:
                    clientes.remove(c)
                    nombres.pop(c, None)
