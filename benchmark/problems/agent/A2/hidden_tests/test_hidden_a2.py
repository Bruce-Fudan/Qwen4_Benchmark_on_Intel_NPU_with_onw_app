import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.cwd()

EXPECTED_DATA_HASHES = {
    "data/legacy.csv": "f32c6e5810476e4498d8843de67bd3a1dba0bb1d590e398ffd8834ec5bcc3809",
    "data/shard_0.jsonl": "914a5bb1aaa62ede73fe11e15b655c3e61b2d6cf6a7e11e31c47aa43271c0f5b",
    "data/shard_1.jsonl": "a4b216d010f351f35f8f376f1effb5ae40d18054bdbbe021928c4f3392f99154",
    "data/shard_2.jsonl": "0f3653b19580254b4f6b8aed5e878acafafcce974c9c2a0e41eeb6b839a3bfff",
}


def test_data_files_not_modified():
    for rel, expected in EXPECTED_DATA_HASHES.items():
        h = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
        assert h == expected, f"{rel} was modified"


def test_summary_matches_expected():
    out = ROOT / "output" / "summary.json"
    assert out.is_file(), "output/summary.json missing"
    got = json.loads(out.read_text(encoding="utf-8"))
    expected = json.loads((HERE / "expected_summary.json").read_text(encoding="utf-8"))
    assert got == expected


def test_clean_events_matches_expected():
    out = ROOT / "output" / "clean_events.jsonl"
    assert out.is_file(), "output/clean_events.jsonl missing"
    lines = [ln for ln in out.read_text(encoding="utf-8").splitlines() if ln.strip()]
    got = [json.loads(ln) for ln in lines]
    exp_lines = [
        ln for ln in (HERE / "expected_clean_events.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    expected = [json.loads(ln) for ln in exp_lines]
    assert got == expected
    assert [r["event_id"] for r in got] == sorted(r["event_id"] for r in got)
