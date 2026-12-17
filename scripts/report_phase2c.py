"""Render compact experiment tables, graphics and the V2 diagnostic board."""
import csv
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from scripts.audit_phase2c_reserve import DATA, IMAGES, ROOT, read, save


LABELS = {
    "agdal": "Bassin Agdal", "bab-el-khemis": "Bab El Khemis", "bab-mansour": "Bab Mansour",
    "bou-inania": "Bou Inania", "dar-jamai": "Dar Jamaï", "heri-es-souani": "Héri es-Souani",
    "moulay-ismail": "Moulay Ismaïl", "qara": "Habs Qara",
}
EXPERIMENTS = {"v2": "V2", "reserve": "V3 · Réserve", "group": "V3 · Groupes",
               "prototypes": "V3 · Prototypes", "multi_view": "V3 · Deux cadrages"}


def diagnostic(input_csv, dest):
    import matplotlib
    from scripts.diagnose_clip_validation import baseline_vectors
    from tourismo.store import ARTIFACTS, ROOT as REPO
    from tourismo.vision_fusion import fuse

    face = Path(matplotlib.get_data_path()) / "fonts/ttf/DejaVuSans.ttf"
    font = lambda size: ImageFont.truetype(str(face), size)
    with input_csv.open(encoding="utf-8-sig", newline="") as stream:
        rows = [r for r in csv.DictReader(stream, delimiter=";")
                if r["Réel"] != "inconnu" and r["Décision V2"] == "-"]
    rows.sort(key=lambda r: (r["Réel"] == r["Top1 V2"], r["Réel"]))
    canvas = Image.new("RGB", (1140, 75 + 179 * ((len(rows) + 3) // 4)), "#f2f3ee")
    draw = ImageDraw.Draw(canvas)
    draw.text((16, 14), "Meknès  /  19 abstentions de V2 en validation", fill="#18372f",
              font=font(27))
    for i, row in enumerate(rows):
        left, top = 16 + i % 4 * 282, 67 + i // 4 * 179
        photo = Image.open(IMAGES / (row["Photo"] + ".jpg")).convert("RGB")
        photo.thumbnail((267, 118))
        canvas.paste(photo, (left, top))
        draw.text((left, top+120), LABELS[row["Réel"]] + " → " + LABELS[row["Top1 V2"]],
                  font=font(12), fill="#18372f")
        draw.text((left, top+137), row["Seuils non atteints"], font=font(11), fill="#563f32")
        draw.text((left, top+152), row["Photo"], font=font(9), fill="#563f32")
    canvas.save(dest, quality=90)
    manifest = DATA / "manifest.json"
    records = read(manifest)
    train = [r for r in records if r["partition"] == "train"]
    val = [r for r in records if r["partition"] == "validation"]
    _, xv = baseline_vectors(manifest, ARTIFACTS / "vision.onnx", train, val)
    positions = {r["id"]: (i, r) for i, r in enumerate(val)}
    cfg = read(REPO / "configs/vision-meknes-ridge-v2.json")
    ridge = cfg["ridge"]
    labels = cfg["class_labels"]
    references = np.array(cfg["clip_reference_labels"])
    gallery = np.array(cfg["clip_gallery"])
    diagnostic_rows = []
    for row in rows:
        at, record = positions[row["Photo"]]
        vector = xv[at].astype(np.float64)
        values = gallery @ vector
        best_refs = {label: max(np.flatnonzero(references == label), key=lambda j: values[j]) for label in labels}
        clip = np.array([values[best_refs[label]] for label in labels])
        ridge_scores = (vector - ridge["mean"]) @ ridge["coef"] + ridge["target_mean"]
        combined = fuse(ridge_scores, clip, cfg["fusion_weight"])
        order = np.argsort(-combined, kind="stable")
        if labels[order[0]] != row["Top1 V2"]:
            raise ValueError(f"V2 diagnostic mismatch {record['id']}")
        diagnostic_rows.append(dict(
            photo=record["id"], actual=record["label"], source=record["source"],
            author=record["author"], license=record["license"], thresholds_failed=row["Seuils non atteints"],
            best_two=[dict(label=labels[i], score=float(combined[i]), clip=float(clip[i]),
                           nearest_photo=train[best_refs[labels[i]]]["id"]) for i in order[:2]],
            nearest_correct_photo=train[best_refs[record["label"]]]["id"],
        ))
    save(dest.with_suffix(".json"), diagnostic_rows)


def plots(experiments, winner, output):
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,
                         "text.color":"#172b24","axes.labelcolor":"#172b24"})
    labels = list(LABELS)
    before = experiments["v2"]["validation"]["classes"]
    after = winner["validation"]["classes"]
    fig, ax = plt.subplots(figsize=(8, 5.1))
    fig.subplots_adjust(left=.2, right=.95, bottom=.16, top=.84)
    ticks = list(range(len(labels)))
    ax.barh([t-.18 for t in ticks], [100 * before[key]["coverage"] for key in labels],
            height=.31, color="#9abbae", label="V2")
    ax.barh([t+.18 for t in ticks], [100 * after[key]["coverage"] for key in labels],
            height=.31, color="#156454", label=EXPERIMENTS[winner["mode"]])
    ax.axvline(70, color="#944925", linestyle="--", linewidth=1.3, label="Cible par monument")
    ax.set(yticks=ticks, yticklabels=[LABELS[key] for key in labels], xlim=(0, 107),
           xlabel="Couverture sur les photos de validation (%)")
    ax.invert_yaxis()
    ax.legend(loc="upper left", bbox_to_anchor=(0, -.15), ncol=3, frameon=False)
    fig.text(.20, .93, "Reconnaissance après abstention", fontsize=17, weight="bold")
    ax.grid(axis="x", alpha=.2)
    ax.set_axisbelow(True)
    fig.savefig(output / "Couverture-Phase-2C.svg")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4.4))
    fig.subplots_adjust(left=.12, right=.94, top=.81, bottom=.16)
    sweeps = experiments[winner["mode"]].get("sweeps", [])
    for sweep, color in zip(sweeps, ("#9abbae", "#156454", "#b9714a")):
        subset = [p for p in sweep["frontier"] if p["unknown_false_accepts"] == 0 and p["answered"] > 0]
        by_x = {}
        for p in subset:
            x, y = 100*p["known_coverage"], 100*p["answered_precision"]
            by_x[x] = max(by_x.get(x, 0), y)
        path = sorted(by_x.items())
        if path:
            ax.plot(*zip(*path), "o-", ms=3, color=color, label=f"Ridge {sweep['weight']:.0%}")
    ax.scatter([62], [100], marker="D", color="#29443b", label="Point V2")
    ax.axvline(70, color="#944925", linestyle="--", linewidth=1)
    ax.set(xlim=(0, 102), ylim=(0, 105), xlabel="Couverture des monuments (%)",
           ylabel="Précision des réponses (%)")
    ax.grid(alpha=.2)
    ax.legend(loc="lower left", frameon=False)
    fig.text(.12, .91, "Précision et couverture sur validation", fontsize=16, weight="bold")
    fig.text(.12, .855, "Points avec zéro fausse acceptation parmi 20 inconnues", fontsize=10)
    fig.savefig(output / "Precision-Couverture-Phase-2C.svg")
    plt.close(fig)


def main(output, input_csv):
    output.mkdir(parents=True, exist_ok=True)
    experiments = {p.stem: read(p) for p in sorted((ROOT / "experiments").glob("*.json")) if p.stem in EXPERIMENTS}
    winner = read(ROOT / "winner.json")
    summary = {k:{field:r[field] for field in ("mode", "validation", "training", "cv") if field in r}
               for k, r in experiments.items()}
    http = read(ROOT / "final-docker.json")
    save(output / "Resultats-Phase-2C.json", dict(winner=winner["mode"], experiments=summary, http=http))
    benchmarks = {p.stem.removeprefix("benchmark-"): read(p)
                  for p in (ROOT / "experiments").glob("benchmark-*.json")}
    save(output / "Latences-Phase-2C.json", benchmarks)
    plots(experiments, winner, output)
    if input_csv:
        diagnostic(input_csv, output / "Abstentions-V2.jpg")


if __name__ == "__main__":
    from argparse import ArgumentParser
    parser = ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--v2-csv", type=Path)
    args = parser.parse_args()
    main(args.output, args.v2_csv)
