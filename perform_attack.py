"""
perform_attack.py
=================
Single entry point for the Revolut phishing simulation.

What this script does:
  1. Detects (or accepts) the operating system
  2. Creates a Python virtual environment inside the project folder
  3. Installs all required packages from requirements.txt
  4. Opens a new terminal window running the Flask server (app.py)
  5. Waits until the server is ready
  6. Keeps running until the attacker presses Ctrl+C

Usage:
  python perform_attack.py              # auto-detect OS
  python perform_attack.py --os windows
  python perform_attack.py --os mac
  python perform_attack.py --os linux
"""

import argparse
import os
import platform
import signal
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


# Paths
BASE_DIR    = Path(__file__).resolve().parent
APP_DIR     = BASE_DIR / "app"
VENV_DIR    = BASE_DIR / "venv"
FLASK_PORT  = 5000
FLASK_URL   = f"http://localhost:{FLASK_PORT}"


# Helpers
def print_banner():
    print()
    print("=" * 60)
    print("  Revolut Phishing Simulation")
    print("=" * 60)
    print()


def detect_os():
    """Auto-detect the current operating system"""
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    elif system == "darwin":
        return "mac"
    else:
        return "linux"


def get_python_executable():
    """Return the path to the Python executable inside the virtual environment"""
    if platform.system().lower() == "windows":
        return str(VENV_DIR / "Scripts" / "python.exe")
    return str(VENV_DIR / "bin" / "python")


def get_pip_executable():
    """Return the path to pip inside the virtual environment"""
    if platform.system().lower() == "windows":
        return str(VENV_DIR / "Scripts" / "pip.exe")
    return str(VENV_DIR / "bin" / "pip")


def create_virtualenv():
    """Create a Python virtual environment if one does not already exist"""
    if VENV_DIR.exists():
        print("[SETUP] Virtual environment already exists, skipping creation")
        return
    print("[SETUP] Creating virtual environment...")
    subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    print("[SETUP] Virtual environment created")


def install_requirements():
    """Install all packages listed in app/requirements.txt into the venv"""
    requirements_file = APP_DIR / "requirements.txt"
    if not requirements_file.exists():
        print(f"[ERROR] requirements.txt not found at {requirements_file}")
        sys.exit(1)
    print("[SETUP] Installing requirements...")
    subprocess.run(
        [get_pip_executable(), "install", "-r", str(requirements_file), "--quiet"],
        check=True
    )
    print("[SETUP] Requirements installed")


def open_terminal_and_run_server(os_name):
    """
    Open a new visible terminal window that runs the Flask server
    The window stays open so the attacker can see server logs
    Returns the subprocess handle
    """
    python_exe = get_python_executable()
    app_script = str(APP_DIR / "app.py")

    # Build the command that will run inside the new terminal
    run_command = f'"{python_exe}" "{app_script}"'

    print(f"[SERVER] Opening new terminal window with Flask server...")

    if os_name == "windows":
        # 'start' opens a new cmd window; /k keeps it open after the command exits
        proc = subprocess.Popen(
            f'start "Revolut Flask Server" cmd /k "{run_command}"',
            shell=True,
            cwd=str(APP_DIR)
        )

    elif os_name == "mac":
        try:
            # Write a small shell script to a temp file to avoid quoting issues
            shell_script = BASE_DIR / "_start_server.sh"
            with open(shell_script, "w") as f:
                f.write(f'#!/bin/bash\ncd "{APP_DIR}"\n"{python_exe}" "{app_script}"\n')
            shell_script.chmod(0o755)

            apple_script = f'tell application "Terminal" to activate\ntell application "Terminal" to do script "bash \\"{shell_script}\\""'
            proc = subprocess.Popen(["osascript", "-e", apple_script])
        except Exception:
            log_file = BASE_DIR / "server.log"
            print(f"[SERVER] Terminal open failed. Running in background. Logs: {log_file}")
            with open(log_file, "w") as f:
                proc = subprocess.Popen(
                    [python_exe, app_script],
                    cwd=str(APP_DIR), stdout=f, stderr=f
                )

    else:
        # Linux — try common terminal emulators in order of preference
        terminals = [
            ["gnome-terminal", "--", "bash", "-c", f"cd '{APP_DIR}' && {run_command}; exec bash"],
            ["xterm", "-e", f"cd '{APP_DIR}' && {run_command}; bash"],
            ["konsole", "--noclose", "-e", "bash", "-c", f"cd '{APP_DIR}' && {run_command}"],
            ["xfce4-terminal", "--hold", "-e", f"bash -c \"cd '{APP_DIR}' && {run_command}\""],
        ]
        proc = None
        for terminal_cmd in terminals:
            try:
                proc = subprocess.Popen(terminal_cmd)
                break
            except FileNotFoundError:
                continue
        if proc is None:
            # No GUI terminal found — run in the background and log to file
            log_file = BASE_DIR / "server.log"
            print(f"[SERVER] No GUI terminal found. Running in background. Logs: {log_file}")
            with open(log_file, "w") as f:
                proc = subprocess.Popen(
                    [python_exe, app_script],
                    cwd=str(APP_DIR),
                    stdout=f,
                    stderr=f
                )

    return proc


