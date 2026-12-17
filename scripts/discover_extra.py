"""Supplement Commons results with Openverse leads; no photograph downloaded."""
from pathlib import Path
import datetime
import json
import re
import time
from urllib.parse import urlsplit

import requests

QUERIES = {
    "qara": ["prison Meknes", "Kara Meknes", "Qara Meknes", "Habs Meknes"],
    "bab-el-khemis": ["Khemis Meknes", "Khmiss Meknes", "Bab el Khemis Morocco"],
    "dar-jamai": ["Dar Jamai Meknes", "Dar Jamaï Meknès", "museum Meknes"],
    "agdal": ["Agdal Meknes", "Sahrij Meknes", "basin Meknes", "reservoir Meknes"],
    "bou-inania": ["Medersa Meknes", "Inania Meknes"],
    "moulay-ismail": ["mausoleum Meknes"],
    "heri-es-souani": ["Granaries Meknes"],
    "bab-mansour": ["Bab Mansour Meknes"],
}
DEST = Path("data/vision-final/extra.json")


def row(v, label, query):
    direct = v["url"].replace("http://", "https://")
    host = urlsplit(direct).hostname
    lic = (v.get("license_url") or "").replace("http://", "https://")
    author = v.get("creator") or ""
    link = (v.get("foreign_landing_url") or "").replace("http://", "https://")
    valid = (author and link.startswith("https://") and not v.get("mature")
             and re.match(r"https://creativecommons.org/(licenses/by(-sa)?/|publicdomain/zero/)", lic))
    return dict(id="ov-"+v["id"], kind="monument", label=label, query=query,
                host=host, provider=v.get("provider"), title=v["title"], author=author,
                license=lic, license_name=v["license"], source=link, direct_url=direct,
                original_sha1=None, size=v.get("filesize"), description=v.get("attribution"),
                date=None, status="discovered" if valid else "quarantine",
                retrieved_at=str(datetime.date.today()))


def discover():
    session = requests.Session()
    session.headers["User-Agent"] = "MeknesDataset/1.0 (https://github.com/mehdiess44/Tourismo-Maroc-AI)"
    records = {}
    if DEST.exists():
        records = {r["source"]: r for r in json.loads(DEST.read_text(encoding="utf8"))}
    for i in range(max(map(len, QUERIES.values()))):
        for label, queries in QUERIES.items():
            if i >= len(queries):
                continue
            query = queries[i]
            for page in range(1, 4):
                time.sleep(1.4)
                try:
                    response = session.get("https://api.openverse.org/v1/images/",
                        params=dict(q=query, license="by,by-sa,cc0", page_size=20, page=page,
                                    excluded_source="wikimedia"), timeout=20)
                    if response.status_code == 429:
                        print("Quota", response.text[:200], flush=True)
                        return
                    response.raise_for_status()
                    data = response.json()
                    count = len(records)
                    for v in data["results"]:
                        if v["source"] == "wikimedia":
                            continue
                        r = row(v, label, query)
                        records.setdefault(r["source"], r)
                    DEST.parent.mkdir(parents=True, exist_ok=True)
                    DEST.write_text(json.dumps(list(records.values()), ensure_ascii=False, indent=1), encoding="utf8")
                    print(query, page, data["result_count"], len(records)-count, len(records), flush=True)
                    if page >= data["page_count"]:
                        break
                except (requests.RequestException, ValueError, KeyError) as exc:
                    print(query, str(exc)[:170], flush=True)
                    break


if __name__ == "__main__":
    discover()
