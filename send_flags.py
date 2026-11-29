import sys
import json
import requests
from collections import Counter

results = Counter()

with open (sys.argv[1]) as f:
    flags = json.load(f)

for entry in flags:
    file = sys.argv[2]
    frame = entry["frame"]
    time = entry["time"]
    payload = {"file": file, "frame": frame, "time": time}
    r = requests.post("http://127.0.0.1:8000/webhook", json=payload)
    results[r.json()["status"]] += 1

print(dict(results))