"""EV Wallbox Security System - Backend Server & Controller.

Integrates cryptography, EEA analysis, wallbox simulation, attack testing,
and performance benchmarking.

Serves the modern enterprise cybersecurity dashboard from the 'web/' directory.
"""

from __future__ import annotations

import datetime
import http.server
import json
import mimetypes
import os
import secrets
import sys
import urllib.parse
from typing import Any

from crypto.sha256_module import generate_secret_key
from wallbox.charger import EVWallbox
from wallbox.protocol import EVCompanyServer
from attacks.tampering import tamper_firmware_payload
from attacks.replay import create_replay_attack
from attacks.wrong_key import create_wrong_key_attack, create_wrong_device_attack
from benchmarks.benchmark import (
    benchmark_generation_methods,
    benchmark_generation_vs_verification,
    benchmark_payload_sizes,
    benchmark_multi_device_scaling,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEB_DIR = os.path.join(BASE_DIR, "web")


class SystemController:
    """Central state controller coordinating Wallbox, Server, Attacks, and Benchmarks."""

    def __init__(self) -> None:
        self.device_id = "EV-WALLBOX-001"
        self.secret_key = generate_secret_key(32)
        self.server = EVCompanyServer()
        self.server.register_device(self.device_id, self.secret_key, initial_sequence=14)
        self.wallbox = EVWallbox(
            device_id=self.device_id,
            secret_key=self.secret_key,
            initial_version="1.0.0",
            initial_sequence=14,
            max_current="16A",
        )
        self.last_package: dict[str, Any] | None = None
        self.last_result: dict[str, Any] | None = None
        self.action_history: list[str] = [
            f"System initialized at {datetime.datetime.now().strftime('%H:%M:%S')}",
            f"Device: {self.device_id} | Shared Key: {self.secret_key.hex()[:12]}...",
        ]

    def reset_state(self) -> None:
        """Reset the system back to baseline state."""
        self.secret_key = generate_secret_key(32)
        self.server = EVCompanyServer()
        self.server.register_device(self.device_id, self.secret_key, initial_sequence=14)
        self.wallbox = EVWallbox(
            device_id=self.device_id,
            secret_key=self.secret_key,
            initial_version="1.0.0",
            initial_sequence=14,
            max_current="16A",
        )
        self.last_package = None
        self.last_result = None
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] System state reset to default v1.0.0"
        )

    def run_legitimate_update(self, version: str = "2.0.0") -> dict[str, Any]:
        """Perform legitimate OTA update flow."""
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Server creating update v{version}..."
        )
        package = self.server.create_update(
            device_id=self.device_id,
            version=version,
        )
        self.last_package = package
        result = self.wallbox.receive_update(package)
        self.last_result = result
        return result

    def run_tampering_attack(self) -> dict[str, Any]:
        """Simulate attacker tampering with firmware payload."""
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Attacker intercepting package and injecting malware..."
        )
        legit_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        tampered_pkg = tamper_firmware_payload(
            legit_pkg,
            malicious_bytes=b"# MALICIOUS INJECTION: OVERLOAD CHARGER CURRENT TO 64A",
        )
        self.last_package = tampered_pkg
        result = self.wallbox.receive_update(tampered_pkg)
        self.last_result = result
        return result

    def run_replay_attack(self) -> dict[str, Any]:
        """Simulate replaying an already accepted package."""
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Attacker attempting replay of sequence {self.wallbox.last_sequence}..."
        )
        captured_pkg = self.server.create_update(
            device_id=self.device_id,
            version="1.0.0",
            custom_sequence=self.wallbox.last_sequence,
        )
        replayed_pkg = create_replay_attack(captured_pkg)
        self.last_package = replayed_pkg
        result = self.wallbox.receive_update(replayed_pkg)
        self.last_result = result
        return result

    def run_wrong_key_attack(self) -> dict[str, Any]:
        """Simulate forging HMAC with unauthorized key."""
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Attacker signing package with arbitrary private key..."
        )
        attacker_key = secrets.token_bytes(32)
        legit_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        forged_pkg = create_wrong_key_attack(legit_pkg, attacker_key=attacker_key)
        self.last_package = forged_pkg
        result = self.wallbox.receive_update(forged_pkg)
        self.last_result = result
        return result

    def run_wrong_device_attack(self) -> dict[str, Any]:
        """Simulate sending packet destined for another device."""
        self.action_history.append(
            f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Testing delivery of packet intended for EV-WALLBOX-999..."
        )
        legit_pkg = self.server.create_update(
            device_id=self.device_id,
            version="2.0.0",
        )
        mismatched_pkg = create_wrong_device_attack(
            legit_pkg, wrong_device_id="EV-WALLBOX-999"
        )
        self.last_package = mismatched_pkg
        result = self.wallbox.receive_update(mismatched_pkg)
        self.last_result = result
        return result


SYSTEM = SystemController()


