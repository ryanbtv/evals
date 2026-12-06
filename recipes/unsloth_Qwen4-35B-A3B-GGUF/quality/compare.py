#!/usr/bin/env python3
"""compare.py A_DIR B_DIR [C_DIR...] -> paired differences vs the first dir, bootstrap 95% CI."""
import json, os, random, sys

def load(d):
    s = json.load(open(os.path.join(d, "scores.json")))
    p = os.path.join(d, "ifeval_scores.json")
    if os.path.exists(p):
        s["ifeval"] = json.load(open(p))
    return s

def val(task, v):
    if task == "simpleqa":
        return {"correct": 1, "wrong": -1, "abstain": 0}[v[0]]  # penalised-guess score
    return sum(v) / len(v)

dirs = sys.argv[1:]
S = [load(d) for d in dirs]
rng = random.Random(0)
print("| task | " + " | ".join(os.path.basename(d.rstrip('/')) for d in dirs) + " |")
for task in ("gpqa", "mmlupro", "gsm8k", "ifeval", "simpleqa"):
    if not all(task in s for s in S):
        continue
    base = S[0][task]["per_item"]
    cells = []
    for s in S:
        items = s[task]["per_item"]
        ids = sorted(set(base) & set(items), key=str)
        mean = sum(val(task, items[i]) for i in ids) / len(ids)
        if s is S[0]:
            cells.append(f"{mean:.3f} (n={len(ids)})"); continue
        diffs = [val(task, items[i]) - val(task, base[i]) for i in ids]
        bs = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(5000))
        cells.append(f"{mean:.3f} (Δ {sum(diffs)/len(diffs):+.3f}, CI [{bs[125]:+.3f},{bs[4875]:+.3f}])")
    print(f"| {task} | " + " | ".join(cells) + " |")
for task in ("simpleqa",):
    if all(task in s for s in S):
        print("\nSimpleQA correct/wrong/abstain:", [(s[task]["correct"], s[task]["wrong"], s[task]["abstain"]) for s in S])
for s, d in zip(S, dirs):
    print(os.path.basename(d.rstrip('/')), {t: dict(trunc=m.get("truncated"), err=m.get("errors"), toks=m.get("comp_tokens")) for t, m in s.items() if t != "ifeval"})
