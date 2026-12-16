"""Restore both photo sets offline. Never overwrite a different local photo."""
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile
import re

base = Path(__file__).resolve().parent
root = base.parents[1]
images = root / "workspace-data/vision-final/images"
images.mkdir(parents=True, exist_ok=True)
ids = set()
for line in (base / "SHA256SUMS").read_text("ascii").splitlines():
    expected, filename = line.split()
    path = base / filename
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Check Git LFS: {path}")
    with ZipFile(path) as archive:
        manifest = "manifest.json" if filename == "Meknes-Strict.zip" else "reserve.json"
        rows = archive.read(manifest)
        if rows != (root / "data/vision-final" / manifest).read_bytes():
            raise ValueError(manifest)
        for row in json.loads(rows):
            key = row["id"]
            if key in ids or not re.fullmatch("[a-z0-9_-]+", key):
                raise ValueError(key)
            ids.add(key)
            dst = images / (key + ".jpg")
            data = archive.read("images/" + dst.name)
            if sha256(data).hexdigest() != row["sha256"]:
                raise ValueError(key)
            if dst.exists():
                if dst.read_bytes() != data:
                    raise FileExistsError(dst)
            else:
                with dst.open("xb") as f:
                    f.write(data)
if len(ids) != 349:
    raise ValueError(len(ids))
print("349 verified JPEGs: 256 strict, 93 reserve")
