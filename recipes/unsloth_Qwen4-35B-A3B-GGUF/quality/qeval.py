#!/usr/bin/env python3
"""Paired quality eval for OpenAI-compatible servers (stdlib only).

Usage:
  qeval.py fetch  DATA_DIR                      # download + sample datasets once (fixed seed)
  qeval.py run    DATA_DIR OUT_DIR BASE_URL MODEL [--conc N] [--tasks a,b]
  qeval.py score  OUT_DIR                        # writes OUT_DIR/scores.json (IFEval scored separately)

Completion contract: `run` writes OUT_DIR/DONE (json with counts) as its very last
action and exits 0. On fatal error it writes OUT_DIR/FAILED. Resumable: items already
present in OUT_DIR/<task>.jsonl are skipped.
"""
import concurrent.futures as cf
import json, os, random, re, sys, time, threading, urllib.request, urllib.parse

ROWS = "https://datasets-server.huggingface.co/rows?dataset={ds}&config={cfg}&split={split}&offset={off}&length=100"

# task -> (dataset, config, split, sample_n or None=all, repeats, reasoning_effort)
TASKS = {
    "gpqa":     ("fingertap/GPQA-Diamond", "default", "test", None, 2, "high"),
    "mmlupro":  ("TIGER-Lab/MMLU-Pro", "default", "test", 300, 1, "high"),
    "gsm8k":    ("openai/gsm8k", "main", "test", 250, 1, "low"),
    "ifeval":   ("google/IFEval", "default", "train", None, 1, "low"),
    "simpleqa": ("basicv8vc/SimpleQA", "default", "test", 300, 1, "off"),
}
MAX_TOKENS = 24576
SAMPLING = dict(temperature=1.0, top_p=0.95, top_k=20, min_p=0.0, presence_penalty=0.0)
SEED = 20261205


def http_json(url, body=None, timeout=60):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def fetch(data_dir):
    os.makedirs(data_dir, exist_ok=True)
    rng = random.Random(SEED)
    for task, (ds, cfg, split, n, _, _) in TASKS.items():
        path = os.path.join(data_dir, task + ".jsonl")
        if os.path.exists(path):
            continue
        rows, off, total = [], 0, None
        while total is None or off < total:
            for attempt in range(6):
                try:
                    j = http_json(ROWS.format(ds=urllib.parse.quote(ds, safe=""), cfg=cfg, split=split, off=off))
                    break
                except Exception as e:
                    time.sleep(5 * (attempt + 1))
            else:
                raise SystemExit(f"fetch failed {task} off={off}")
            total = j["num_rows_total"]
            rows += [r["row"] for r in j["rows"]]
            off += 100
        if task == "mmlupro":  # stratified by category
            bycat = {}
            for r in rows:
                bycat.setdefault(r["category"], []).append(r)
            cats = sorted(bycat)
            per = n // len(cats)
            pick = []
            for c in cats:
                pick += rng.sample(bycat[c], min(per, len(bycat[c])))
            rest = [r for r in rows if r not in pick]
            pick += rng.sample(rest, n - len(pick))
            rows = pick
        elif n:
            rows = rng.sample(rows, n)
        with open(path, "w") as f:
            for i, r in enumerate(rows):
                r["_id"] = i
                f.write(json.dumps(r) + "\n")
        print(task, len(rows), flush=True)


def prompt_for(task, r):
    if task == "gpqa":
        return (r["question"] + "\n\nAnswer with the letter of the correct option. "
                "End your response with a line of the form 'ANSWER: X'.")
    if task == "mmlupro":
        letters = "ABCDEFGHIJ"
        opts = "\n".join(f"{letters[i]}. {o}" for i, o in enumerate(r["options"]))
        return (f"{r['question']}\n\n{opts}\n\nAnswer with the letter of the correct option. "
                "End your response with a line of the form 'ANSWER: X'.")
    if task == "gsm8k":
        return r["question"] + "\n\nSolve the problem. End your response with a line of the form 'ANSWER: <number>'."
    if task == "ifeval":
        return r["prompt"]
    if task == "simpleqa":
        return (r["problem"] + "\n\nGive a short factual answer. If you are not confident the answer is correct, "
                "reply exactly 'I don't know' instead of guessing.")


def gold(task, r):
    if task == "gpqa":
        return r["answer"].strip()
    if task == "mmlupro":
        return r["answer"].strip()
    if task == "gsm8k":
        return r["answer"].split("####")[-1].strip().replace(",", "")
    if task == "simpleqa":
        return r["answer"]
    return None


def call(base, model, task, r, effort):
    body = dict(model=model, messages=[{"role": "user", "content": prompt_for(task, r)}],
                max_tokens=MAX_TOKENS, reasoning_effort=effort, **SAMPLING)
    if effort == "off":
        body["chat_template_kwargs"] = {"enable_thinking": False}
    t0 = time.time()
    last = None
    for attempt in range(4):
        try:
            j = http_json(base.rstrip("/") + "/chat/completions", body, timeout=3600)
            m = j["choices"][0]["message"]
            return dict(content=m.get("content") or "", reasoning=m.get("reasoning_content") or m.get("reasoning") or "",
                        finish=j["choices"][0].get("finish_reason"), usage=j.get("usage"), secs=round(time.time() - t0, 2))
        except Exception as e:
            last = repr(e)
            time.sleep(10 * (attempt + 1))
    return dict(error=last, secs=round(time.time() - t0, 2))


