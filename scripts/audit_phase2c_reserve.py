"""Audit the approved reserve pool before adding any images to training."""
import argparse
from collections import Counter
from pathlib import Path
import re
from urllib.parse import unquote

from scripts.audit_dataset import DATA, WORK, measure, read, save, sheets, similar

ROOT = WORK.parent / "phase2c"
IMAGES = WORK / "images"


def source_key(url):
    return unquote(url).replace("_", " ").rstrip("/").casefold()


def author_key(row):
    return re.sub(r"\W+", "", row["author"].casefold())


def run(review=None):
    out = ROOT / "reserve"
    out.mkdir(parents=True, exist_ok=True)
    strict = read(DATA / "manifest.json")
    group_partition = {r["group"]: r["partition"] for r in strict}
    protected = [r for r in strict if r["partition"] != "train"]
    protected_authors = {author_key(r) for r in protected}
    strict_urls = {source_key(r["source"]) for r in strict}
    candidates = [r for r in read(DATA / "reserve.json") if r["label"] and
                  group_partition.get(r["group"], "train") == "train"]
    if len(candidates) != 44:
        raise ValueError("La réserve ne correspond pas aux 44 entrées autorisées.")
    metadata, pictures = {}, {}
    for i, row in enumerate(strict + candidates):
        item = dict(row, origin="reserve" if i >= len(strict) else "strict", number=i+1, flags=[])
        pictures[row["id"]] = measure(IMAGES / (row["id"] + ".jpg"), item)
        if item["sha256"] != row["sha256"]:
            raise ValueError(row["id"])
        metadata[row["id"]] = item
    candidate_ids = {r["id"] for r in candidates}
    pairs = [p for p in similar(list(metadata.values())) if candidate_ids.intersection(p["ids"])]
    confirmed = {} if review is None else read(review)
    if not set(confirmed) <= candidate_ids:
        raise ValueError("Identifiants de revue inconnus.")
    decisions, additions = [], []
    cards = {}
    strict_ids = {r["id"] for r in strict}
    for row in candidates:
        key = row["id"]
        item = metadata[key]
        reason = None
        if row["status"] != "approved" or not re.fullmatch(
            r"https://creativecommons\.org/(?:licenses/by(?:-sa)?/[^?#]+|publicdomain/zero/[^?#]+)", row["license"]
        ):
            reason = "Licence ou statut à vérifier"
        elif not row["author"] or author_key(row) in protected_authors or source_key(row["source"]) in strict_urls:
            reason = "Source déjà utilisée ou auteur en partition protégée"
        elif {"low_resolution", "outside_api_limits", "low_contrast", "possibly_blurred"}.intersection(item["flags"]):
            reason = "Qualité insuffisante selon les contrôles d’image"
        elif any(key in p["ids"] and (strict_ids | {r["id"] for r in additions}).intersection(p["ids"])
                 for p in pairs):
            reason = "Doublon perceptuel potentiel"
        elif confirmed.get(key) is True:
            additions.append(dict(row, partition="train"))
            reason = "Admise après contrôle visuel"
        elif key in confirmed:
            reason = str(confirmed[key])
        else:
            reason = "Revue visuelle en attente"
        decisions.append(dict(id=key, label=row["label"], group=row["group"], number=item["number"],
                              sha256=row["sha256"], source=row["source"], author=row["author"],
                              license=row["license"], flags=item["flags"], reason=reason,
                              admitted=bool(additions and additions[-1]["id"] == key)))
        cards.setdefault(row["label"], []).append((item, pictures[key]))
    sheets(out / "planches", cards)
    save(out / "decisions.json", decisions)
    save(out / "duplicates.json", pairs)
    if review:
        save(out / "manifest.json", strict + additions)
    print(dict(candidates=len(candidates), admitted=len(additions),
               classes=Counter(row["label"] for row in additions), reasons=Counter(d["reason"] for d in decisions)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--review", type=Path)
    run(parser.parse_args().review)
