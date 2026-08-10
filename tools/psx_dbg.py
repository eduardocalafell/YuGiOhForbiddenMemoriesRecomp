#!/usr/bin/env python3
"""Minimal reconnect-per-call client for psxrecomp's TCP debug server.

The server (psxrecomp/TCP_COMMANDS.md) closes the connection after one
request/response, so this opens a fresh connection for every call rather
than keeping one socket open — see docs/tcp-input-injection.md.

Usage:
    python3 tools/psx_dbg.py ping
    python3 tools/psx_dbg.py screenshot path=C:/tmp/shot.png
    python3 tools/psx_dbg.py press buttons=0xBFFF frames=5   # tap Cross
    python3 tools/psx_dbg.py clear_input
"""
import socket, json, sys

PORT = 4470


def send(cmd, **kw):
    d = {"id": 1, "cmd": cmd}
    d.update(kw)
    with socket.create_connection(("127.0.0.1", PORT), timeout=5) as s:
        s.sendall((json.dumps(d) + "\n").encode())
        s.settimeout(5)
        buf = b""
        try:
            while not buf.endswith(b"\n"):
                chunk = s.recv(65536)
                if not chunk:
                    break
                buf += chunk
        except socket.timeout:
            pass
        return buf.decode(errors="replace")


if __name__ == "__main__":
    cmd = sys.argv[1]
    kwargs = {}
    for arg in sys.argv[2:]:
        k, _, v = arg.partition("=")
        try:
            v = int(v, 0)
        except ValueError:
            pass
        kwargs[k] = v
    print(send(cmd, **kwargs))