def run(data_dir, out_dir, base, model, conc=4, tasks=None):
    os.makedirs(out_dir, exist_ok=True)
    for f in ("DONE", "FAILED"):
        if os.path.exists(os.path.join(out_dir, f)):
            os.remove(os.path.join(out_dir, f))
    with open(os.path.join(out_dir, "meta.json"), "w") as f:
        json.dump(dict(base=base, model=model, conc=conc, sampling=SAMPLING, max_tokens=MAX_TOKENS, tasks=TASKS,
                       started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), f, indent=1)
    lock = threading.Lock()
    counts = {}
    for task in (tasks or list(TASKS)):
        _, _, _, _, reps, effort = TASKS[task]
        with open(os.path.join(data_dir, task + ".jsonl")) as f:
            rows = [json.loads(l) for l in f]
        path = os.path.join(out_dir, task + ".jsonl")
        done = set()
        if os.path.exists(path):
            with open(path) as f:
                for l in f:
                    d = json.loads(l)
                    if "error" not in d:
                        done.add((d["id"], d["rep"]))
        jobs = [(r, k) for k in range(reps) for r in rows if (r["_id"], k) not in done]
        print(f"[{time.strftime('%H:%M:%S')}] {task}: {len(jobs)} to run ({len(done)} cached)", flush=True)
        n = 0
        with open(path, "a") as f, cf.ThreadPoolExecutor(conc) as ex:
            futs = {ex.submit(call, base, model, task, r, effort): (r, k) for r, k in jobs}
            for fu in cf.as_completed(futs):
                r, k = futs[fu]
                res = fu.result()
                res.update(id=r["_id"], rep=k, task=task)
                with lock:
                    f.write(json.dumps(res) + "\n"); f.flush()
                n += 1
                if n % 25 == 0:
                    print(f"[{time.strftime('%H:%M:%S')}] {task}: {n}/{len(jobs)}", flush=True)
        counts[task] = n
    with open(os.path.join(out_dir, "DONE"), "w") as f:
        json.dump(dict(counts=counts, finished=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())), f)
    print("QEVAL_DONE", json.dumps(counts), flush=True)


LETTER = re.compile(r"ANSWER:\s*\**\s*\(?([A-J])\b", re.I)
NUM = re.compile(r"ANSWER:\s*\**\s*\$?\s*(-?[\d,]*\.?\d+)", re.I)
IDK = re.compile(r"\b(i don'?t know|i do not know|not (?:sure|confident)|unable to (?:determine|verify))\b", re.I)


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", s.lower())).strip()


def grade(task, d, r):
    c = d.get("content", "")
    if task in ("gpqa", "mmlupro"):
        m = LETTER.findall(c)
        return int(bool(m) and m[-1].upper() == gold(task, r).upper())
    if task == "gsm8k":
        m = NUM.findall(c)
        if not m:
            return 0
        try:
            return int(abs(float(m[-1].replace(",", "")) - float(gold(task, r))) < 1e-6)
        except ValueError:
            return 0
    if task == "simpleqa":
        if IDK.search(c):
            return "abstain"
        g, a = norm(gold(task, r)), norm(c)
        return "correct" if g and (g in a) else "wrong"


def score(data_dir, out_dir):
    res = {}
    for task in TASKS:
        path = os.path.join(out_dir, task + ".jsonl")
        if not os.path.exists(path) or task == "ifeval":
            continue
        with open(os.path.join(data_dir, task + ".jsonl")) as f:
            rows = {json.loads(l)["_id"]: json.loads(l) for l in f}
        items = {}
        meta = dict(n=0, errors=0, truncated=0, comp_tokens=0)
        with open(path) as f:
            for l in f:
                d = json.loads(l)
                meta["n"] += 1
                if "error" in d:
                    meta["errors"] += 1
                    g = 0 if task != "simpleqa" else "wrong"
                else:
                    g = grade(task, d, rows[d["id"]])
                    meta["truncated"] += d.get("finish") == "length"
                    meta["comp_tokens"] += (d.get("usage") or {}).get("completion_tokens", 0)
                items.setdefault(d["id"], []).append(g)
        if task == "simpleqa":
            vals = [v[0] for v in items.values()]
            meta.update({k: vals.count(k) for k in ("correct", "wrong", "abstain")})
            att = meta["correct"] + meta["wrong"]
            meta["precision_when_attempted"] = round(meta["correct"] / att, 4) if att else None
        else:
            meta["acc"] = round(sum(sum(v) / len(v) for v in items.values()) / len(items), 4)
        meta["per_item"] = items
        res[task] = meta
    with open(os.path.join(out_dir, "scores.json"), "w") as f:
        json.dump(res, f)
    print(json.dumps({t: {k: v for k, v in m.items() if k != "per_item"} for t, m in res.items()}, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "fetch":
        fetch(a[1])
    elif a[0] == "run":
        conc = int(a[a.index("--conc") + 1]) if "--conc" in a else 4
        tasks = a[a.index("--tasks") + 1].split(",") if "--tasks" in a else None
        try:
            run(a[1], a[2], a[3], a[4], conc, tasks)
        except BaseException as e:
            with open(os.path.join(a[2], "FAILED"), "w") as f:
                f.write(repr(e))
            print("QEVAL_FAILED", repr(e), flush=True)
            raise
    elif a[0] == "score":
        score(a[1], a[2])
