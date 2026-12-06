#!/usr/bin/env bash
# Usage: ifeval_score.sh OUT_DIR  -> writes OUT_DIR/ifeval_scores.json (runs inside a throwaway python container)
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd); out=$(cd "$1" && pwd)
mkdir -p "$here/ifeval_lib"
for f in instructions.py instructions_registry.py instructions_util.py; do
  [ -s "$here/ifeval_lib/$f" ] || curl -sf --connect-timeout 20 --max-time 120 -o "$here/ifeval_lib/$f" \
    "https://raw.githubusercontent.com/google-research/google-research/master/instruction_following_eval/$f"
done
timeout 1800 docker run --rm --network host -v "$here:/w" -v "$out:/o" -w /w python:3.12-slim bash -c '
pip install -q langdetect nltk immutabledict absl-py >/dev/null 2>&1
python - <<PY
import json, sys, nltk
for p in ("punkt","punkt_tab"):
    nltk.download(p, quiet=True)
sys.path.insert(0, "/w/ifeval_lib")
import importlib, types
pkg = types.ModuleType("instruction_following_eval"); pkg.__path__ = ["/w/ifeval_lib"]; sys.modules["instruction_following_eval"] = pkg
reg = importlib.import_module("instruction_following_eval.instructions_registry")
rows = {json.loads(l)["_id"]: json.loads(l) for l in open("/w/data/ifeval.jsonl")}
ps = pi = ls = li = 0; n = ni = 0; per = {}
for l in open("/o/ifeval.jsonl"):
    d = json.loads(l); r = rows[d["id"]]; resp = d.get("content") or ""
    strict = []; loose = []
    variants = [resp, resp.replace("*", "")]
    lines = resp.split("\n"); variants += ["\n".join(lines[1:]).strip(), "\n".join(lines[:-1]).strip(), "\n".join(lines[1:-1]).strip()]
    variants += [v.replace("*", "") for v in variants[2:]]
    for iid, kw in zip(r["instruction_id_list"], r["kwargs"]):
        cls = reg.INSTRUCTION_DICT[iid]; inst = cls(iid)
        kw = {k: v for k, v in (kw or {}).items() if v is not None}
        inst.build_description(**kw)
        args = inst.get_instruction_args()
        if args and "prompt" in args: inst.build_description(prompt=r["prompt"])
        s = bool(resp.strip()) and inst.check_following(resp)
        lo = any(v.strip() and inst.check_following(v) for v in variants)
        strict.append(s); loose.append(lo)
    n += 1; ni += len(strict)
    ps += all(strict); ls += all(loose); pi += sum(strict); li += sum(loose)
    per[d["id"]] = [int(all(strict))]
res = dict(n=n, prompt_strict=round(ps/n,4), inst_strict=round(pi/ni,4), prompt_loose=round(ls/n,4), inst_loose=round(li/ni,4), per_item=per)
json.dump(res, open("/o/ifeval_scores.json","w"))
print({k:v for k,v in res.items() if k!="per_item"})
PY'
