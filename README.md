# Laboratorio Sockets — v3

**App:** Chat Seguro TCP

## Estructura
```
laboratorio_sockets_gui_v3/
├─ servidor/
│  ├─ chat_tcp.py
│  ├─ users.py
│  ├─ utils.py
│  └─ udp_server.py
├─ cliente/
│  ├─ chat_cliente_gui.py
│  └─ udp_client.py
├─ archivos/
└─ logs/
```

## Pasos
1) Crear/activar venv
```bash
python -m venv venv
# Windows: venv\Scripts\Activate.ps1
# Linux/Mac: source venv/bin/activate
```

2) Lanzar servidor TCP
```bash
cd servidor
python chat_tcp.py
```

3) Abrir cliente GUI
```bash
cd cliente
python chat_cliente_gui.py
```

4) Probar UDP (opcional)
```bash
python servidor/udp_server.py
python cliente/udp_client.py
```

Usuarios se guardan en `servidor/users.json`.
Logs en `logs/chat.log`. Archivos recibidos en `archivos/`.
