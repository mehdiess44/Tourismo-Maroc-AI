"""Recette locale B : HTTP réel, CPU et absence de conservation des photos."""

import argparse
import base64
import hashlib
import json
import os
import platform
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import onnxruntime
import psutil
import psycopg

from scripts.measure_requests import measure_warm, send_one

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/lot-8"
PORT = 18881
PHOTO_ID = "commons-152724069"  # validation, autorisée, connue
UNKNOWN_ID = "commons-49023822"  # test, hors galerie
ABSTAINED_KNOWN_ID = "commons-185744639"  # test, bab-mansour sous le seuil


def sha(data):
    return hashlib.sha256(data).hexdigest()


def get(path):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}{path}", timeout=15) as response:
        return response.status, json.load(response)


def photo(identifier, partition, manifest):
    row, = [r for r in manifest if r["id"] == identifier]
    assert row["partition"] == partition and row["status"] == "approved"
    data = (ROOT / f"workspace-data/lot-4/images/{identifier}.jpg").read_bytes()
    assert sha(data) == row["sha256"]
    return data, row


def database_url(container, database):
    binding = subprocess.check_output(["docker", "port", container, "5432/tcp"], text=True).strip()
    host, port = binding.rsplit(":", 1)
    if host != "127.0.0.1" or not port.isdecimal():
        raise ValueError("La recette attend un unique port PostgreSQL sur 127.0.0.1.")
    value = subprocess.run(["docker", "exec", container, "printenv", "POSTGRES_PASSWORD"], capture_output=True, text=True)
    if value.returncode == 0:
        password_from_container = value.stdout.rstrip("\r\n")
    else:
        secret_file_path = subprocess.check_output(
            ["docker", "exec", container, "printenv", "POSTGRES_PASSWORD_FILE"], text=True
        ).strip()
        password_from_container = subprocess.check_output(
            ["docker", "exec", container, "cat", secret_file_path], text=True
        ).strip()
    destination = f"{binding}/{urllib.parse.quote(database, safe='')}"
    connection_info = psycopg.conninfo.make_conninfo(host=host, port=port, dbname=database,
                                                     user="tourismo", password=password_from_container)
    return connection_info, destination


def db_snapshot(url, container, database):
    with psycopg.connect(url) as connection:
        tables = connection.execute(
            "SELECT table_schema, table_name FROM information_schema.tables "
            "WHERE table_schema NOT IN ('pg_catalog','information_schema','tiger','tiger_data','topology') "
            "AND table_type='BASE TABLE' ORDER BY 1,2"
        ).fetchall()
        entities = connection.execute("SELECT count(*) FROM entities").fetchone()[0]
        size = connection.execute("SELECT pg_database_size(current_database())").fetchone()[0]
    dump = subprocess.check_output(["docker", "exec", container, "pg_dump", "-U", "tourismo",
                                    "-d", database, "--data-only", "--inserts"])
    return {"tables": tables, "entities": entities, "size_bytes": size, "data_dump_sha256": sha(dump)}, dump


