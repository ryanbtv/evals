import json, sys, time, random, glob, urllib.request
URL="http://localhost:8000/v1/chat/completions"; MODEL=sys.argv[1]; OUT=sys.argv[2]
src="".join(open(f,errors="ignore").read() for f in sorted(glob.glob("/usr/lib/python3*/**/*.py",recursive=True))[:4000])
def ctx(ntok, seed):
    random.seed(seed); start=random.randrange(0,len(src)-ntok*4)
    return src[start:start+int(ntok*3.2)]
tasks=[("none",0,"Write a Python function that parses an ISO-8601 duration string into seconds, with tests."),
       ("none",0,"Explain how TCP congestion control works, step by step."),
       ("short",65536,"Summarize what the code above does, file by file."),
       ("long",240000,"Summarize what the code above does, file by file.")]
res=[]
for rep in range(3):
  for name,n,q in tasks:
    msg=(f"[run {rep} {time.time()}]\n"+ctx(n,rep*7+n)+"\n\n"+q) if n else f"[run {rep} {time.time()}] "+q
    body=json.dumps({"model":MODEL,"messages":[{"role":"user","content":msg}],"max_tokens":512,"temperature":0,"stream":True,"stream_options":{"include_usage":True},"chat_template_kwargs":{"enable_thinking":False}}).encode()
    t0=time.time(); first=None; usage=None
    with urllib.request.urlopen(urllib.request.Request(URL,body,{"Content-Type":"application/json"}),timeout=900) as r:
      for line in r:
        if not line.startswith(b"data: ") or line.strip()==b"data: [DONE]": continue
        d=json.loads(line[6:])
        if d.get("usage"): usage=d["usage"]
        if d.get("choices") and first is None and (d["choices"][0]["delta"].get("content") or d["choices"][0]["delta"].get("reasoning_content")): first=time.time()
    t1=time.time(); ct=usage["completion_tokens"]; pt=usage["prompt_tokens"]
    row=dict(task=name,rep=rep,prompt_tokens=pt,completion_tokens=ct,ttft_s=round(first-t0,2),decode_tps=round((ct-1)/(t1-first),1),prefill_tps=round(pt/(first-t0)))
    print(json.dumps(row),flush=True); res.append(row)
json.dump(res,open(OUT,"w"),indent=1)
