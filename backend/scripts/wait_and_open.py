"""TeamFlow launcher helper: check server or wait and open browser."""

from __future__ import annotations

import socket
import sys
import time
import urllib.error
import urllib.request
import webbrowser

HOST = "127.0.0.1"
PORT = 8000
APP_URL = f"http://{HOST}:{PORT}/"
HEALTH_URL = f"{APP_URL}api/health"


def health_ok(timeout: float = 1.0) -> bool:
    try:
        with urllib.request.urlopen(HEALTH_URL, timeout=timeout) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def port_open() -> bool:
    try:
        with socket.create_connection((HOST, PORT), timeout=1):
            return True
    except OSError:
        return False


def open_browser() -> None:
    webbrowser.open(APP_URL)


def check_only() -> int:
    if health_ok():
        open_browser()
        return 0
    if port_open():
        print("[TeamFlow] Port 8000 is busy, but TeamFlow is not responding.")
        print("Stop the other process and try again.")
        return 2
    return 1


def wait_and_open() -> int:
    for _ in range(60):
        if health_ok():
            open_browser()
            return 0
        time.sleep(1)
    print("[TeamFlow] Server did not become ready in time.")
    return 1


def main() -> int:
    if "--check" in sys.argv[1:]:
        return check_only()
    return wait_and_open()


if __name__ == "__main__":
    raise SystemExit(main())
