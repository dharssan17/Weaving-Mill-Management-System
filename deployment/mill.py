"""First-run setup and launcher for the single-laptop Windows package."""
import getpass
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time
from urllib.request import urlopen
import webbrowser

from pymongo import MongoClient

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
SECRET = BACKEND / ".env"
URL = "http://localhost:5000"
DATABASE = "mongodb://127.0.0.1:27017/weaving_mill_db"


def environment():
    env = dict(os.environ, MONGODB_URI=DATABASE, HOST="127.0.0.1", PORT="5000",
                FRONTEND_URL=URL, SERVE_FRONTEND="true", NODE_ENV="production",
                PYTHONUTF8="1")
    env.pop("JWT_SECRET", None)
    return env


def setup(db):
    if not SECRET.exists():
        with SECRET.open("x", encoding="utf-8") as settings:
            settings.write(f"MONGODB_URI={DATABASE}\nJWT_SECRET={secrets.token_hex(32)}\n")
    if db.users.find_one({"role": "admin"}, {"_id": 1}):
        print("An administrator already exists. Existing accounts are preserved.")
        return
    email = input("Administrator email: ").strip().lower()
    password = getpass.getpass("Choose an administrator password (12+ characters): ")
    if len(password) < 12 or len(password.encode()) > 72:
        raise ValueError("Use at least 12 characters and at most 72 UTF-8 bytes.")
    if password != getpass.getpass("Confirm password: "):
        raise ValueError("Passwords did not match.")
    subprocess.run(["node", "scripts/createAdmin.js"], cwd=BACKEND, env=environment(),
                   input=json.dumps({"email": email, "password": password}),
                   text=True, check=True)


def launch(db):
    if not SECRET.is_file() or not db.users.find_one({"role": "admin"}, {"_id": 1}):
        raise RuntimeError("Run Setup.cmd before starting the mill application.")
    processes = []
    try:
        for folder, command in [(BACKEND, ["node", "server.js"]),
                                (ROOT / "bot-backend", [sys.executable, "app.py"])]:
            processes.append(subprocess.Popen(command, cwd=folder, env=environment()))
        for attempt in range(60):
            if any(process.poll() is not None for process in processes):
                raise RuntimeError("A service stopped. Check if the app is already open.")
            try:
                for endpoint in ("5000/api/health", "5001/health"):
                    with urlopen("http://127.0.0.1:" + endpoint, timeout=1) as response:
                        response.read()
                break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError("The local services did not start in time.")
        webbrowser.open(URL)
        print("Keep this window open. Press Ctrl+C here to stop the app.")
        while all(process.poll() is None for process in processes):
            time.sleep(1)
        raise RuntimeError("A service stopped unexpectedly.")
    finally:
        for process in processes:
            if process.poll() is None:
                process.terminate()
            process.wait()


if __name__ == "__main__":
    try:
        with MongoClient(DATABASE, serverSelectionTimeoutMS=5000) as client:
            client.admin.command("ping")
            database = client.get_default_database()
            if sys.argv[1:] == ["setup"]:
                setup(database)
            else:
                launch(database)
    except KeyboardInterrupt:
        if sys.argv[1:] == ["setup"]:
            sys.exit("Setup cancelled.")
    except Exception as error:
        sys.exit(f"{error}\nCheck that MongoDB Community Server is running on port 27017.")
