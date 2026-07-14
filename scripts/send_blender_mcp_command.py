"""Send an execute_code command through the existing Blender MCP socket bridge."""

import json
import socket
import sys
from pathlib import Path


def receive_json(sock):
    chunks = []
    while True:
        chunk = sock.recv(65536)
        if not chunk:
            break
        chunks.append(chunk)
        try:
            return json.loads(b"".join(chunks).decode("utf-8"))
        except json.JSONDecodeError:
            continue
    raise RuntimeError("Blender MCP closed the connection without a complete response")


script_path = Path(sys.argv[1]).resolve()
command = {
    "type": "execute_code",
    "params": {"code": script_path.read_text(encoding="utf-8")},
}

with socket.create_connection(("127.0.0.1", 9876), timeout=15) as sock:
    sock.settimeout(180)
    sock.sendall(json.dumps(command).encode("utf-8"))
    response = receive_json(sock)

print(json.dumps(response, ensure_ascii=False, indent=2))
if response.get("status") != "success":
    raise SystemExit(1)

