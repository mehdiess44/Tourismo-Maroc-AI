"""Inspect JPEGs without touching the gallery. Run from the checkout with -m scripts.audit_images."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "vision-final"
WORK = ROOT / "workspace-data" / "vision-final"
DCT = np.cos(np.pi / 32 * np.arange(8)[:, None] * (np.arange(32) + 0.5))
DCT[0] /= np.sqrt(2)
CELL = (194, 153)


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def signature(bits):
    return f"{sum(int(b) << i for i, b in enumerate(bits.flat)):016x}"


def measure(path, item):
    digest = sha256(path.read_bytes()).hexdigest()
    item.update(sha256=digest, bytes=path.stat().st_size)
    with Image.open(path) as raw:
        if raw.format != "JPEG":
            raise ValueError("Expected JPEG")
        photo = ImageOps.exif_transpose(raw).convert("RGB")
    gray = photo.convert("L")
    # Bit order and resize match scripts.collect_gallery exactly.
    patch = np.asarray(gray.resize((9, 8)))
    dhash = signature(patch[:, :-1] > patch[:, 1:])
    coeff = DCT @ np.asarray(gray.resize((32, 32), Image.Resampling.LANCZOS)) @ DCT.T
    phash = signature(coeff > np.median(coeff))
    gray.thumbnail((512, 512))
    sample = np.asarray(gray, dtype=np.float32)
    if min(sample.shape) < 3:
        raise ValueError("Image too small")
    lap = (sample[1:-1, :-2] + sample[1:-1, 2:] + sample[:-2, 1:-1] +
           sample[2:, 1:-1] - 4 * sample[1:-1, 1:-1])
    item.update(width=photo.width, height=photo.height, aspect_ratio=round(photo.width / photo.height, 3),
                brightness=round(float(sample.mean()), 2), contrast=round(float(sample.std()), 2),
                laplacian_variance=round(float(lap.var()), 2), dhash=dhash, phash=phash)
    flags = item["flags"]
    if item["bytes"] > 5242880 or photo.width * photo.height > 16000000:
        flags.append("outside_api_limits")
    if min(photo.size) < 224:
        flags.append("low_resolution")
    if item["brightness"] < 35 or item["brightness"] > 225:
        flags.append("extreme_light")
    if item["contrast"] < 15:
        flags.append("low_contrast")
    if item["laplacian_variance"] < 30:
        flags.append("possibly_blurred")
    photo.thumbnail((CELL[0]-4, CELL[1]-34), Image.Resampling.LANCZOS)
    return photo


def similar(items):
    pairs = []
    for a, b in combinations(items, 2):
        if "phash" not in a or "phash" not in b:
            continue
        d, p = [(int(a[k], 16) ^ int(b[k], 16)).bit_count() for k in ("dhash", "phash")]
        same = a["sha256"] == b["sha256"]
        if same or d <= 5 or p <= 6:
            pairs.append(dict(ids=[a["id"], b["id"]], sha256_match=same, dhash_distance=d, phash_distance=p))
    return pairs


def sheets(directory, groups):
    directory.mkdir(parents=True, exist_ok=True)
    font = ImageFont.load_default(size=12)
    for label, cards in groups.items():
        cards.sort(key=lambda c: (c[0]["origin"], c[0]["number"]))
        for start in range(0, len(cards), 30):
            batch = cards[start:start+30]
            page = Image.new("RGB", (5*CELL[0], ((len(batch)+4)//5)*CELL[1]), "#fafafa")
            draw = ImageDraw.Draw(page)
            for i, (row, thumb) in enumerate(batch):
                x, y = (i % 5)*CELL[0], (i // 5)*CELL[1]
                page.paste(thumb, (x+(CELL[0]-thumb.width)//2, y+(CELL[1]-34-thumb.height)//2))
                tag = "H" if row["origin"] == "history" else "N"
                site = (urlsplit(row.get("source") or "").hostname or "").removeprefix("www.").split(".")[0]
                group = str(row.get("group") or "-")
                text = f'{tag}{row["number"]:03d} {label} {site[:8]} {group[:5]}'
                draw.text((x+3, y+119), text, "#005844", font=ImageFont.load_default(size=10))
                caption = row["id"]
                keep = len(caption)
                while draw.textlength(caption, font=font) > CELL[0]-6 and keep > 12:
                    keep -= 1
                    caption = row["id"][:keep-12] + ".." + row["id"][-10:]
                draw.text((x+3, y+134), caption, "black", font=font)
            file = directory / f"{label}-{start//30+1:03d}.jpg"
            page.save(file, quality=92)
            print(file.name, len(batch))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--new-only", action="store_true", help="Only render new sheets, still audit historical files")
    parser.add_argument("--label", action="append", help="Limit sheets to one or more classes")
    parser.add_argument("--downloaded", type=Path, default=DATA/"downloaded.json")
    args = parser.parse_args()
    DATA.mkdir(parents=True, exist_ok=True)
    index = DATA/"audit-index.json"
    numbers = read(index) if index.exists() else {}
    counts = Counter()
    for key, num in numbers.items():
        prefix = key.rsplit("/", 1)[0]
        counts[prefix] = max(counts[prefix], num)
    groups = defaultdict(list)
    items = []
    seen = set()
    for origin, manifest, directory in [
        ("history", ROOT/"data/lot-4/manifest.json", ROOT/"workspace-data/lot-4/images"),
        ("new", args.downloaded, WORK/"images")
    ]:
        for row in sorted(read(manifest), key=lambda r: r["id"]):
            label = row["label"] or "unknown"
            ident = row["id"]
            if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", key) for key in (ident, label)) or ident in seen:
                raise ValueError(f"Invalid or duplicate ID/label: {ident} {label}")
            seen.add(ident)
            prefix = f"{origin}/{label}"
            key = f"{prefix}/{ident}"
            if key not in numbers:
                counts[prefix] += 1
                numbers[key] = counts[prefix]
            item = dict(id=ident, label=row["label"], origin=origin, number=numbers[key], flags=[],
                        author=row.get("author"), group=row.get("group"), source=row.get("source"))
            items.append(item)
            try:
                thumb = measure(directory/(ident+".jpg"), item)
            except (OSError, ValueError, Image.DecompressionBombError) as exc:
                item["error"] = f"{type(exc).__name__}: {Path(str(exc)).name}"
                continue
            if row.get("sha256") and row["sha256"] != item["sha256"]:
                item["flags"].append("sha256_mismatch")
            if (origin == "new" or not args.new_only) and (not args.label or label in args.label):
                groups[label].append((item, thumb))
    save(index, numbers)
    errors = sum("error" in r or "sha256_mismatch" in r["flags"] for r in items)
    distributions = {}
    for label in sorted({r["label"] or "unknown" for r in items}):
        selected = [r for r in items if (r["label"] or "unknown") == label]
        distributions[label] = dict(
            hosts=Counter(urlsplit(r.get("source") or "").hostname or "-" for r in selected),
            authors=Counter(r.get("author") or "-" for r in selected),
            groups=Counter(r.get("group") or "-" for r in selected))
    save(DATA/"quality-report.json", dict(total=len(items), errors=errors, distributions=distributions,
         flags=Counter(f for r in items for f in r["flags"]), images=items))
    pairs = similar(items)
    save(DATA/"duplicate-report.json", dict(dhash_max=5, phash_max=6, pairs=pairs))
    sheets(WORK/"contact-sheets"/("new" if args.new_only else "all"), groups)
    print(f"{len(items)} images, {len(pairs)} candidate pairs, {errors} errors")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
