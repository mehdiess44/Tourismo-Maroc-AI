"""Start isolated local Lot 7 services without changing reference data or config."""

import argparse
import json
import os
import secrets
import socket
import subprocess
import sys
import time
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/lot-7/recette-finale-b"))
    parser.add_argument("--container", default="tourismo-lot7-b-f8c92ff", help="A new dedicated recipe container name")
    parser.add_argument("--resume", action="store_true", help="Reuse only the dedicated recipe container after an interrupted startup")
    args = parser.parse_args()
    output = ROOT / args.output
    output.mkdir(parents=True, exist_ok=True)
    metadata = output / "services.json"
    if metadata.exists():
        raise SystemExit("Existing recipe metadata: choose a new output directory.")
    for port in ((18770, 18571) if args.resume else (18770, 18571, 18532)):
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", port))
    env = os.environ.copy()
    env["POSTGRES_PASSWORD"] = secrets.token_urlsafe(24)
    container = args.container
    if args.resume:
        details = json.loads(subprocess.check_output(["docker", "inspect", container], text=True))[0]
        if details["Config"]["Image"] != "postgis/postgis:17-3.5":
            raise SystemExit("Unexpected image for dedicated recipe container")
        env["POSTGRES_PASSWORD"] = next(v.split("=", 1)[1] for v in details["Config"]["Env"] if v.startswith("POSTGRES_PASSWORD="))
    else:
        subprocess.run(["docker", "run", "-d", "--name", container,
                    "-e", "POSTGRES_PASSWORD", "-e", "POSTGRES_USER=tourismo",
                    "-e", "POSTGRES_DB=tourismo", "-p", "127.0.0.1:18532:5432",
                        "postgis/postgis:17-3.5"], env=env, check=True)
    for _ in range(60):
        if subprocess.run(["docker", "exec", container, "pg_isready", "-h", "127.0.0.1", "-U", "tourismo"], capture_output=True).returncode == 0:
            break
        time.sleep(1)
    else:
        raise SystemExit("Isolated PostGIS failed to become ready.")
    env["TOURISMO_DATABASE_URL"] = f"postgresql://tourismo:{env['POSTGRES_PASSWORD']}@127.0.0.1:18532/tourismo"
    subprocess.run([sys.executable, "-m", "scripts.load_postgis"], cwd=ROOT, env=env, check=True)
    processes = []
    commands = [[sys.executable, "-m", "scripts.lot7_recette_server", "--port", "18770"],
                [sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.address=127.0.0.1",
                 "--server.port=18571", "--server.headless=true", "--browser.gatherUsageStats=false"]]
    env["TOURISMO_API_URL"] = "http://127.0.0.1:18770"
    for index, command in enumerate(commands):
        with (output / ("api.log" if index == 0 else "streamlit.log")).open("x", encoding="utf-8") as log:
            proc = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        processes.append({"pid": proc.pid, "command": command})
    for url in ("http://127.0.0.1:18770/health", "http://127.0.0.1:18571/_stcore/health"):
        for _ in range(60):
            try:
                with urlopen(url, timeout=2) as response:
                    if response.status == 200:
                        break
            except Exception:
                pass
            time.sleep(1)
        else:
            raise SystemExit(f"Service not ready: {url}")
    result = {"git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "container": container, "database_port": 18532, "database_isolated": True,
              "api_url": "http://127.0.0.1:18770", "react_url": "http://127.0.0.1:18770/",
              "streamlit_url": "http://127.0.0.1:18571", "processes": processes,
              "note": "Password randomly generated in process environment; never stored in recipe files."}
    metadata.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
