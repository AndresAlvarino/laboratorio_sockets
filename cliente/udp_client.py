# udp_client.py - cliente UDP de prueba
import socket
HOST = '127.0.0.1'
PORT = 7000
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
    for i in range(3):
        s.sendto(f"Hola UDP #{i}".encode('utf-8'), (HOST, PORT))
        data, _ = s.recvfrom(8192)
        print("Respuesta:", data.decode('utf-8', errors='replace'))
