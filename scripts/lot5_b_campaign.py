"""Run the frozen Lot 5 campaign on the pinned local CPU model, preserving evidence."""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

import psutil

from scripts.lot5_ollama_bridge import DIGEST, MODEL, OLLAMA

ROOT = Path(__file__).resolve().parents[1]


def stamp():
    return datetime.now(timezone.utc).isoformat()


def request(path, payload=None, timeout=30):
    body = None if payload is None else json.dumps(payload).encode("utf-8")
    req = Request(OLLAMA + path, data=body, headers={"Content-Type": "application/json"})
    with urlopen(req, timeout=timeout) as response:
        return json.load(response)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def process_tree(process):
    """Windows venv launchers may delegate Python to a child process."""
    try:
        parent = psutil.Process(process.pid)
        return [parent, *parent.children(recursive=True)]
    except psutil.NoSuchProcess:
        return []


def terminate_tree(process):
    members = process_tree(process)
    for member in reversed(members):
        try:
            member.terminate()
        except psutil.NoSuchProcess:
            pass
    psutil.wait_procs(members, timeout=10)


def verify_inputs(manifest):
    for item in (manifest["corpus"], manifest["answer_key"]):
        if digest(ROOT / item["path"]) != item["sha256"]:
            raise ValueError(f"Frozen bytes changed: {item['path']}")


