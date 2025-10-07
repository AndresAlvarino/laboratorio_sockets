# udp_server.py - servidor UDP simple para comparación
import socket, time
HOST = '0.0.0.0'
PORT = 7000
print(f"Servidor UDP en {HOST}:{PORT}")
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    s.bind((HOST, PORT))
    while True:
        data, addr = s.recvfrom(8192)
        ts = time.time()
        s.sendto(f"ACK {len(data)}B t={ts}".encode('utf-8'), addr)
