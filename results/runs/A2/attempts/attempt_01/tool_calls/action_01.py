import os, csv, itertools

data_dir = 'data'
print("=== files in data/ ===")
for name in sorted(os.listdir(data_dir)):
    p = os.path.join(data_dir, name)
    kind = 'file' if os.path.isfile(p) else ('dir' if os.path.isdir(p) else 'other')
    print(f"{name!r} kind={kind} size={os.path.getsize(p) if kind=='file' else '-'}")

def peek(name, n=12):
    p = os.path.join(data_dir, name)
    with open(p, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    print(f"\n=== {name}: total_lines={len(lines)} ===")
    for i, ln in enumerate(lines[:n]):
        print(f"[{i}] {ln!r}")
    if len(lines) > n:
        print("...")
        for i, ln in enumerate(lines[-4:], start=len(lines)-4):
            print(f"[{i}] {ln!r}")

for name in sorted(os.listdir(data_dir)):
    p = os.path.join(data_dir, name)
    if os.path.isfile(p) and (name.endswith('.jsonl') or name.endswith('.csv')):
        peek(name)
