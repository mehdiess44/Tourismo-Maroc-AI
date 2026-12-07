"""Recette isolée de l'image livrée; conserve volumes et preuves, jamais de secret dans le rapport."""
import argparse
import base64
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import time

import psycopg
from psycopg import sql
from psycopg.conninfo import make_conninfo
import requests

from scripts.measure_requests import send_one
from scripts.verify_delivery import verify
from tourismo.store import ROOT


def command(*args, binary=False):
    result = subprocess.run(args, check=True, capture_output=True, text=not binary)
    return result.stdout


def wait(url, seconds=90):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            r = requests.get(url, timeout=5)
            if r.status_code == 200:
                return r.json()
        except requests.RequestException:
            pass
        time.sleep(.3)
    raise RuntimeError(f"Service indisponible : {url}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', required=True, help='ID sha256 local ou digest immuable')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--project', default='tourismo-finalisation-20261206')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    out = args.output
    report = {'started_utc': datetime.now(timezone.utc).isoformat(), 'actor': 'Codex',
              'git_sha': command('git', 'rev-parse', 'HEAD').strip(), 'artifacts': verify(),
              'image': args.image, 'project': args.project, 'checks': {}}
    secret_dir = ROOT / 'tmp' / args.project
    secret_dir.mkdir(parents=True, exist_ok=False)
    password, reader_password = secrets.token_hex(24), secrets.token_hex(24)
    (secret_dir / 'db_password').write_text(password, encoding='utf-8')
    reader_connection = make_conninfo(host="db", port=5432, dbname="tourismo",
                                      user="tourismo_reader", password=reader_password)
    (secret_dir / 'api_url').write_text(reader_connection, encoding='utf-8')
    os.environ.update(TOURISMO_IMAGE=args.image, TOURISMO_DB_PASSWORD_FILE=str(secret_dir/'db_password'),
                      TOURISMO_API_DATABASE_URL_FILE=str(secret_dir/'api_url'), TOURISMO_DB_PORT='15496',
                      TOURISMO_APP_PORT='18960')
    compose = ['docker', 'compose', '-f', 'compose.delivery.yaml', '-p', args.project]
    def dc(*parts):
        return command(*compose, *parts)
    def local_dsn(database, user="tourismo", credential=password):
        return make_conninfo(host="127.0.0.1", port=15496, dbname=database,
                             user=user, password=credential)

    def snapshot(database):
        with psycopg.connect(local_dsn(database)) as conn:
            docs = conn.execute('SELECT document FROM entities ORDER BY position').fetchall()
            points = conn.execute('SELECT id, ST_X(location), ST_Y(location), ST_SRID(location) FROM entities WHERE location IS NOT NULL ORDER BY id').fetchall()
            versions = conn.execute('SELECT version(), postgis_full_version()').fetchone()
        return {'documents': [x[0] for x in docs], 'points': points, 'versions': versions}
    try:
        dc('up', '-d', 'db')
        db = dc('ps', '-q', 'db').strip()
        for _ in range(90):
            if subprocess.run(['docker', 'exec', db, 'pg_isready', '-h', '127.0.0.1', '-U', 'tourismo'], capture_output=True).returncode == 0:
                break
            time.sleep(1)
        os.environ['TOURISMO_DATABASE_URL'] = local_dsn('tourismo')
        command(os.sys.executable, '-m', 'scripts.load_postgis')
        with psycopg.connect(os.environ['TOURISMO_DATABASE_URL']) as conn:
            conn.execute(sql.SQL('CREATE ROLE tourismo_reader LOGIN PASSWORD {}').format(sql.Literal(reader_password)))
            conn.execute('GRANT CONNECT ON DATABASE tourismo TO tourismo_reader')
            conn.execute('GRANT USAGE ON SCHEMA public TO tourismo_reader')
            conn.execute('GRANT SELECT ON entities TO tourismo_reader')
        os.environ.pop('TOURISMO_DATABASE_URL')
        before = snapshot('tourismo')
        catalog = json.loads((ROOT/'data/catalog.json').read_text(encoding='utf-8'))
        network = json.loads((ROOT/'data/network.json').read_text(encoding='utf-8'))
        assert before['documents'] == catalog
        assert len(before['points']) == 8
        for identifier, lon, lat, srid in before['points']:
            assert [lat, lon] == network['places'][identifier]['position'] and srid == 4326
        report['checks']['sql'] = before
        command('docker', 'exec', db, 'pg_dump', '-U', 'tourismo', '-d', 'tourismo', '-Fc', '-f', '/tmp/delivery.dump')
        command('docker', 'cp', db+':/tmp/delivery.dump', str(out/'delivery.dump'))
        report['dump_sha256'] = sha256((out/'delivery.dump').read_bytes()).hexdigest()
        command('docker', 'exec', db, 'createdb', '-U', 'tourismo', '-T', 'template0', 'tourismo_restore')
        command('docker', 'exec', db, 'pg_restore', '--exit-on-error', '--single-transaction', '--no-owner', '--no-privileges', '-U', 'tourismo', '-d', 'tourismo_restore', '/tmp/delivery.dump')
        restored = snapshot('tourismo_restore')
        assert restored == before
        report['checks']['restoration_separate_database'] = restored
        with psycopg.connect(local_dsn('tourismo', 'tourismo_reader', reader_password)) as conn:
            assert conn.execute('SELECT count(*) FROM entities').fetchone()[0] == 12
            try:
                conn.execute('UPDATE entities SET position=position WHERE false')
            except psycopg.errors.InsufficientPrivilege:
                report['checks']['reader_write_denied'] = True
            else:
                raise AssertionError('Reader unexpectedly permits writes')
        started = time.perf_counter()
        dc('up', '-d', 'app')
        report['health'] = wait('http://127.0.0.1:18960/health')
        report['startup_to_health_seconds'] = round(time.perf_counter()-started, 3)
        app = dc('ps', '-q', 'app').strip()
        report['container_image'] = command('docker', 'inspect', '--format', '{{.Image}}', app).strip()
        report['inside_artifacts'] = json.loads(command('docker', 'exec', app, 'python', '-m', 'scripts.verify_delivery'))
        (out/'openapi.json').write_text(requests.get('http://127.0.0.1:18960/openapi.json', timeout=10).text, encoding='utf-8')
        assert requests.get('http://127.0.0.1:18960/catalog', timeout=10).json() == catalog
        image = (ROOT/'workspace-data/lot-4/images/commons-152724069.jpg').read_bytes()
        report['first'] = send_one(18960, image)
        report['invalid'] = send_one(18960, b'invalid', 'invalid.txt')
        report['recovery'] = send_one(18960, image)
        assert [report[x]['status_code'] for x in ('first', 'invalid', 'recovery')] == [200,422,200]
        assert report['first']['body']['candidates'][0]['id'] == 'bab-mansour'
        report['warm'] = [send_one(18960, image) for _ in range(20)]
        assert all(x['status_code'] == 200 and x['body']['candidates'] for x in report['warm'])
        elapsed = sorted(x['elapsed_seconds'] for x in report['warm'])
        proc = command('docker', 'exec', app, 'cat', '/proc/1/status')
        (out/'backend-proc-status.txt').write_text(proc, encoding='utf-8')
        peak_kib = int(next(x for x in proc.splitlines() if x.startswith('VmHWM:')).split()[1])
        report['performance'] = {'warm_successes':20, 'p95_seconds':elapsed[18], 'max_seconds':elapsed[-1],
                                 'backend_peak_mib':peak_kib/1024, 'method':'Linux /proc/1/status VmHWM, kB (KiB) / 1024; durée de vie du worker; hors PostGIS et autres conteneurs',
                                 'limits':'RSS Linux approximative; réveil distant non mesuré; série séquentielle, un worker CPU'}
        assert elapsed[-1] < 30 and peak_kib/1024 <= 400
        witnesses = json.loads((ROOT/'data/lot-6/recette-http-a.json').read_text(encoding='utf-8'))
        # Les témoins navigateur et le validateur indépendant sont rejoués séparément.
        report['witness_fixture_type'] = type(witnesses).__name__
        dc('stop', 'db')
        started = time.perf_counter()
        offline = requests.get('http://127.0.0.1:18960/health', timeout=10)
        report['database_offline'] = {'status': offline.status_code, 'body':offline.json(), 'seconds':time.perf_counter()-started}
        assert offline.status_code == 503
        dc('start', 'db')
        report['database_recovered'] = wait('http://127.0.0.1:18960/health')
        dc('restart', 'app')
        wait('http://127.0.0.1:18960/health')
        assert requests.get('http://127.0.0.1:18960/catalog', timeout=10).json() == catalog
        assert snapshot('tourismo') == before
        report['checks']['persistence_after_restart'] = True
        report['checks']['after_restart_photo'] = send_one(18960, image)
        empty = secret_dir/'empty-artifacts'
        empty.mkdir()
        missing = args.project+'-missing-model'
        command('docker', 'run', '-d', '--name', missing, '--network', args.project+'_default',
                '-p', '127.0.0.1:18961:8000', '--mount', f'type=bind,source={empty},target=/app/artifacts',
                '--mount', f'type=bind,source={secret_dir/"api_url"},target=/run/dsn,readonly',
                '-e', 'TOURISMO_DATABASE_URL_FILE=/run/dsn', '-e', 'TOURISMO_REQUIRE_DATABASE=1', args.image)
        try:
            report['missing_model_health'] = wait('http://127.0.0.1:18961/health')
            assert not report['missing_model_health']['vision_configured']
            assert len(requests.get('http://127.0.0.1:18961/catalog', timeout=10).json()) == 12
            report['missing_model_photo'] = send_one(18961, image)
            assert report['missing_model_photo']['body']['status'] == 'unavailable'
            for name in ('vision.onnx','vision.json'):
                shutil.copyfile(ROOT/'artifacts'/name, empty/name)
            report['model_recovered_same_worker'] = send_one(18961, image)
            assert report['model_recovered_same_worker']['body']['candidates'][0]['id'] == 'bab-mansour'
        finally:
            command('docker', 'stop', missing)
            command('docker', 'rm', missing)
        raw_log = command('docker', 'logs', app, binary=True)
        # Uvicorn écrit aussi sur stderr : capturer les deux flux.
        logs = subprocess.run(['docker','logs',app], capture_output=True)
        raw_log = logs.stdout + logs.stderr
        (out/'image-worker.log').write_bytes(raw_log)
        after_dump = command('docker','exec',db,'pg_dump','-U','tourismo','-d','tourismo','--data-only','--inserts',binary=True)
        markers = [image, base64.b64encode(image), image.hex().encode()]
        report['privacy'] = {'no_photo_markers_in_logs':all(x not in raw_log for x in markers),
                              'no_photo_markers_in_dump':all(x not in after_dump for x in markers),
                              'database_unchanged':snapshot('tourismo')==before,
                              'tmp_files':command('docker','exec',app,'find','/tmp','-type','f').splitlines(),
                              'limits':'Journaux accessibles du conteneur et dump SQL; journaux hébergeur à vérifier.'}
        assert all(report['privacy'][x] for x in ('no_photo_markers_in_logs','no_photo_markers_in_dump','database_unchanged'))
        assert not report['privacy']['tmp_files']
        report['status'] = 'passed'
    except Exception as exc:
        report['status'] = 'failed'
        report['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        report['completed_utc'] = datetime.now(timezone.utc).isoformat()
        (out/'recipe.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        print(json.dumps({'status':report['status'], 'output':str(out)}, ensure_ascii=False))


if __name__ == '__main__':
    main()