class DashboardHTTPHandler(http.server.BaseHTTPRequestHandler):
    """High-performance HTTP Request Handler serving static UI assets and REST APIs."""

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress standard HTTP server request noise."""
        return

    def do_GET(self) -> None:
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query = urllib.parse.parse_qs(parsed_url.query)

        # ----------------------------------------------------------------------
        # REST API ROUTING
        # ----------------------------------------------------------------------
        if path == "/api/state":
            wb = SYSTEM.wallbox
            data = {
                "device_id": wb.device_id,
                "status": wb.status,
                "current_version": wb.current_version,
                "last_sequence": wb.last_sequence,
                "max_current": wb.max_current,
                "key_preview": SYSTEM.secret_key.hex()[:16]
                + "..."
                + SYSTEM.secret_key.hex()[-8:],
                "last_hmac": SYSTEM.last_package.get("hmac", "")
                if SYSTEM.last_package
                else None,
                "last_package": SYSTEM.last_package,
                "log": wb.audit_log,
            }
            self._send_json(data)
            return

        elif path == "/api/action":
            cmd = query.get("cmd", [""])[0]
            resp: dict[str, Any] = {"success": True, "message": ""}

            if cmd == "update":
                version = query.get("version", ["2.0.0"])[0]
                resp = SYSTEM.run_legitimate_update(version)
            elif cmd == "tamper":
                resp = SYSTEM.run_tampering_attack()
            elif cmd == "replay":
                resp = SYSTEM.run_replay_attack()
            elif cmd == "wrong_key":
                resp = SYSTEM.run_wrong_key_attack()
            elif cmd == "wrong_device":
                resp = SYSTEM.run_wrong_device_attack()
            elif cmd == "reset":
                SYSTEM.reset_state()
                resp = {
                    "success": True,
                    "message": "System state reset to baseline v1.0.0",
                }
            elif cmd == "benchmark":
                t1 = benchmark_generation_methods(iterations=1000, payload_size=1024)
                t2 = benchmark_generation_vs_verification(
                    iterations=1000, payload_size=1024
                )
                t3 = benchmark_payload_sizes()
                t4 = benchmark_multi_device_scaling()
                resp = {
                    "success": True,
                    "message": "Benchmarks executed successfully",
                    "benchmark": {
                        "methods": t1,
                        "gen_ver": t2,
                        "sizes": t3,
                        "fleet": t4,
                    },
                }

            self._send_json(resp)
            return

        # ----------------------------------------------------------------------
        # STATIC ASSETS SERVING FROM web/
        # ----------------------------------------------------------------------
        clean_path = path.lstrip("/")
        if clean_path in ("", "index.html"):
            file_path = os.path.join(WEB_DIR, "index.html")
        else:
            file_path = os.path.join(WEB_DIR, clean_path)

        # Normalize and prevent directory traversal
        file_path = os.path.abspath(file_path)
        if not file_path.startswith(WEB_DIR) or not os.path.isfile(file_path):
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"404 Not Found")
            return

        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = "application/octet-stream"

        try:
            with open(file_path, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", f"{mime_type}; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            self.wfile.write(content)
        except OSError:
            self.send_response(500)
            self.end_headers()

    def _send_json(self, data: Any) -> None:
        payload = json.dumps(data).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(payload)


def start_standalone_web_server(port: int = 8501) -> None:
    """Start the zero-dependency built-in HTTP server dashboard."""
    server_address = ("127.0.0.1", port)
    try:
        httpd = http.server.HTTPServer(server_address, DashboardHTTPHandler)
    except OSError:
        port = 8502
        server_address = ("127.0.0.1", port)
        httpd = http.server.HTTPServer(server_address, DashboardHTTPHandler)

    print(f"\n=======================================================")
    print(f"  EV Wallbox Secure-OTA Telemetry & Cryptographic Verification")
    print(f"  Dashboard Live: http://localhost:{port}/")
    print(f"  Press Ctrl+C to stop.")
    print(f"=======================================================\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down dashboard...")
        httpd.server_close()


def run_interactive_cli() -> None:
    """Interactive command-line demonstration."""
    print("=" * 65)
    print("      EV WALLBOX SECURITY SYSTEM - INTERACTIVE CONSOLE")
    print("=" * 65)
    while True:
        wb = SYSTEM.wallbox
        print(
            f"\nDevice: {wb.device_id} | Status: {wb.status} | Version: v{wb.current_version} | Seq: {wb.last_sequence}"
        )
        print("-" * 65)
        print("1. [ VERIFY UPDATE ] Send Legitimate Firmware v2.0")
        print("2. [ TAMPER FIRMWARE ] Simulate Firmware Tampering Attack")
        print("3. [ REPLAY UPDATE ] Simulate Replay Attack")
        print("4. [ WRONG KEY ATTACK ] Simulate Forged HMAC Signature")
        print("5. [ WRONG DEVICE ATTACK ] Simulate Device ID Mismatch")
        print("6. [ RUN BENCHMARK ] Run Performance Timing & Scaling Tests")
        print("7. [ WEB DASHBOARD ] Launch Local Web UI")
        print("8. [ RESET STATE ] Reset Wallbox to Initial v1.0.0")
        print("0. Exit")
        choice = input("\nSelect Option [0-8]: ").strip()

        if choice == "1":
            SYSTEM.run_legitimate_update("2.0.0")
        elif choice == "2":
            SYSTEM.run_tampering_attack()
        elif choice == "3":
            SYSTEM.run_replay_attack()
        elif choice == "4":
            SYSTEM.run_wrong_key_attack()
        elif choice == "5":
            SYSTEM.run_wrong_device_attack()
        elif choice == "6":
            from benchmarks.benchmark import run_all_benchmarks

            run_all_benchmarks()
        elif choice == "7":
            start_standalone_web_server()
            break
        elif choice == "8":
            SYSTEM.reset_state()
        elif choice == "0":
            print("Exiting.")
            break
        else:
            print("Invalid option.")

        print("\nLatest Wallbox Log Entries:")
        for entry in SYSTEM.wallbox.audit_log[-5:]:
            print(f"  {entry}")


if __name__ == "__main__":
    if "--cli" in sys.argv:
        run_interactive_cli()
    else:
        start_standalone_web_server()
