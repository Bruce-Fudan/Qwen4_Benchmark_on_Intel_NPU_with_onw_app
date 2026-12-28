import json
print("=== output/summary.json ===")
print(open("output/summary.json", encoding="utf-8").read())
print("=== output/clean_events.jsonl ===")
for line in open("output/clean_events.jsonl", encoding="utf-8"):
    print(line.rstrip())
