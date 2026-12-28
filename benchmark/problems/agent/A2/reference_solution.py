"""Reference solution for A2: clean event logs into output/summary.json and clean_events.jsonl."""
from __future__ import annotations

import csv
import json
import math
import os
from datetime import datetime, timezone


def _parse_timestamp(value):
    if not isinstance(value, str):
        return None
    s = value.strip()
    if not s:
        return None
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    try:
        dt = dt.astimezone(timezone.utc)
    except (OverflowError, ValueError):
        return None
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_latency(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        num = float(value)
    elif isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        try:
            num = float(s)
        except ValueError:
            return None
    else:
        return None
    if not math.isfinite(num) or num < 0:
        return None
    if num.is_integer():
        return int(num)
    return num


def _parse_revision(value):
    if value is None:
        return 0
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, str):
        s = value.strip()
        if s.isdigit():
            return int(s)
        return None
    return None


def normalize_record(raw):
    """Return normalized dict or None if invalid."""
    if not isinstance(raw, dict):
        return None
    event_id = raw.get("event_id")
    if not isinstance(event_id, str) or not event_id.strip():
        return None
    event_id = event_id.strip()
    ts = _parse_timestamp(raw.get("timestamp"))
    if ts is None:
        return None
    service = raw.get("service")
    if not isinstance(service, str) or not service.strip():
        return None
    service = service.strip().lower()
    latency = _parse_latency(raw.get("latency_ms"))
    if latency is None:
        return None
    status = raw.get("status")
    if not isinstance(status, str):
        return None
    status = status.strip().lower()
    if status not in ("ok", "error"):
        return None
    revision = _parse_revision(raw.get("revision"))
    if revision is None:
        return None
    return {
        "event_id": event_id,
        "timestamp": ts,
        "service": service,
        "latency_ms": latency,
        "status": status,
        "revision": revision,
    }


def percentile_nearest_rank(sorted_vals, p):
    n = len(sorted_vals)
    if n == 0:
        return None
    idx = math.ceil(p / 100.0 * n) - 1
    idx = max(0, min(n - 1, idx))
    return sorted_vals[idx]


def main(base_dir="."):
    data_dir = os.path.join(base_dir, "data")
    out_dir = os.path.join(base_dir, "output")
    os.makedirs(out_dir, exist_ok=True)

    total_valid_records = 0
    malformed_json_lines = 0
    invalid_records = 0
    valid_records = []  # (order, normalized)
    order = 0

    files = []
    for name in sorted(os.listdir(data_dir)):
        path = os.path.join(data_dir, name)
        if os.path.isfile(path) and (name.endswith(".jsonl") or name.endswith(".csv")):
            files.append(path)

    for path in files:
        if path.endswith(".jsonl"):
            with open(path, "r", encoding="utf-8") as fh:
                for line in fh:
                    s = line.strip()
                    if not s:
                        continue
                    try:
                        obj = json.loads(s)
                    except json.JSONDecodeError:
                        malformed_json_lines += 1
                        continue
                    if not isinstance(obj, dict):
                        malformed_json_lines += 1
                        continue
                    norm = normalize_record(obj)
                    if norm is None:
                        invalid_records += 1
                        continue
                    total_valid_records += 1
                    valid_records.append((order, norm))
                    order += 1
        else:  # csv
            with open(path, "r", encoding="utf-8", newline="") as fh:
                reader = csv.reader(fh)
                try:
                    header = next(reader)
                except StopIteration:
                    continue
                header = [h.strip() for h in header]
                for row in reader:
                    if len(row) != len(header):
                        invalid_records += 1
                        continue
                    raw = {header[i]: row[i] for i in range(len(header))}
                    norm = normalize_record(raw)
                    if norm is None:
                        invalid_records += 1
                        continue
                    total_valid_records += 1
                    valid_records.append((order, norm))
                    order += 1

    # deduplicate: max (timestamp_utc, revision, encounter order)
    best = {}
    for idx, rec in valid_records:
        key = (rec["timestamp"], rec["revision"], idx)
        eid = rec["event_id"]
        if eid not in best or key > best[eid][0]:
            best[eid] = (key, rec)

    clean = [best[k][1] for k in sorted(best)]
    clean_path = os.path.join(out_dir, "clean_events.jsonl")
    with open(clean_path, "w", encoding="utf-8") as fh:
        for rec in clean:
            fh.write(json.dumps(rec, sort_keys=True, ensure_ascii=False) + "\n")

    by_service = {}
    for rec in clean:
        by_service.setdefault(rec["service"], []).append(rec)

    services_summary = {}
    for svc in sorted(by_service):
        recs = by_service[svc]
        latencies = sorted(r["latency_ms"] for r in recs)
        count = len(recs)
        errors = sum(1 for r in recs if r["status"] == "error")
        services_summary[svc] = {
            "count": count,
            "error_count": errors,
            "error_rate": round(errors / count, 4),
            "mean_latency_ms": round(sum(latencies) / count, 4),
            "p50_latency_ms": percentile_nearest_rank(latencies, 50),
            "p95_latency_ms": percentile_nearest_rank(latencies, 95),
            "max_latency_ms": latencies[-1],
        }

    if services_summary:
        top_service = sorted(
            services_summary.items(), key=lambda kv: (-kv[1]["count"], kv[0])
        )[0][0]
    else:
        top_service = None

    summary = {
        "total_valid_records": total_valid_records,
        "malformed_json_lines": malformed_json_lines,
        "invalid_records": invalid_records,
        "unique_events": len(clean),
        "services": services_summary,
        "top_service": top_service,
    }
    with open(os.path.join(out_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return summary


if __name__ == "__main__":
    s = main(".")
    print(json.dumps(s, indent=2, sort_keys=True, ensure_ascii=False))