def listing(path):
    return sorted(str(p.relative_to(path)) for p in path.rglob("*") if p.is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container", default="tourismo-lot8-b-db-1")
    parser.add_argument("--database", default="tourismo")
    parser.add_argument("--output-dir", type=Path, default=OUT)
    parser.add_argument("--member", choices=["a", "b", "codex"], default="b")
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    output = args.output_dir / f"recette-{args.member}-mesures-brutes.json"
    if output.exists():
        raise FileExistsError(output)
    manifest = json.loads((ROOT / "data/lot-4/manifest.json").read_text(encoding="utf-8"))
    image, known = photo(PHOTO_ID, "validation", manifest)
    unknown_image, unknown = photo(UNKNOWN_ID, "test", manifest)
    abstained_image, abstained_known = photo(ABSTAINED_KNOWN_ID, "test", manifest)
    model = ROOT / "artifacts/vision.onnx"
    config = ROOT / "artifacts/vision.json"
    cfg = json.loads(config.read_text(encoding="utf-8"))
    assert cfg["method"] == "clip" and cfg["thresholds"] == {"monument": 0.8774516582489014}
    session = onnxruntime.InferenceSession(str(model), providers=["CPUExecutionProvider"])
    providers = session.get_providers()
    assert providers == ["CPUExecutionProvider"]
    del session
    with socket.socket() as probe:
        assert probe.connect_ex(("127.0.0.1", PORT)) != 0, "port occupied"

    url, destination = database_url(args.container, args.database)
    before_db, before_dump = db_snapshot(url, args.container, args.database)
    report = {
        "started_utc": datetime.now(timezone.utc).isoformat(),
        "git_sha": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "system": platform.platform(), "processor": platform.processor(),
        "cpu_logical": psutil.cpu_count(logical=True), "cpu_physical": psutil.cpu_count(logical=False),
        "ram_mib": round(psutil.virtual_memory().total / 1048576, 1),
        "python": sys.version.split()[0], "onnxruntime": onnxruntime.__version__,
        "psutil": psutil.__version__, "providers": providers,
        "model_sha256": sha(model.read_bytes()), "config_sha256": sha(config.read_bytes()),
        "manifest_sha256": sha((ROOT / "data/lot-4/manifest.json").read_bytes()),
        "thresholds": cfg["thresholds"], "known_id": PHOTO_ID, "known_sha256": known["sha256"],
        "unknown_id": UNKNOWN_ID, "unknown_sha256": unknown["sha256"],
        "abstained_known_id": ABSTAINED_KNOWN_ID,
        "abstained_known_sha256": abstained_known["sha256"],
        "port": PORT, "worker_count": 1, "database": destination,
        "database_before": before_db,
    }
    with tempfile.TemporaryDirectory(prefix="tourismo-lot8-b-") as temp:
        tmp = Path(temp)
        env = os.environ.copy()
        env.update(TMP=str(tmp), TEMP=str(tmp), TMPDIR=str(tmp), TOURISMO_DATABASE_URL=url)
        report["temp_before"] = listing(tmp)
        log_path = args.output_dir / f"recette-{args.member}-worker.log"
        worker = (
            "import os; from tourismo.api import app; from tourismo.vision import load_model; import uvicorn; "
            "app.add_api_route('/lot8-worker',lambda:{'pid':os.getpid(),'providers':load_model()[1].get_providers()}); "
            f"uvicorn.run(app,host='127.0.0.1',port={PORT},workers=1,access_log=False)"
        )
        with log_path.open("x", encoding="utf-8") as log:
            started = time.perf_counter()
            process = subprocess.Popen([sys.executable, "-c", worker], cwd=ROOT, env=env,
                                       stdout=log, stderr=subprocess.STDOUT)
            report["worker_pid"] = process.pid
            try:
                deadline = time.monotonic() + 90
                while time.monotonic() < deadline and process.poll() is None:
                    try:
                        status, health = get("/health")
                        if status == 200 and health["vision_configured"]:
                            break
                    except (OSError, ValueError):
                        pass
                    time.sleep(.1)
                else:
                    raise RuntimeError("worker failed to become healthy")
                report["startup_to_health_seconds"] = round(time.perf_counter() - started, 3)
                report["health"] = health
                report["temp_after_start"] = listing(tmp)
                first = send_one(PORT, image, PHOTO_ID + ".jpg")
                report["first_recognition"] = first
                report["temp_after_first_valid"] = listing(tmp)
                status, worker_info = get("/lot8-worker")
                assert status == 200 and worker_info["providers"] == providers and psutil.pid_exists(worker_info["pid"])
                report["worker_info"] = worker_info
                invalid = send_one(PORT, b"lot8-invalid-file-no-image", "invalid.txt")
                report["invalid_recognition"] = invalid
                report["temp_after_invalid"] = listing(tmp)
                second = send_one(PORT, image, PHOTO_ID + ".jpg")
                report["second_valid_recognition"] = second
                report["temp_after_second_valid"] = listing(tmp)
                unknown_result = send_one(PORT, unknown_image, UNKNOWN_ID + ".jpg")
                report["unknown_recognition"] = unknown_result
                report["abstained_known_recognition"] = send_one(
                    PORT, abstained_image, ABSTAINED_KNOWN_ID + ".jpg")
                status, found = get("/catalog?q=Bab%20Mansour&kind=monument")
                report["manual_search"] = {"status_code": status, "ids": [x["id"] for x in found]}
                status, entity = get("/entities/bab-mansour")
                report["manual_correction"] = {"status_code": status, "id": entity["id"]}
                report["warm"] = measure_warm(PORT, image, PHOTO_ID + ".jpg", worker_info["pid"])
                report["temp_after_warm"] = listing(tmp)
                report["worker_rss_mib"] = round(psutil.Process(worker_info["pid"]).memory_info().rss / 1048576, 1)
            finally:
                if process.poll() is None:
                    children = psutil.Process(process.pid).children(recursive=True)
                    for child in reversed(children):
                        child.terminate()
                    process.terminate()
                    try:
                        process.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        process.kill()
                        process.wait()
                    psutil.wait_procs(children, timeout=5)
        report["temp_after_worker"] = listing(tmp)
        log_bytes = log_path.read_bytes()
        after_db, after_dump = db_snapshot(url, args.container, args.database)
        report["database_after"] = after_db
        markers = {"known_raw": image, "known_base64": base64.b64encode(image),
                   "known_hex": image.hex().encode(), "unknown_raw": unknown_image,
                   "unknown_base64": base64.b64encode(unknown_image), "unknown_hex": unknown_image.hex().encode(),
                   "abstained_raw": abstained_image, "abstained_base64": base64.b64encode(abstained_image),
                   "abstained_hex": abstained_image.hex().encode()}
        report["privacy_scan"] = {
            "worker_log_sha256": sha(log_bytes), "worker_log_bytes": len(log_bytes),
            "photo_markers_in_worker_log": [name for name, value in markers.items() if value in log_bytes],
            "photo_markers_in_database_dump_after": [name for name, value in markers.items() if value in after_dump],
            "database_dump_unchanged": before_dump == after_dump,
            "temp_empty_after_each": all(not report[key] for key in
                ("temp_after_first_valid", "temp_after_invalid", "temp_after_second_valid", "temp_after_warm", "temp_after_worker")),
        }
    report["completed_utc"] = datetime.now(timezone.utc).isoformat()
    with output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
    print(output)
    warm, privacy = report["warm"], report["privacy_scan"]
    if not (warm["biz_successes"] == 20 and warm["max_seconds"] < 30
            and warm["fastapi_peak_working_set_mib"] is not None and warm["fastapi_peak_working_set_mib"] <= 400
            and [report[key]["status_code"] for key in ("first_recognition", "invalid_recognition", "second_valid_recognition")] == [200, 422, 200]
            and privacy["database_dump_unchanged"] and privacy["temp_empty_after_each"]
            and not privacy["photo_markers_in_worker_log"] and not privacy["photo_markers_in_database_dump_after"]):
        raise SystemExit("Un critère de recette a échoué. Voir le relevé brut.")


if __name__ == "__main__":
    main()
