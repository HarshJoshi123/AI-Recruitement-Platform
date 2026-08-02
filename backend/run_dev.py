# run_dev.py — place this in your project root, alongside app/

import subprocess
import sys
import signal
from pathlib import Path

processes = []

BACKEND_DIR = Path(__file__).resolve().parent
VENV_PYTHON = BACKEND_DIR / "venv" / "Scripts" / "python.exe"
PYTHON = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable


def preflight():
    missing = []
    for module in ("uvicorn", "arq"):
        try:
            subprocess.run(
                [PYTHON, "-c", f"import {module}"],
                check=True,
                capture_output=True,
            )
        except subprocess.CalledProcessError:
            missing.append(module)

    if missing:
        print("Missing Python packages:", ", ".join(missing))
        if PYTHON != sys.executable:
            print(f"Using venv Python: {PYTHON}")
        else:
            print("No venv found. From backend/, run:")
            print("  python -m venv venv")
            print(r"  .\venv\Scripts\activate")
            print("  pip install -r requirements.txt")
        sys.exit(1)

    if PYTHON != sys.executable:
        print(f"Using venv Python: {PYTHON}")


def start_processes():
    api_process = subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "app.main:app", "--reload"],
        cwd=BACKEND_DIR,
    )
    processes.append(api_process)

    worker_process = subprocess.Popen(
        [PYTHON, "-m", "arq", "app.workers.tasks.WorkerSettings"],
        cwd=BACKEND_DIR,
    )
    processes.append(worker_process)

    print("Started API (uvicorn) and worker (arq). Press Ctrl+C to stop both.")


def stop_processes():
    for p in processes:
        p.terminate()
    for p in processes:
        p.wait()
    print("Stopped both processes.")


def ensure_docker_services():
    compose_file = BACKEND_DIR / "docker-compose.yml"
    if not compose_file.exists():
        return

    result = subprocess.run(
        ["docker", "compose", "ps", "--status", "running", "-q"],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print("Docker Compose not available. Start services manually:")
        print("  docker compose up -d")
        return

    running = [line for line in result.stdout.splitlines() if line.strip()]
    if len(running) < 2:
        print("Starting Postgres (pgvector) and Redis via Docker...")
        subprocess.run(["docker", "compose", "up", "-d"], cwd=BACKEND_DIR, check=True)


if __name__ == "__main__":
    preflight()
    ensure_docker_services()
    start_processes()
    try:
        for p in processes:
            p.wait()
    except KeyboardInterrupt:
        stop_processes()
        sys.exit(0)
