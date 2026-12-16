"""Vérifier les octets du seul modèle et de la galerie autorisés à la livraison."""
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "vision.onnx": (89117001, "583fd1110a514667812fee7d684952aaf82a99b959760c8d7dca7e0ab9839299"),
    "vision.json": (390058, "d7fa92bb991efed4f3f22325de02eabb7a49f65eb41531a2bf4438c6dacd1434"),
}


def verify(root=ROOT):
    report = {}
    for name, (size, digest) in EXPECTED.items():
        content = (root / "artifacts" / name).read_bytes()
        actual = sha256(content).hexdigest()
        if len(content) != size or actual != digest:
            raise ValueError(f"Artefact de livraison incorrect : {name} ({len(content)} octets, {actual})")
        report[name] = {"bytes": size, "sha256": actual}
    return report


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
