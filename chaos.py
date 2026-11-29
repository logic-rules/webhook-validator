# sends 100 mixed payloads (60 valid, 10 duplicates, 30 invalid) and checks its own results

import uuid
import requests
from collections import Counter

url = "http://127.0.0.1:8000/webhook"
file = f"chaos_{uuid.uuid4().hex[:6]}.mkv" # unique filenames

good = [{"file": file, "frame": f"frame_{i:04d}.jpg", "time": "02:45"} for i in range(60)]
dupes = good[:10]

def make_bad(i):
    kinds = [
        {"file": file, "frame": f"bad_{i}.jpg", "time": "99:99"}, # impossible seconds
        {"file": file, "time": "02:45"}, # missing "frame" field
        {"file": file, "frame": f"bad_{i}.jpg", "time": "2:45"}, # no leading zero
        {"file": file, "frame": f"bad_{i}.jpg", "time": 245}, # number instead of text
        {"frame": f"bad_{i}.jpg", "time": "02:45"}, # missing "file" field
    ]
    return kinds[i % 5] # cycles through all 5 kinds fairly

bad = [make_bad(i) for i in range(30)] # 6 per 5

results = Counter()
for p in good + dupes + bad:
    r = requests.post(url, json=p, timeout=5)
    results[r.json()["status"]] += 1 # dict

expected = {"saved": 60, "duplicate": 10, "rejected": 30}

print("got:     ", dict(results))
print("expected:", expected)
print("PASS" if dict(results) == expected else "MISMATCH")