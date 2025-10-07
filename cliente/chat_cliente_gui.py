# chat_cliente_gui.py - GUI modo oscuro + login/registro (opción 1: dos ventanas)
import socket, struct, threading, os
import tkinter as tk
from tkinter import Toplevel, messagebox, filedialog, scrolledtext

HOST = '127.0.0.1'
PORT = 6000

BG = "#1e1e1e"        # fondo app
FG = "#ffffff"        # texto
CHAT_BG = "#000000"   # fondo área chat
CHAT_FG = "#00ff99"   # texto chat (verde)
BTN_BG = "#2d2d30"
ENTRY_BG = "#2a2a2a"
ENTRY_FG = "#ffffff"

def recv_exact(sock, n):
    data = b''
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            return None
        data += chunk
    return data

class ClienteGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Chat Seguro TCP")
        self.root.configure(bg=BG)
        self.sock = None

        self.txt = scrolledtext.ScrolledText(root, width=80, height=22, state=tk.DISABLED, bg=CHAT_BG, fg=CHAT_FG, insertbackground=FG)
        self.txt.grid(row=0, column=0, columnspan=3, padx=10, pady=(10,5))

        self.entry = tk.Entry(root, width=64, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=FG, relief="flat")
        self.entry.grid(row=1, column=0, padx=10, pady=(0,10), sticky="we")
        self.entry.bind('<Return>', lambda e: self.enviar_mensaje())

        self.btn_enviar = tk.Button(root, text="Enviar", command=self.enviar_mensaje, bg=BTN_BG, fg=FG, relief="flat")
        self.btn_enviar.grid(row=1, column=1, padx=5, pady=(0,10))

        self.btn_archivo = tk.Button(root, text="Enviar archivo", command=self.enviar_archivo, bg=BTN_BG, fg=FG, relief="flat")
        self.btn_archivo.grid(row=1, column=2, padx=5, pady=(0,10))

        self.ventana_bienvenida()

    def ventana_bienvenida(self):
        win = Toplevel(self.root)
        win.title("Bienvenido")
        win.configure(bg=BG)
        win.grab_set()

        lbl = tk.Label(win, text="Bienvenido al Chat Seguro TCP", bg=BG, fg=FG, font=("Segoe UI", 12, "bold"))
        lbl.grid(row=0, column=0, columnspan=2, padx=20, pady=(15,10))

        btn_login = tk.Button(win, text="Iniciar Sesión", bg=BTN_BG, fg=FG, relief="flat",
                              command=lambda: (win.destroy(), self.form_auth('A')))
        btn_login.grid(row=1, column=0, padx=10, pady=10, ipadx=10, ipady=4)

        btn_reg = tk.Button(win, text="Registrarse", bg=BTN_BG, fg=FG, relief="flat",
                            command=lambda: (win.destroy(), self.form_auth('N')))
        btn_reg.grid(row=1, column=1, padx=10, pady=10, ipadx=10, ipady=4)

    def form_auth(self, action_type):
        win = Toplevel(self.root)
        win.title("Autenticación" if action_type=='A' else "Registro")
        win.configure(bg=BG)
        win.grab_set()

        tk.Label(win, text="Usuario:", bg=BG, fg=FG).grid(row=0, column=0, padx=10, pady=(12,6), sticky="e")
        tk.Label(win, text="Contraseña:", bg=BG, fg=FG).grid(row=1, column=0, padx=10, pady=6, sticky="e")

        ent_user = tk.Entry(win, width=28, bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=FG, relief="flat")
        ent_pass = tk.Entry(win, width=28, show="*", bg=ENTRY_BG, fg=ENTRY_FG, insertbackground=FG, relief="flat")
        ent_user.grid(row=0, column=1, padx=10, pady=(12,6))
        ent_pass.grid(row=1, column=1, padx=10, pady=6)

        def do_send():
            username = ent_user.get().strip()
            password = ent_pass.get().strip()
            if not username or not password:
                messagebox.showerror("Error", "Completa usuario y contraseña")
                return
            try:
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((HOST, PORT))
                u = username.encode('utf-8'); p = password.encode('utf-8')
                payload = struct.pack('!H', len(u)) + u + struct.pack('!H', len(p)) + p
                self.sock.sendall(struct.pack('!I', 1 + len(payload)) + action_type.encode('utf-8') + payload)

                header = recv_exact(self.sock, 4)
                if not header: raise RuntimeError("Sin respuesta del servidor")
                mlen = struct.unpack('!I', header)[0]
                pkt = recv_exact(self.sock, mlen)
                if not pkt or pkt[0:1] != b'R': raise RuntimeError("Protocolo inesperado")
                ok = pkt[1]
                msg_len = struct.unpack('!H', pkt[2:4])[0]
                msg = pkt[4:4+msg_len].decode('utf-8', errors='replace')

                if not ok:
                    messagebox.showerror("Error", msg or "Acceso denegado")
                    self.sock.close()
                    self.sock = None
                    return

                if action_type == 'A':
                    messagebox.showinfo("Éxito", f"Bienvenido {username}")
                else:
                    messagebox.showinfo("Éxito", f"Usuario {username} registrado")

                threading.Thread(target=self.loop_rx, daemon=True).start()
                self.log("[Conectado y autenticado]")
                win.destroy()

            except Exception as e:
                messagebox.showerror("Error", str(e))
                if self.sock:
                    try: self.sock.close()
                    except: pass
                self.sock = None

        tk.Button(win, text="Aceptar", command=do_send, bg=BTN_BG, fg=FG, relief="flat").grid(row=2, column=0, padx=10, pady=(8,12), ipadx=10)
        tk.Button(win, text="Cancelar", command=win.destroy, bg=BTN_BG, fg=FG, relief="flat").grid(row=2, column=1, padx=10, pady=(8,12), ipadx=10)

    def log(self, line):
        self.txt.config(state=tk.NORMAL)
        self.txt.insert(tk.END, line + "\n")
        self.txt.config(state=tk.DISABLED)
        self.txt.see(tk.END)

    def enviar_mensaje(self):
        if not self.sock:
            messagebox.showerror("Error", "No estás conectado")
            return
        msg = self.entry.get().strip()
        if not msg: return
        data = msg.encode('utf-8')
        self.sock.sendall(struct.pack('!I', 1+len(data)) + b'C' + data)
        self.log(f"Tú: {msg}")
        self.entry.delete(0, tk.END)

    def enviar_archivo(self):
        if not self.sock:
            messagebox.showerror("Error", "No estás conectado")
            return
        path = filedialog.askopenfilename()
        if not path: return
        name = os.path.basename(path).encode('utf-8')
        with open(path, 'rb') as f:
            content = f.read()
        payload = struct.pack('!H', len(name)) + name + content
        self.sock.sendall(struct.pack('!I', 1+len(payload)) + b'F' + payload)
        self.log(f"[Archivo enviado] {os.path.basename(path)} ({len(content)} bytes)")

    def loop_rx(self):
        while True:
            try:
                header = recv_exact(self.sock, 4)
                if not header: break
                mlen = struct.unpack('!I', header)[0]
                pkt = recv_exact(self.sock, mlen)
                if not pkt: break
                typ = pkt[0:1]; p = pkt[1:]
                if typ == b'C':
                    self.log(p.decode('utf-8', errors='replace'))
                elif typ == b'F':
                    name_len = struct.unpack('!H', p[:2])[0]
                    name = p[2:2+name_len].decode('utf-8', errors='replace')
                    data = p[2+name_len:]
                    save_dir = os.path.join(os.path.dirname(__file__), "..", "archivos")
                    os.makedirs(save_dir, exist_ok=True)
                    save_path = os.path.join(save_dir, f"DESCARGADO_{name}")
                    with open(save_path, 'wb') as f:
                        f.write(data)
                    self.log(f"[Archivo recibido] {name} -> {save_path}")
            except Exception as e:
                self.log(f"[Error] {e}")
                break

if __name__ == '__main__':
    root = tk.Tk()
    app = ClienteGUI(root)
    root.mainloop()
