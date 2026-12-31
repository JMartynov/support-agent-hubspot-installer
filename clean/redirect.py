"""Only in a temporary installation for tests: api.hubapi.com is the emulator on this computer.

Python loads this file in every process of that installation, also in the server that Claude
starts. Nothing of it is in the package. Without a running emulator the address leads nowhere, so
no test can reach the real HubSpot by mistake.
"""

import os
import socket
from pathlib import Path

import anyio

FOLDER = Path(__file__).with_name("hubspot-folder.txt").read_text(encoding="utf-8").strip()
HOST = "api.hubapi.com"
if not (Path(FOLDER) / "system-store").exists():  # a test wants the store of this computer
    os.environ["SSL_CERT_FILE"] = str(Path(FOLDER) / "trusted.pem")
connect, connect_async = socket.create_connection, anyio.connect_tcp


def place(host: str, port: int) -> tuple[str, int]:
    if host != HOST:
        return host, port
    if (Path(FOLDER) / "unknown").exists():
        raise socket.gaierror(socket.EAI_NONAME, "FAKE name not known")
    return "127.0.0.1", int((Path(FOLDER) / "port.txt").read_text(encoding="utf-8"))


def create_connection(address, *words, **options):
    return connect(place(*address), *words, **options)


async def connect_tcp(remote_host, remote_port, **options):
    host, port = place(str(remote_host), remote_port)
    return await connect_async(host, port, **options)


socket.create_connection = create_connection
anyio.connect_tcp = connect_tcp
