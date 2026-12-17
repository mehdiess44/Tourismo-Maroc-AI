"""Build a deterministic, offline photographic dataset from reviewed files only."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import shutil
from urllib.parse import unquote

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
PARTS = ("train", "validation", "test")


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def source_key(url):
    return unquote(url.split("?")[0]).replace("_", " ").split("://")[-1]


def signature(path):
    with Image.open(path) as photo:
        if photo.format != "JPEG":
            raise ValueError(f"JPEG requis : {path}")
        pix = ImageOps.exif_transpose(photo).convert("L").resize((9, 8))
        return sum(int(pix.getpixel((x, y)) > pix.getpixel((x+1, y))) << (8*y+x)
                   for y in range(8) for x in range(8))


def author_key(author):
    return re.sub(r"[\W_]", "", author.casefold())


def author_groups(rows):
    """Unite spelling variants and explicit series before assigning partitions."""
    parent = {}
    def head(k):
        while k != parent.setdefault(k, k):
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def join(a, b):
        a, b = sorted((head(a), head(b)))
        parent[b] = a

    for r in rows:
        author = "author-" + sha256(r["author"].casefold().strip().encode()).hexdigest()[:16]
        join(author, "series:" + r["group"])
        join(author, "name:" + author_key(r["author"]))
    return {r["group"]: head("series:" + r["group"]) for r in rows}


def consolidate(root, reviewed, labels):
    old = read(root / "data/lot-4/manifest.json")
    pilot = read(root / "data/pilot-manifest.json")
    seen = old + pilot
    normalized = author_groups(seen + reviewed)
    locked = {normalized[r["group"]] for r in seen}
    old_sources = {source_key(r["source"]) for r in seen}
    old_hashes = {r["sha256"] for r in seen}
    old_authors = {re.sub(r"\W", "", r["author"]).casefold() for r in seen}
    images = root / "workspace-data/vision-final/images"
    images.mkdir(exist_ok=True, parents=True)
    identifiers, hashes, sources, signs = set(), set(), set(), []
    rows, duplicates = [], []
    for historical, batch in [(True, old), (False, reviewed)]:
        for raw in sorted(batch, key=lambda row: row["id"]):
            r = raw.copy()
            r["group"] = normalized[r["group"]]
            name = r["id"]
            if not re.fullmatch("[a-z0-9][a-z0-9_-]*", name) or name in identifiers:
                raise ValueError(f"Identifiant invalide ou en double : {name}")
            identifiers.add(name)
            if (r["status"] not in {"approved", "approved_automatic"}
                    or r.get("kind", "monument") != "monument"
                    or r["label"] not in [*labels, None]
                    or not all(r.get(k) for k in ("author", "group", "source", "license", "sha256"))):
                raise ValueError(f"Entrée non approuvée ou incomplète : {name}")
            path = images / (name + ".jpg")
            src = root / "workspace-data/lot-4/images" / path.name if historical else path
            if digest(src) != r["sha256"]:
                raise ValueError(f"Empreinte incorrecte : {src}")
            sig = signature(src)
            source = source_key(r["source"])
            close = [key for key, value in signs if (sig ^ value).bit_count() <= 5]
            if not historical and (source in old_sources or r["sha256"] in old_hashes):
                duplicates.append(dict(id=name, reason="historical"))
                continue
            if close or source in sources or r["sha256"] in hashes:
                duplicates.append(dict(id=name, reason="source/sha256/dHash", close=close))
                continue
            signs.append((name, sig))
            hashes.add(r["sha256"])
            sources.add(source)
            if historical and r["label"] is None:
                continue
            if historical:
                if path.exists() and digest(path) != r["sha256"]:
                    raise ValueError(f"Conflit avec une image historique : {path}")
                if not path.exists():
                    shutil.copyfile(src, path)
            if re.sub(r"\W", "", r["author"]).casefold() in old_authors:
                locked.add(r["group"])
            r.update(status="approved", kind="monument", partition=None,
                     review_mode="historical" if historical else "automatic_demo")
            if historical:
                r.setdefault("title", unquote(r["source"].split("/")[-1]).replace("_"," "))
                r.setdefault("transformations","JPEG lot 4 inchangé")
            rows.append(r)
    return rows, locked, duplicates


def subset(groups, weights, low, high, target, minimum, rng):
    """Subset sum by group count and number of files. Never cut a series."""
    rng.shuffle(groups)
    states = {(0, 0): ()}
    for g in groups:
        for (count, total), chosen in list(states.items()):
            n = total + weights[g]
            if n <= high and (total < target or count < minimum):
                states.setdefault((count+1, n), chosen+(g,))
    return min((v for (k, n), v in states.items() if k >= minimum and low <= n <= high),
               key=lambda v: (abs(sum(weights[g] for g in v) - target), -len(v)), default=())


def attempt(by_label, locked, order, rng, initial=None):
    assigned, selected = dict(initial or {}), {}
    loss = 0
    for label in order:
        pool = by_label[label]
        unknown = label is None
        limit = 40 if unknown else 30
        if not unknown and (len(pool) < 20 or len({r["group"] for r in pool}) < 6):
            continue
        # Sample one image per group first. Extras stay in the provenance register.
        items = sorted(pool, key=lambda r: r["id"])
        rng.shuffle(items)
        buckets = defaultdict(list)
        for r in items:
            buckets[r["group"]].append(r)
        items = [r for k in range(max(map(len, buckets.values()), default=0))
                 for b in buckets.values() for r in b[k:k+1]][:limit]
        weights = Counter(r["group"] for r in items)
        free = [g for g in weights if g not in assigned]
        chosen = {g: assigned[g] for g in weights if g in assigned}
        if unknown and "train" in chosen.values():
            continue
        target = round(len(items) * (.5 if unknown else .2))
        for part in ("test", "validation"):
            mandatory = 2 if part == "test" and not unknown else 1
            have = [g for g, p in chosen.items() if p == part]
            need = max(0, mandatory - len(have))
            remain = target - sum(weights[g] for g in have)
            options = [g for g in free if part != "test" or g not in locked]
            picked = subset(options, weights, need, len(items), max(need, remain), need, rng)
            for g in picked:
                chosen[g] = part
                free.remove(g)
        for g in free:
            chosen[g] = "validation" if unknown else "train"
        if (set(chosen.values()) != set(PARTS[1:] if unknown else PARTS)
                or (not unknown and list(chosen.values()).count("test") < 2)):
            continue
        assigned.update(chosen)
        selected[label] = [dict(r, partition=chosen[r["group"]]) for r in items]
        loss += sum(abs(target - sum(weights[g] for g in weights if chosen[g] == p))
                    for p in PARTS[1:])
    return selected, loss


def split(rows, locked):
    by_label = defaultdict(list)
    for r in rows:
        by_label[r["label"]].append(r)
    rng = random.Random(20261216)
    best, score = {}, (False, 0, 0)
    order = sorted(k for k in by_label if k is not None)
    for _ in range(64):
        rng.shuffle(order)
        result, loss = attempt(by_label, locked, [None, *order], rng)
        rank = (None in result, len(result), -loss)
        if rank > score:
            best, score = result, rank
        if len(result) == len(order)+1 and not loss:
            break
    return best if None in best and len(best) > 1 else {}


def build(root=ROOT):
    out = root / "data/vision-final"
    labels = [r["id"] for r in read(root / "data/catalog.json") if r["kind"] == "monument"]
    rows, locked, duplicates = consolidate(root, read(out / "reviewed.json"), labels)
    baseline = out / "baseline-partitions.json"
    if baseline.exists():
        fixed = read(baseline)
        selected = defaultdict(list)
        assigned = {}
        extra = defaultdict(list)
        for r in rows:
            if r["id"] in fixed:
                part = fixed[r["id"]]
                if assigned.setdefault(r["group"], part) != part:
                    raise ValueError("Conflicting baseline groups")
                selected[r["label"]].append(dict(r, partition=part))
            if r.get("entrance_detail"):
                locked.add(r["group"])
            extra[r["label"]].append(r)
        if sum(map(len, selected.values())) != len(fixed):
            raise ValueError("Missing baseline rows")
        labels_to_add = sorted(k for k in extra if k and k not in selected)
        added, _ = attempt(extra, locked, labels_to_add, random.Random(20261216), assigned)
        selected.update(added)
    else:
        selected = split(rows, locked)
    strict = sorted((r for group in selected.values() for r in group), key=lambda r: r["id"])
    ids = {r["id"] for r in strict}
    experimental = [r for r in rows if r["label"] not in selected and r["label"] is not None]
    reserve = [r for r in rows if r["id"] not in ids and (r["label"] in selected or r["label"] is None)]

    def save(name, obj):
        (out / name).write_bytes((json.dumps(obj, ensure_ascii=False, indent=2)+"\n").encode())

    def tabulate(name, data, keys):
        with (out / name).open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, keys, extrasaction="ignore")
            writer.writeheader()
            for r in data:
                writer.writerow({k: "'"+v if isinstance(v, str) and v.startswith(("=", "+", "-", "@")) else v
                                 for k, v in r.items()})

    save("manifest.json", strict)
    save("experimental-manifest.json", experimental)
    save("reserve.json", reserve)
    save("split-duplicates.json", duplicates)
    (out / "manifest.sha256").write_bytes((digest(out / "manifest.json")+"  manifest.json\n").encode())
    report = []
    for label in [*labels, None]:
        pool = [r for r in rows if r["label"] == label]
        groups = len({r["group"] for r in pool})
        eligible = len({r["group"] for r in pool} - locked)
        sub = selected.get(label, [])
        counts = Counter(r["partition"] for r in sub)
        report.append(dict(label=label or "unknown", images=len(pool), groups=groups,
                           missing_images=max(0, (20 if label else 40)-len(pool)),
                           missing_groups=max(0, (6 if label else 2)-groups),
                           missing_test_groups=max(0, (2 if label else 1)-eligible),
                           strict=len(sub), **{p: counts[p] for p in PARTS}))
    save("split-report.json", report)
    save("missing-data.json", [r for r in report if not r["strict"] or r["missing_images"]])
    tabulate("class-decisions.csv", report, list(report[0]))
    tabulate("attribution.csv", rows, ["id", "label", "title","author", "license", "source","transformations", "review_mode", "sha256"])
    return report


if __name__ == "__main__":
    print(json.dumps(build(), indent=2))
