import argparse
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, build_opener

from scripts.compare_vision import digest, image, inspect, save
from tourismo.store import DATA, read_json


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def collect(manifest, directory, candidates):
    rows, _ = inspect(manifest)
    urls = {r["source"]: r.get("direct_url") for r in read_json(candidates)}
    directory.mkdir(parents=True, exist_ok=True)
    opener = build_opener(NoRedirect)
    signatures = []
    duplicates = []
    for row in rows:
        target = directory / (row["id"] + ".jpg")
        if not target.exists():
            url = row.get("direct_url") or urls.get(row["source"])
            if not url or urlsplit(url).scheme != "https" or urlsplit(url).hostname != "upload.wikimedia.org":
                raise ValueError(f"Fournir localement la photo autorisée {target}")
            if not row["license"].startswith(("https://creativecommons.org/licenses/by/",
                                              "https://creativecommons.org/licenses/by-sa/",
                                              "https://creativecommons.org/publicdomain/")):
                raise ValueError("Vérifier les droits avant import manuel.")
            with opener.open(url, timeout=30) as response:
                content = response.read(32 * 1024 * 1024 + 1)
            if len(content) > 32 * 1024 * 1024 or sha256(content).hexdigest() != row["sha256"]:
                raise ValueError(f"Taille ou empreinte invalide pour {target}")
            with target.open("xb") as stream:
                stream.write(content)
        pixels = image(directory, row).convert("L").resize((9, 8))
        signature = sum(int(pixels.getpixel((x, y)) > pixels.getpixel((x + 1, y))) << (8 * y + x)
                        for x in range(8) for y in range(8))
        for previous, value in signatures:
            if (value ^ signature).bit_count() <= 5:
                duplicates.append([previous, row["id"]])
        signatures.append((row["id"], signature))
    save(directory / "review.json", dict(manifest=digest(manifest), similar=duplicates))
    if duplicates:
        raise ValueError("Examiner les quasi-doublons avant le gel.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--candidates", type=Path, default=DATA / "lot-4/collection-candidates.json")
    options = parser.parse_args()
    collect(options.manifest, options.directory, options.candidates)
