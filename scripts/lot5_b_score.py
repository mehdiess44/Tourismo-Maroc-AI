"""Build a Lot 5 grading grid from preserved output and explicit review decisions."""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def score(manifest_path, raw_path, decision_path, prefix):
    manifest, decisions = read(manifest_path), read(decision_path)
    for item in (manifest["corpus"], manifest["answer_key"]):
        if sha(ROOT / item["path"]) != item["sha256"]:
            raise ValueError("Frozen inputs changed.")
    if sha(raw_path) != decisions["raw_sha256"]:
        raise ValueError("Decision file refers to a different raw run.")
    raw = [json.loads(line) for line in raw_path.read_text(encoding="utf-8").splitlines()]
    corpus = read(ROOT / manifest["corpus"]["path"])
    key = read(ROOT / manifest["answer_key"]["path"])
    if [r["id"] for r in raw] != list(range(1, 25)):
        raise ValueError("24 ordered real responses required.")
    choices = {d["id"]: d for d in decisions["decisions"]}
    expected = {q["id"]: q for q in key["questions"]}
    if set(choices) != set(expected):
        raise ValueError("24 individual grading decisions required.")
    with (ROOT / "data/lot-5/grille-notation.csv").open(encoding="utf-8-sig", newline="") as template:
        fields = next(csv.reader(template, delimiter=";"))
    review_label = decisions.get("review_label", "notation B assistee; revue independante non revendiquee")
    rows = []
    for response in raw:
        q, decision = expected[response["id"]], choices[response["id"]]
        citations = re.findall(r"\[([^\[\]]+)\]", response["raw"])
        rows.append(dict(zip(fields, [
            q["id"], q["question"], q["status"], q["answer"] or "", "|".join(q["evidence"]),
            "|".join(response["retrieved"]), response["raw"], "|".join(citations),
            int(decision["substantive"]), int(decision["correct"]), int(decision["fully_cited"]),
            int(decision["unknown_maintained"]), "|".join(decision["errors"]), decision["verdict"],
            decision["reason"], "a relire humainement" if decision["human_review"] else review_label,
        ])))
    def measure(n, denominator):
        return {"numerator": n, "denominator": denominator,
                "ratio": n / denominator if denominator else None,
                "percent": round(100 * n / denominator, 3) if denominator else None}
    answerable = [choices[i] for i in range(1, 17)]
    unknown = [choices[i] for i in range(17, 25)]
    substantive = [d for d in choices.values() if d["substantive"]]
    metrics = {
        "status": decisions["status"],
        "manifest_sha256": sha(manifest_path), "raw_sha256": sha(raw_path),
        "decisions_sha256": sha(decision_path),
        "exactitude": measure(sum(d["correct"] for d in answerable), 16),
        "couverture": measure(sum(d["substantive"] for d in answerable), 16),
        "justification": measure(sum(d["fully_cited"] for d in substantive), len(substantive)),
        "maintien_inconnu": measure(sum(d["unknown_maintained"] for d in unknown), 8),
        "human_review_ids": [d["id"] for d in choices.values() if d["human_review"]],
        "policy": decisions["policy"], "response_count": len(raw), "passage_count": len(corpus["passages"]),
    }
    csv_path, metrics_path = Path(str(prefix) + ".csv"), Path(str(prefix) + "-metriques.json")
    if csv_path.exists() or metrics_path.exists():
        raise FileExistsError("Choose a new grading prefix.")
    with csv_path.open("x", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=fields, delimiter=";", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    with metrics_path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(metrics, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/lot-5/gel-operationnel-b.json"))
    parser.add_argument("--raw", type=Path, default=Path("data/lot-5/lot5-brut-b-02.jsonl"))
    parser.add_argument("--decisions", type=Path, default=Path("data/lot-5/notation-b-02.json"))
    parser.add_argument("--output-prefix", type=Path, default=Path("data/lot-5/grille-notation-b-02"))
    args = parser.parse_args()
    score(ROOT / args.manifest, ROOT / args.raw, ROOT / args.decisions, ROOT / args.output_prefix)