def run(manifest_path, prefix, port):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    verify_inputs(manifest)
    paths = {"raw": Path(str(prefix) + ".jsonl"),
             "execution": Path(str(prefix) + "-execution.json"),
             "history_log": Path(str(prefix) + "-history.log"),
             "bridge_log": Path(str(prefix) + "-bridge.log")}
    if any(p.exists() for p in paths.values()):
        raise FileExistsError("Choose a new output prefix; existing results must be preserved.")
    if not prefix.parent.is_dir():
        raise FileNotFoundError(prefix.parent)
    tags = request("/api/tags")
    model = next((m for m in tags["models"] if m["name"] == MODEL and m["digest"] == DIGEST), None)
    if model is None:
        raise ValueError("Pinned Qwen2.5 model not available locally.")
    if manifest["engine"]["model_digest"] != DIGEST:
        raise ValueError("Manifest model does not match the bridge.")
    # The existing bridge has no inference options. Load its exact model on CPU first,
    # then continuously check the real runner used by its OpenAI-compatible requests.
    loaded = request("/api/generate", {"model": MODEL, "stream": False, "keep_alive": "30m",
                     "options": {"num_gpu": 0, "num_ctx": 4096}}, timeout=180)
    observed = request("/api/ps")
    active = next(m for m in observed["models"] if m["digest"] == DIGEST)
    if active.get("size_vram") != 0:
        raise ValueError("CPU execution not confirmed by Ollama size_vram=0.")
    context = active.get("context_length")
    if context != 4096:
        raise ValueError(f"Unexpected actual context length: {context}")

    command = [sys.executable, "-m", "scripts.history", manifest["corpus"]["path"],
               str(paths["raw"].relative_to(ROOT)), "--port", str(port)]
    bridge_command = [sys.executable, "-m", "scripts.lot5_ollama_bridge", "--port", str(port)]
    record = {"started_at_utc": stamp(), "role": "B", "official_model_run": True,
              "freeze_scope": "operational_freeze_by_B_not_approval_by_A",
              "git_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "git_content_reference": manifest["git_content_reference"],
              "git_status_before": subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT, text=True),
              "manifest": str(manifest_path.relative_to(ROOT)), "manifest_sha256": digest(manifest_path),
              "inputs": [manifest["corpus"], manifest["answer_key"]],
              "command_argv": command, "bridge_command_argv": bridge_command,
              "python": sys.version, "platform": platform.platform(),
              "ollama_version": request("/api/version"), "model": model,
              "cpu_preload": {"num_gpu": 0, "num_ctx": 4096, "keep_alive": "30m", "done": loaded.get("done")},
              "ollama_ps_before": observed, "errors": [], "cpu_samples": 0,
              "peak_observed_ollama_rss_bytes": 0, "peak_observed_system_used_bytes": 0}
    stop = threading.Event()
    cpu_error = threading.Event()
    bridge = history = None

    def monitor():
        while not stop.wait(2):
            try:
                models = request("/api/ps", timeout=5)["models"]
                current = next((m for m in models if m["digest"] == DIGEST), None)
                if current:
                    record["cpu_samples"] += 1
                    if current.get("size_vram") != 0:
                        cpu_error.set()
                        if history and history.poll() is None:
                            terminate_tree(history)
                rss = 0
                for proc in psutil.process_iter(["name", "memory_info"]):
                    try:
                        if "ollama" in (proc.info["name"] or "").lower() or (proc.info["name"] or "").lower() == "llama-server.exe":
                            rss += proc.info["memory_info"].rss
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        pass
                record["peak_observed_ollama_rss_bytes"] = max(record["peak_observed_ollama_rss_bytes"], rss)
                record["peak_observed_system_used_bytes"] = max(record["peak_observed_system_used_bytes"], psutil.virtual_memory().used)
            except Exception as exc:
                record["errors"].append("monitor: " + repr(exc))

    started = time.perf_counter()
    worker = threading.Thread(target=monitor, daemon=True)
    try:
        with paths["bridge_log"].open("x", encoding="utf-8") as bridge_log:
            bridge = subprocess.Popen(bridge_command, cwd=ROOT, stdout=bridge_log, stderr=subprocess.STDOUT,
                                      creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            deadline = time.monotonic() + 15
            while True:
                if bridge.poll() is not None:
                    raise RuntimeError("Bridge failed; inspect its preserved log (port may be occupied).")
                listeners = [c for member in process_tree(bridge)
                             for c in member.net_connections(kind="tcp")]
                if any(c.status == psutil.CONN_LISTEN and c.laddr.port == port for c in listeners):
                    break
                if time.monotonic() > deadline:
                    raise TimeoutError("Bridge did not start listening.")
                time.sleep(.2)
            print("Real Qwen campaign starting; no simulated responses.", flush=True)
            with paths["history_log"].open("x", encoding="utf-8") as history_log:
                history = subprocess.Popen(command, cwd=ROOT, stdout=history_log, stderr=subprocess.STDOUT,
                                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
                worker.start()
                record["history_exit_code"] = history.wait()
        if record["history_exit_code"] != 0:
            raise RuntimeError("scripts.history failed; preserve the partial JSONL and inspect history log.")
        if cpu_error.is_set():
            raise RuntimeError("CPU constraint violated; campaign interrupted.")
        rows = [json.loads(line) for line in paths["raw"].read_text(encoding="utf-8").splitlines()]
        expected = json.loads((ROOT / manifest["corpus"]["path"]).read_text(encoding="utf-8"))
        if [r["id"] for r in rows] != [q["id"] for q in expected["questions"]]:
            raise ValueError("Missing, repeated or reordered question IDs.")
        valid_ids = {p["id"] for p in expected["passages"]}
        if not all(len(r["retrieved"]) == 4 and set(r["retrieved"]) <= valid_ids and r["raw"].strip() for r in rows):
            raise ValueError("Malformed real responses or retrieved passages.")
        verify_inputs(manifest)
        record["completed"] = True
    except BaseException as exc:
        record["completed"] = False
        record["errors"].append(repr(exc))
        raise
    finally:
        if history and history.poll() is None:
            terminate_tree(history)
        stop.set()
        if worker.is_alive():
            worker.join(timeout=10)
        if bridge and bridge.poll() is None:
            terminate_tree(bridge)
        record["ended_at_utc"] = stamp()
        record["elapsed_seconds_including_bridge"] = round(time.perf_counter() - started, 3)
        record["ollama_ps_after"] = request("/api/ps")
        if paths["raw"].exists():
            record["raw_sha256"] = digest(paths["raw"])
            record["raw_lines"] = len(paths["raw"].read_text(encoding="utf-8").splitlines())
        with paths["execution"].open("x", encoding="utf-8", newline="\n") as out:
            json.dump(record, out, ensure_ascii=False, indent=2)
            out.write("\n")
    print(f"Completed {record['raw_lines']} real responses; metadata: {paths['execution']}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/lot-5/gel-operationnel-b.json"))
    parser.add_argument("--output-prefix", type=Path, default=Path("data/lot-5/lot5-brut-b-01"))
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    run((ROOT / args.manifest).resolve(), (ROOT / args.output_prefix).resolve(), args.port)