def wait_for_server(timeout=30):
    """
    Poll localhost:5000 until Flask responds or timeout is reached
    Returns True if the server is ready, False if it timed out
    """
    print(f"[SERVER] Waiting for Flask to start at {FLASK_URL}...")
    start = time.time()
    while time.time() - start < timeout:
        try:
            urllib.request.urlopen(FLASK_URL, timeout=2)
            return True
        except Exception:
            time.sleep(1)
    return False


def keep_alive():
    """
    Keep the script running and print a periodic status message
    Exits cleanly when the attacker presses Ctrl+C
    """
    print()
    print("=" * 60)
    print(" Server is running. Share the URL below with the victim")
    print(f" Fake login page : {FLASK_URL}")
    print()
    print(" Captured sessions : app/captured_sessions.jsonl")
    print(" Submitted inputs  : app/submissions.jsonl")
    print()
    print(" Press Ctrl+C to stop the server.")
    print("=" * 60)
    print()

    def handle_exit(sig, frame):
        print()
        print("[EXIT] Stopping simulation")
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_exit)

    # Print a heartbeat every 5 minutes so the attacker knows the script is alive
    interval = 300
    while True:
        time.sleep(interval)
        print(f"[STATUS] Server still running at {FLASK_URL}  —  Press Ctrl+C to stop")


# ── Main ────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(
        description="Revolut phishing simulation — setup and launch script"
    )
    parser.add_argument(
        "--os",
        choices=["windows", "mac", "linux"],
        default=None,
        help=(
            "Operating system override"
            "If not provided, the OS is detected automatically"
            "Valid values: windows, mac, linux"
        )
    )
    args = parser.parse_args()

    print_banner()

    # Determine the OS
    os_name = args.os if args.os else detect_os()
    print(f"[SETUP] Operating system: {os_name}")

    # Check Python version (3.8+ required)
    if sys.version_info < (3, 8):
        print("[ERROR] Python 3.8 or higher is required")
        sys.exit(1)
    print(f"[SETUP] Python version: {platform.python_version()}")

    # Check that the app folder exists
    if not APP_DIR.exists():
        print(f"[ERROR] App folder not found: {APP_DIR}")
        print("Make sure perform_attack.py is in the same folder as the 'app' directory")
        sys.exit(1)

    # Step 1: Create virtual environment
    create_virtualenv()

    # Step 2: Install requirements
    install_requirements()

    # Step 3: Open a new terminal and start Flask
    server_proc = open_terminal_and_run_server(os_name)

    # Step 4: Wait for Flask to be ready
    if wait_for_server(timeout=30):
        print(f"[SERVER] Flask is ready")
    else:
        print("[WARNING] Flask did not respond within 30 seconds")
        print("Check the server terminal window for errors")

    # Step 5: Keep this script alive
    keep_alive()


if __name__ == "__main__":
    main()