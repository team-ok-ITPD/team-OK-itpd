#!/usr/bin/env python3
# [Shared] One-command launcher for Debug Gym v2 on Windows, macOS and Linux
"""Set up and start Debug Gym v2 from any folder.

    python run.py            # create .venv, install, migrate, start, open browser
    python run.py --demo     # also create demo accounts and sample data
    python run.py --test     # run the Django test suite instead of the server

On Windows use `py run.py` if `python` is not on PATH; on macOS or Linux use
`python3 run.py`. Only the Python standard library is needed to start it.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import venv
import webbrowser
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
VENV_DIR = PROJECT_DIR / ".venv"
REQUIREMENTS = PROJECT_DIR / "requirements.txt"
STAMP = VENV_DIR / ".requirements.sha256"
MIN_PYTHON = (3, 10)  # Django 5.2 needs Python 3.10 or newer
# `manage.py seed_demo` owns the demo data; the login page's quick sign-in buttons use it.
DEMO_DOMAIN = "@demo.debuggym.test"


def say(message: str = "") -> None:
    print(message, flush=True)


def fail(message: str) -> "None":
    say(f"\nError: {message}")
    sys.exit(1)


def venv_python() -> Path:
    folder = "Scripts" if os.name == "nt" else "bin"
    name = "python.exe" if os.name == "nt" else "python"
    return VENV_DIR / folder / name


def check_python() -> None:
    if sys.version_info < MIN_PYTHON:
        found = ".".join(str(n) for n in sys.version_info[:3])
        need = ".".join(str(n) for n in MIN_PYTHON)
        fail(f"Python {need} or newer is required (this is {found}). Install it from python.org.")


def ensure_venv() -> Path:
    python = venv_python()
    if not python.exists():
        say("Creating the virtual environment (.venv)...")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)
    if not python.exists():
        fail("The virtual environment was created but its Python is missing. Delete .venv and retry.")
    return python


def ensure_requirements(python: Path) -> None:
    digest = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()
    if STAMP.exists() and STAMP.read_text().strip() == digest:
        return
    say("Installing dependencies (needs an internet connection the first time)...")
    result = subprocess.run(
        [str(python), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(REQUIREMENTS)],
        cwd=PROJECT_DIR,
    )
    if result.returncode != 0:
        fail("pip could not install the dependencies. Check your network and retry.")
    STAMP.write_text(digest)


def shell_answer(python: Path, code: str) -> str | None:
    """Run code in `manage.py shell` and return its last printed line, or None on failure.

    Django 5.2's shell prints an "objects imported automatically" line first, so only
    the last line is the answer."""
    result = subprocess.run(
        [str(python), "manage.py", "shell", "-c", code],
        cwd=PROJECT_DIR, capture_output=True, text=True,
    )
    lines = result.stdout.strip().splitlines()
    return lines[-1].strip() if result.returncode == 0 and lines else None


def manage(python: Path, *args: str, check: bool = True) -> int:
    result = subprocess.run([str(python), "manage.py", *args], cwd=PROJECT_DIR)
    if check and result.returncode != 0:
        fail(f"`manage.py {' '.join(args)}` failed (exit code {result.returncode}).")
    return result.returncode


def port_is_free(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        return sock.connect_ex((host, port)) != 0


def wait_then_open(url: str, probe: str, open_browser: bool, timeout: int = 60) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            urllib.request.urlopen(probe, timeout=2).close()
        except urllib.error.HTTPError:
            break  # any HTTP answer means the server is up
        except OSError:
            time.sleep(0.5)
            continue
        else:
            break
    else:
        return
    say(f"\nDebug Gym is running at {url}  (press Ctrl+C to stop)")
    if open_browser:
        webbrowser.open(url)


def main() -> int:
    parser = argparse.ArgumentParser(description="Set up and run Debug Gym v2.")
    parser.add_argument("--port", type=int, default=8000, help="port for the dev server (default 8000)")
    parser.add_argument("--demo", action="store_true", help="create demo accounts and sample data")
    parser.add_argument("--test", action="store_true", help="run the Django tests and exit")
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = parser.parse_args()

    check_python()
    python = ensure_venv()
    ensure_requirements(python)

    if args.test:
        return manage(python, "test", check=False)

    manage(python, "migrate", "--noinput")

    if args.demo:
        if os.environ.get("DJANGO_DEBUG", "1") != "1":
            fail("--demo only runs with DJANGO_DEBUG=1 because it creates accounts with a known password.")
        exists = shell_answer(
            python, f"from core.models import User; print(User.objects.filter(email__endswith='{DEMO_DOMAIN}').exists())"
        )
        if exists == "True":
            say("\nDemo data already exists; keeping it. Use the sign-in buttons on the login page.")
            say("  To start over: python manage.py seed_demo --reset   (from the activated .venv)")
        else:
            manage(python, "seed_demo")
    else:
        if shell_answer(python, "from core.models import User; print(User.objects.count())") == "0":
            say("\nNo accounts exist yet. Re-run with --demo, or create an admin with:")
            say("  python manage.py createsuperuser   (from the activated .venv)")

    host = "127.0.0.1"
    if not port_is_free(host, args.port):
        fail(f"Port {args.port} is already in use. Stop that program or pass --port <number>.")

    url = f"http://{host}:{args.port}/"
    threading.Thread(
        target=wait_then_open,
        args=(url, url + "accounts/login/", not args.no_browser),
        daemon=True,
    ).start()
    try:
        return subprocess.run(
            [str(python), "manage.py", "runserver", f"{host}:{args.port}"], cwd=PROJECT_DIR
        ).returncode
    except KeyboardInterrupt:
        say("\nStopped.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
