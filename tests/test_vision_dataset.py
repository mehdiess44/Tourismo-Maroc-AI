"""Exercise selection and audit a generated strict dataset when available."""
import unittest
from collections import Counter

from scripts.build_dataset import ROOT, digest, read, signature, source_key, split


def samples(label, count, group_size=1):
    return [dict(id=f"{label}-{i}", label=label, group=f"{label}-{i//group_size}") for i in range(count)]


class TestSplits(unittest.TestCase):
    def test_balanced_split_and_shared_series(self):
        rows = samples(None, 40) + samples("x", 30, 2) + samples("y", 30, 2)
        for r in rows:
            if r["label"] == "y":
                r["group"] = r["group"].replace("y-", "x-")
        picked = split(rows, {"x-0", "x-1"})
        self.assertEqual(picked, split(list(reversed(rows)), {"x-0", "x-1"}))
        partitions = {}
        for label, values in picked.items():
            expected = dict(train=18, validation=6, test=6) if label else dict(validation=20, test=20)
            self.assertEqual(Counter(r["partition"] for r in values), expected)
            for r in values:
                self.assertEqual(partitions.setdefault(r["group"], r["partition"]), r["partition"])
                if r["group"] in {"x-0", "x-1"}:
                    self.assertNotEqual(r["partition"], "test")
        self.assertEqual(len(picked), 3)

    def test_deficits(self):
        rows = samples(None, 4) + samples("x", 20) + samples("y", 19) + samples("z", 25, 5)
        self.assertEqual(set(split(rows, set())), {None, "x"})
        self.assertEqual(split(rows, {f"x-{i}" for i in range(19)}), {})
        self.assertEqual(split(samples("x", 30), set()), {})

    @unittest.skipUnless((ROOT / "data/vision-final/manifest.json").is_file(), "No generated manifest")
    def test_real_files(self):
        directory = ROOT / "data/vision-final"
        manifest = directory / "manifest.json"
        self.assertEqual(digest(manifest), (directory / "manifest.sha256").read_text().split()[0])
        rows = read(manifest)
        if not rows:
            self.assertTrue(read(directory / "missing-data.json"))
            return
        if not (ROOT / "workspace-data/vision-final/images").is_dir():
            self.skipTest("Restore the JPEG archive to run the binary integrity checks")
        previous = read(ROOT / "data/lot-4/manifest.json") + read(ROOT / "data/pilot-manifest.json")
        groups, signatures = {}, []
        for key in ("source", "id", "sha256"):
            self.assertEqual(len(rows), len({r[key] for r in rows}))
        self.assertEqual({r["partition"] for r in rows if r["label"] is None}, {"validation", "test"})
        catalog = {r["id"] for r in read(ROOT / "data/catalog.json") if r["kind"] == "monument"}
        for label in {r["label"] for r in rows if r["label"]}:
            self.assertIn(label, catalog)
            sub = [r for r in rows if r["label"] == label]
            self.assertGreaterEqual(len(sub), 20)
            self.assertGreaterEqual(len({r["group"] for r in sub}), 6)
            self.assertGreaterEqual(len({r["group"] for r in sub if r["partition"] == "test"}), 2)
            self.assertEqual({r["partition"] for r in sub}, {"train", "validation", "test"})
        for r in rows:
            self.assertEqual(r["status"], "approved")
            self.assertIn(r["review_mode"], {"historical", "automatic_demo"})
            self.assertTrue(r["license"] and r["author"] and r["source"])
            self.assertEqual(groups.setdefault(r["group"], r["partition"]), r["partition"])
            if r["partition"] == "test":
                self.assertFalse(any(r["group"] == p["group"] or r["sha256"] == p["sha256"]
                                     or source_key(r["source"]) == source_key(p["source"]) for p in previous))
            path = ROOT / "workspace-data/vision-final/images" / (r["id"] + ".jpg")
            self.assertEqual(digest(path), r["sha256"])
            sig = signature(path)
            self.assertTrue(all((v ^ sig).bit_count() > 5 for v in signatures))
            signatures.append(sig)

def test_qara_extension():
    folder = ROOT / "data/vision-final"
    baseline = read(folder / "baseline-partitions.json")
    rows = read(folder / "manifest.json")
    assert {r["id"]: r["partition"] for r in rows if r["id"] in baseline} == baseline
    assert len({r["label"] for r in rows if r["label"]}) == 8
    qara = [r for r in rows if r["label"] == "qara"]
    assert len(qara) >= 20
    assert len({r["original_sha256"] for r in qara}) == len(qara)
    details = [r for r in qara if r.get("entrance_detail")]
    assert len(details) == len({r["author"] for r in details}) == 2
    assert all(r["partition"] != "test" and min(r["prepared_width"], r["prepared_height"]) >= 224 for r in details)
    assert not read(folder / "missing-data.json")
