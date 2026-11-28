"""Exercise the release binary's TLS key exchange on an AVX-less CPU."""
import json
import socket
import ssl
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


with tempfile.TemporaryDirectory() as tmp, socket.socket() as listener:
    cert, key = (str(Path(tmp, name)) for name in ("cert.pem", "key.pem"))
    subprocess.run(
        ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
         "-subj", "/CN=localhost", "-addext", "subjectAltName=IP:127.0.0.1",
         "-keyout", key, "-out", cert],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    tls.load_cert_chain(cert, key)
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    listener.settimeout(15)

    def serve():
        conn, _ = listener.accept()
        with conn:
            conn.settimeout(10)
            try:
                with tls.wrap_socket(conn, server_side=True):
                    raise AssertionError("the worker trusted the self-signed certificate")
            except ssl.SSLError as exc:
                # Different TLS stacks report an untrusted certificate with either alert.
                assert exc.reason in {"TLSV1_ALERT_UNKNOWN_CA", "SSLV3_ALERT_CERTIFICATE_UNKNOWN"}, exc

    config = {"baseUrl": f"https://127.0.0.1:{listener.getsockname()[1]}",
              "requestTimeoutSeconds": 10,
              "credentials": {"email": "smoke@example.invalid", "password": "smoke"}}
    with ThreadPoolExecutor(max_workers=1) as executor:
        handshake = executor.submit(serve)
        run = subprocess.run(
            ["qemu-x86_64", "-cpu", "Nehalem", sys.argv[1], "--realtime", "--config-json-stdin"],
            input=json.dumps(config), text=True, capture_output=True, timeout=15,
        )
        assert run.returncode == 2, (run.returncode, run.stdout, run.stderr)
        handshake.result()
        events = [json.loads(line) for line in run.stdout.splitlines()]
        assert any(event.get("type") == "http_request" and event.get("operation") == "sign_in"
                   for event in events), events
        assert events[-1].get("error_code") == "NETWORK_ERROR", events
