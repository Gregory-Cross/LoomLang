"""add_documents.py TESTS NEW DECIDED-EVALUATOR TODAY-EVALUATOR COMPILED-TREE : puts the new documents, their answers and their sentences into the set at TESTS (a copy, changed in place, not sealed).
The answers come from the evaluators; two programs written from the page, 1-records/desk.py and 7-stranger, are compared with them afterwards."""
import collections,gzip,importlib.util,json,sys,tempfile
from pathlib import Path
T,new,dec,tod,tree=(Path(a).resolve() for a in sys.argv[1:6]); dump=lambda x:json.dumps(x,ensure_ascii=False)+"\n"
spec=importlib.util.spec_from_file_location("run",T/"run.py"); run=importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
rows=[json.loads(l) for l in open(T/"expected.jsonl",encoding="utf-8")]; docs={p.stem:p.read_bytes() for p in sorted(new.glob("*.json"))}; assert not {r["name"] for r in rows}&docs.keys()
records={r:[json.loads(l) for l in gzip.decompress((T/("records-%s.jsonl.gz"%r)).read_bytes()).decode().split("\n") if l] for r in run.RULES}
for n,raw in docs.items():
    assert raw.endswith(b"}\n"); (T/"documents"/(n+".json")).write_bytes(raw); r=dict(name=n,source="second review of the test set",document=run.sha(raw))
    for rule,ref in (("decided",dec),("today",tod)):
        r[rule]={}
        for o in run.OBSERVERS:
            c,t,m=run.ask_evaluator(str(ref),raw[:-1],o); e=dict(ending=run.ending(c,t,m),exit=c)
            if c==0: assert not m; e["sha256"]=run.sha(t); records[rule].append([n,o,t.decode()])
            else: assert c==2 and m and not t,(n,c); e["words"]=m
            r[rule][o]=e
    rows.append(r); print(n,r["decided"]["ordinary"]["ending"])
rows.sort(key=lambda r:r["name"]); (T/"expected.jsonl").write_bytes("".join(map(dump,rows)).encode())
for rule in run.RULES: (T/("records-%s.jsonl.gz"%rule)).write_bytes(gzip.compress("".join(map(dump,sorted(records[rule]))).encode(),mtime=0))
c=json.loads((T/"compiled.json").read_text(encoding="utf-8")); by={r["name"]:r for r in rows}
with tempfile.TemporaryDirectory() as f:
    side=run.Compiled(tree,f)
    for n,raw in docs.items():
        got=side.answers(n,raw[:-1])
        if got=="rules": c["not_run"][n]=dict(kind="rules",reason="the compiler has no definitions by rules yet"); print("compiled NOT RUN",n); continue
        assert isinstance(got,dict),(n,got)
        for o in run.OBSERVERS:
            e=by[n]["decided"][o]; same=got[o][0]==e["exit"] and (e["exit"]==2 or run.sha(got[o][1])==e["sha256"])
            if not same: print("SIDES DIFFER",n,o,got[o][0],got[o][2][:200])
        if any(got[o][0]==2 for o in run.OBSERVERS): c["words"][n]={o:got[o][2] if got[o][0]==2 else None for o in run.OBSERVERS}
for t in ("not_run","words"): c[t]=dict(sorted(c[t].items()))
(T/"compiled.json").write_bytes((json.dumps(c,indent=1,ensure_ascii=False)+"\n").encode())
S=[json.loads(l) for l in open(T/"sentences.jsonl",encoding="utf-8")]
def row(part):
    hit=[r for r in S if part in r["words"]]; assert len(hit)==1,(len(hit),part); return hit[0]
FOR=json.loads((Path(__file__).parent/"sentences-for-new.json").read_text(encoding="utf-8"))
for part,(add,remove) in FOR.items():
    r=row(part); assert not set(remove)-set(r.get("tests",())),part
    r["tests"]=[n for n in dict.fromkeys(r.get("tests",[])+add) if n not in remove]; r.pop("why",None); assert r["tests"] and set(r["tests"])<=by.keys(),part
named={n for r in S for n in r.get("tests",())}; print("without a sentence:",sorted(set(by)-named)); (T/"sentences.jsonl").write_bytes("".join(map(dump,S)).encode())
print(len(rows),"documents")
