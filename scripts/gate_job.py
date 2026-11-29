# ruff: noqa
"""Runs INSIDE the evaluation Job (F2): asks the gate set through the api Service, scores
it, writes a result file to the eval-results volume and exits 1 when the gate (C2) fails.
Standard library only, so it runs on the api image without installing anything.

Thresholds come from the eval-gate ConfigMap as environment variables, so changing a
threshold changes the outcome without rebuilding any image.
"""
import json
import math
import os
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone

API = os.environ.get("API_URL", "http://api:8000")
RECALL5_MIN = float(os.environ.get("RECALL5_MIN", "0.95"))
ABSTENTION_MIN = float(os.environ.get("ABSTENTION_MIN", "1.0"))
P95_MAX_S = float(os.environ.get("P95_MAX_S", "300"))
OUT = os.environ.get("RESULTS_DIR", "/results")


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", (t or "").lower()).strip()


def ask(q):
    req = urllib.request.Request(API.rstrip("/") + "/api/ask",
                                 data=json.dumps({"question": q}).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=900) as r:
        body = json.loads(r.read())
    return body, time.time() - t0


golden = json.load(open("/eval/golden.json"))
rows, recalls, abst, secs = [], [], [], []
for q in golden:
    resp, s = ask(q["question"])
    secs.append(s)
    ret = (resp.get("retrieved") or [])[:5]
    rel = q.get("relevant") or []
    r5 = None
    if rel and not q.get("must_abstain"):
        r5 = sum(any(x.get("source") == g["source"] and
                     (not g.get("section") or norm(g["section"]) in norm(x.get("section", "")))
                     for x in ret) for g in rel) / len(rel)
        recalls.append(r5)
    if q.get("must_abstain"):
        abst.append(resp.get("answered_from_context") is False)
    rows.append({"id": q["id"], "recall@5": r5, "seconds": round(s, 1),
                 "answered": resp.get("answered_from_context"), "trace_id": resp.get("request_id")})
    print(f"  {q['id']:<5} recall@5={r5}  answered={resp.get('answered_from_context')}  {s:.1f}s",
          flush=True)

srt = sorted(secs)
p95 = srt[max(0, math.ceil(0.95 * len(srt)) - 1)]
recall5 = sum(recalls) / len(recalls) if recalls else 0.0
abstention = sum(abst) / len(abst) if abst else 1.0
failures = []
if recall5 < RECALL5_MIN:
    failures.append(f"recall@5 {recall5:.3f} < {RECALL5_MIN}")
if abstention < ABSTENTION_MIN:
    failures.append(f"abstention correctness {abstention:.3f} < {ABSTENTION_MIN}")
if p95 > P95_MAX_S:
    failures.append(f"p95 latency {p95:.1f}s > {P95_MAX_S}s")

result = {"api": API, "time": datetime.now(timezone.utc).isoformat(),
          "thresholds": {"RECALL5_MIN": RECALL5_MIN, "ABSTENTION_MIN": ABSTENTION_MIN,
                         "P95_MAX_S": P95_MAX_S},
          "recall@5": round(recall5, 4), "abstention_correctness": round(abstention, 4),
          "p95_s": round(p95, 1), "gate": "fail" if failures else "pass",
          "failures": failures, "rows": rows}
os.makedirs(OUT, exist_ok=True)
path = os.path.join(OUT, f"gate-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.json")
json.dump(result, open(path, "w"), indent=2)

print(f"\nGATE  api={API}")
print(f"  recall@5               {recall5:.3f}   (min {RECALL5_MIN})")
print(f"  abstention correctness {abstention:.3f}   (min {ABSTENTION_MIN})")
print(f"  p95 latency            {p95:.1f}s  (max {P95_MAX_S}s)")
print(f"  result file            {path}")
if failures:
    print("GATE FAIL: " + "; ".join(failures))
    sys.exit(1)
print("GATE PASS")
