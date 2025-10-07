# chat_tcp.py - servidor TCP con auth/registro, chat y envío de archivos
import socket, threading, struct, os
from utils import broadcast, log_line, clientes, lock, nombres
import users

HOST = '0.0.0.0'
PORT = 6000
ARCHIVOS_DIR = os.path.join(os.path.dirname(__file__), "..", "archivos")
os.makedirs(ARCHIVOS_DIR, exist_ok=True)

def send_packet(conn, typ: bytes, payload: bytes):
    conn.sendall(struct.pack('!I', 1 + len(payload)) + typ + payload)

def recv_exact(conn, n):
    data = b''
    while len(data) < n:
        chunk = conn.recv(n - len(data))
        if not chunk:
            return None
        data += chunk
    return data

def handle_client(conn, addr):
    with lock:
        clientes.append(conn)
    uname = f"{addr[0]}:{addr[1]}"
    try:
        header = recv_exact(conn, 4)
        if not header: return
        msg_len = struct.unpack('!I', header)[0]
        packet = recv_exact(conn, msg_len)
        if not packet: return

        action = packet[0:1]
        p = packet[1:]
        ulen = struct.unpack('!H', p[:2])[0]
        uname = p[2:2+ulen].decode('utf-8', errors='replace')
        rest = p[2+ulen:]
        plen = struct.unpack('!H', rest[:2])[0]
        passwd = rest[2:2+plen].decode('utf-8', errors='replace')

        if action == b'N':
            try:
                users.create_user(uname, passwd)
                send_packet(conn, b'R', bytes([1]) + struct.pack('!H', len(b'Registro OK')) + b'Registro OK')
                log_line(f"+ Nuevo usuario registrado: {uname}")
            except ValueError as e:
                msg = str(e).encode("utf-8")
                send_packet(conn, b'R', bytes([0]) + struct.pack('!H', len(msg)) + msg)
                return
        elif action == b'A':
            if users.verify(uname, passwd):
                send_packet(conn, b'R', bytes([1]) + struct.pack('!H', 2) + b'OK')
                log_line(f"+ {uname} autenticado desde {addr}")
            else:
                send_packet(conn, b'R', bytes([0]) + struct.pack('!H', len(b'Auth rechazada')) + b'Auth rechazada')
                return
        else:
            send_packet(conn, b'R', bytes([0]) + struct.pack('!H', len(b'Protocolo invalido')) + b'Protocolo invalido')
            return

        with lock:
            nombres[conn] = uname

        while True:
            header = recv_exact(conn, 4)
            if not header: break
            mlen = struct.unpack('!I', header)[0]
            pkt = recv_exact(conn, mlen)
            if not pkt: break
            typ = pkt[0:1]
            payload = pkt[1:]

            if typ == b'C':
                text = payload.decode('utf-8', errors='replace')
                log_line(f"CHAT {uname}: {text}")
                broadcast(header + pkt, exclude=conn)
            elif typ == b'F':
                name_len = struct.unpack('!H', payload[:2])[0]
                fname = payload[2:2+name_len].decode('utf-8', errors='replace')
                fdata = payload[2+name_len:]
                save_path = os.path.join(ARCHIVOS_DIR, f"RECIBIDO_{fname}")
                with open(save_path, 'wb') as f:
                    f.write(fdata)
                log_line(f"FILE {uname} -> {fname} ({len(fdata)} bytes)")
                broadcast(header + pkt, exclude=conn)
            else:
                log_line(f"WARN {uname}: tipo desconocido {typ}")

    except Exception as e:
        log_line(f"ERR cliente {addr}: {e}")
    finally:
        with lock:
            if conn in clientes:
                clientes.remove(conn)
            nombres.pop(conn, None)
        try:
            conn.close()
        finally:
            log_line(f"- {uname} desconectado")

def main():
    log_line(f"Servidor TCP escuchando en {HOST}:{PORT}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((HOST, PORT))
        s.listen()
        while True:
            conn, addr = s.accept()
            threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

if __name__ == '__main__':
    main()
