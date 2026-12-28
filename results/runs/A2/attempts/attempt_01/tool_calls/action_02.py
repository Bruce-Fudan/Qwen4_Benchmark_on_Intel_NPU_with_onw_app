script = r'''
import csv, json, math, os, re
from datetime import datetime, timezone

DATA_DIR = "data"
OUT_DIR = "output"

TS_RE = re.compile(
    r"^(\d{4})-(\d{2})-(\d{2})[Tt ](\d{2}):(\d{2})(?::(\d{2})(?:\.\d+)?)?"
    r"(Z|z|[+-]\d{2}:\d{2})$"
)
DIGITS_RE = re.compile(r"^\d+$")


def norm_ts(v):
    """Return UTC 'YYYY-MM-DDTHH:MM:SSZ' string or None if invalid."""
    if not isinstance(v, str):
        return None
    s = v.strip()
    m = TS_RE.match(s)
    if not m:
        return None
    y, mo, d, h, mi, se, off = m.groups()
    se = se if se is not None else "00"
    iso = f"{y}-{mo}-{d}T{h}:{mi}:{se}"
    if off in ("Z", "z"):
        iso += "+00:00"
    else:
        iso += off
    try:
        dt = datetime.fromisoformat(iso)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return None
    dt = dt.astimezone(timezone.utc)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def norm_latency(v):
    """Return int/float value or None if invalid."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        x = float(v)
    elif isinstance(v, str):
        s = v.strip()
        if not s:
            return None
        try:
            x = float(s)
        except ValueError:
            return None
    else:
        return None
    if not math.isfinite(x) or x < 0:
        return None
    if isinstance(v, str):
        # keep int-ness of an integer-valued numeric string
        pass
    if float(x).is_integer():
        return int(x)
    return x


def norm_revision(v):
    """Return int or None (invalid). Absent handled by caller."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v if v >= 0 else None
    if isinstance(v, float):
        return None
    if isinstance(v, str):
        s = v.strip()
        if DIGITS_RE.match(s):
            return int(s)
        return None
    return None


def norm_status(v):
    if not isinstance(v, str):
        return None
    s = v.strip().lower()
    return s if s in ("ok", "error") else None


def validate(rec):
    """Return normalized 6-field dict, or None if invalid."""
    if not isinstance(rec, dict):
        return None
    eid = rec.get("event_id")
    if not isinstance(eid, str):
        return None
    eid = eid.strip()
    if not eid:
        return None
    ts = norm_ts(rec.get("timestamp"))
    if ts is None:
        return None
    svc = rec.get("service")
    if not isinstance(svc, str):
        return None
    svc = svc.strip().lower()
    if not svc:
        return None
    lat = norm_latency(rec.get("latency_ms"))
    if lat is None:
        return None
    st = norm_status(rec.get("status"))
    if st is None:
        return None
    if "revision" in rec:
        rev = norm_revision(rec["revision"])
        if rev is None:
            return None
    else:
        rev = 0
    if not isinstance(rev, int):
        return None
    return {
        "event_id": eid,
        "timestamp": ts,
        "service": svc,
        "latency_ms": lat,
        "status": st,
        "revision": rev,
    }


def main():
    files = [n for n in os.listdir(DATA_DIR)
             if os.path.isfile(os.path.join(DATA_DIR, n))
             and (n.endswith(".jsonl") or n.endswith(".csv"))]
    files.sort(key=lambda n: os.path.basename(n))

    malformed_json_lines = 0
    invalid_records = 0
    valid_records = []   # (normalized dict) in encounter order
    encounter = 0

    for name in files:
        path = os.path.join(DATA_DIR, name)
        if name.endswith(".jsonl"):
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    stripped = line.strip()
                    if not stripped:
                        continue
                    try:
                        obj = json.loads(stripped)
                    except Exception:
                        malformed_json_lines += 1
                        continue
                    if not isinstance(obj, dict):
                        malformed_json_lines += 1
                        continue
                    norm = validate(obj)
                    if norm is None:
                        invalid_records += 1
                    else:
                        norm["__order__"] = encounter
                        encounter += 1
                        valid_records.append(norm)
        else:
            with open(path, "r", encoding="utf-8", newline="") as f:
                reader = csv.reader(f)
                rows = list(reader)
            if not rows:
                continue
            header = [h.strip() for h in rows[0]]
            for row in rows[1:]:
                if len(row) != len(header):
                    invalid_records += 1
                    continue
                rec = {header[i]: row[i] for i in range(len(header))}
                norm = validate(rec)
                if norm is None:
                    invalid_records += 1
                else:
                    norm["__order__"] = encounter
                    encounter += 1
                    valid_records.append(norm)

    # dedup: keep max of (timestamp, revision, encounter_order)
    best = {}
    for rec in valid_records:
        key = (rec["timestamp"], rec["revision"], rec["__order__"])
        eid = rec["event_id"]
        if eid not in best or key > best[eid][0]:
            best[eid] = (key, rec)
    clean = sorted((r for _, r in best.values()), key=lambda r: r["event_id"])

    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, "clean_events.jsonl"), "w", encoding="utf-8") as f:
        for r in clean:
            obj = {k: v for k, v in r.items() if k != "__order__"}
            f.write(json.dumps(obj, sort_keys=True, ensure_ascii=False) + "\n")

    services = {}
    for r in clean:
        services.setdefault(r["service"], []).append(r)
    svc_summary = {}
    for sname in sorted(services):
        rows = services[sname]
        lat = sorted(r["latency_ms"] for r in rows)
        n = len(lat)
        def [host]t(p):
            k = math.ceil(p * n / 100)
            k = max(1, min(n, k))
            return lat[k - 1]
        err = sum(1 for r in rows if r["status"] == "error")
        svc_summary[sname] = {
            "count": n,
            "error_count": err,
            "error_rate": round(err / n, 4),
            "mean_latency_ms": round(sum(lat) / n, 4),
            "p50_latency_ms": [host]t(50),
            "p95_latency_ms": [host]t(95),
            "max_latency_ms": lat[-1],
        }

    top_service = None
    if svc_summary:
        top_service = min(svc_summary.items(), key=lambda kv: (-kv[1]["count"], kv[0]))[0]

    summary = {
        "total_valid_records": len(valid_records),
        "malformed_json_lines": malformed_json_lines,
        "invalid_records": invalid_records,
        "unique_events": len(clean),
        "services": svc_summary,
        "top_service": top_service,
    }
    with open(os.path.join(OUT_DIR, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, sort_keys=True, ensure_ascii=False)
        f.write("\n")

    print("files processed (sorted):", files)
    print("total_valid_records:", len(valid_records))
    print("malformed_json_lines:", malformed_json_lines)
    print("invalid_records:", invalid_records)
    print("unique_events:", len(clean))
    print("top_service:", top_service)


main()
'''
with open("process.py", "w", encoding="utf-8") as f:
    f.write(script)
exec(compile(script, "process.py", "exec"))
