"""HubSpot for tests: the emulator of saf-adapter-hs behind HTTPS, with its own certificates.

    python hubspot.py FOLDER PORT

It runs with the Python of the installed program. ``FOLDER/state.json`` is read again for every
request, so a test can change the account, the rights of the key, or break something.
"""

import datetime
import http.server
import json
import ssl
import sys
import time
from pathlib import Path

import httpx
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from saf_adapter_hs.emulator.server import HubSpotEmulator

FOLDER, PORT = Path(sys.argv[1]), int(sys.argv[2])
HOST = "api.hubapi.com"
SLOW_SEC = 40


def state() -> dict:
    return json.loads((FOLDER / "state.json").read_text(encoding="utf-8"))


def certificate(name: str) -> ssl.SSLContext:
    """A new authority (``name``.pem) and a certificate of it for HubSpot's address."""
    now = datetime.datetime.now(datetime.UTC)
    root_key, key = (ec.generate_private_key(ec.SECP256R1()) for _ in range(2))
    root = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, f"FAKE authority {name}")])
    own = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, HOST)])

    def signed(subject: x509.Name, public: ec.EllipticCurvePublicKey, is_root: bool):
        made = x509.CertificateBuilder().subject_name(subject).issuer_name(root)
        made = made.public_key(public).serial_number(x509.random_serial_number())
        made = made.not_valid_before(now - datetime.timedelta(days=1))
        made = made.not_valid_after(now + datetime.timedelta(days=30))
        made = made.add_extension(x509.BasicConstraints(is_root, None), critical=True)
        made = made.add_extension(x509.SubjectKeyIdentifier.from_public_key(public), critical=False)
        issuer = x509.AuthorityKeyIdentifier.from_issuer_public_key(root_key.public_key())
        made = made.add_extension(issuer, critical=False)
        if is_root:
            use = x509.KeyUsage(False, False, False, False, False, True, True, False, False)
            made = made.add_extension(use, critical=True)
        else:
            names = x509.SubjectAlternativeName([x509.DNSName(HOST)])
            made = made.add_extension(names, critical=False)
            usage = x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.SERVER_AUTH])
            made = made.add_extension(usage, critical=False)
        return made.sign(root_key, hashes.SHA256()).public_bytes(serialization.Encoding.PEM)

    (FOLDER / f"{name}.pem").write_bytes(signed(root, root_key.public_key(), True))
    pair = FOLDER / f"{name}-server.pem"
    private = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    pair.write_bytes(private + signed(own, key.public_key(), False))
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(pair)
    return context


FAULTS = {
    "limit_day": (429, {"policyName": "DAILY"}),
    "limit_short": (429, {"policyName": "TEN_SECONDLY_ROLLING"}),
    "strange_refusal": (403, {"category": "FORBIDDEN"}),
    "hubspot_error": (500, {"status": "error"}),
}
hubspot = HubSpotEmulator("1000001", db_path=FOLDER / "hubspot.sqlite")


class Answer(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def answer(self) -> None:
        now = state()
        size = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(size)
        path = self.path.partition("?")[0]
        with (FOLDER / "requests.txt").open("a", encoding="utf-8") as file:
            file.write(f"{self.command} {path}\n")
        fault = now["fault"] if path.startswith(now["fault_at"]) else ""
        if fault == "timeout":
            time.sleep(SLOW_SEC)
        if fault in FAULTS:
            status, content = FAULTS[fault]
            return self.send(status, json.dumps(content).encode())
        if fault == "unexpected_answer":
            return self.send(200, b"<html>Blocked by FAKE company</html>")
        hubspot.portal_id, hubspot.account_type = now["portal"], now["kind"]
        hubspot.accepted_keys = {now["key"]}
        hubspot.rights = {now["key"]: frozenset(now["rights"])}
        headers = {k: v for k, v in self.headers.items() if k.lower() != "content-length"}
        done = hubspot.handle(
            httpx.Request(self.command, f"https://{HOST}{self.path}", headers=headers, content=body)
        )
        return self.send(done.status_code, done.content)

    def send(self, status: int, content: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    do_GET = do_POST = do_PATCH = do_PUT = do_DELETE = answer  # noqa: N815

    def log_message(self, *_: object) -> None:
        pass


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request: object, client_address: object) -> None:
        pass  # a client that does not trust the certificate hangs up


if hubspot.count("tickets") == 0:
    hubspot.create("tickets", state()["ticket"])
contexts = {name: certificate(name) for name in ("trusted", "company")}


def choose(connection: ssl.SSLSocket, name: str | None, _: ssl.SSLContext) -> None:
    connection.context = contexts["company" if state()["fault"] == "certificate" else "trusted"]


contexts["trusted"].sni_callback = choose
server = Server(("127.0.0.1", PORT), Answer)
server.socket = contexts["trusted"].wrap_socket(
    server.socket, server_side=True, do_handshake_on_connect=False
)
(FOLDER / "port.txt").write_text(str(server.server_address[1]), encoding="utf-8")
server.serve_forever()
