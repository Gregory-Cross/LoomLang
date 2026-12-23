"""make_set.py AUTHOR_SET PARTS MINE DECIDED_REF TODAY_REF COMPILED_TREE RUNNER_FILES README OUT : the author's set with this review's corrections, not yet sealed.
PARTS holds the folders of parts 2, 4, 5, 6 with new-documents/. The records come from the evaluators; crosscheck.py compares them with the program written from the page."""
import gzip,importlib.util,json,re,shutil,subprocess,sys
from pathlib import Path
src,parts,mine,dec,tod,tree,runner,readme,out=map(Path,sys.argv[1:10])
RENAME={"report-an-empty-rule-list":"two-grounds-an-empty-rule-list-without-its-row","two-grounds-a-repeated-branch-of-no-choice":"three-grounds-a-repeated-branch-of-no-choice"}
# proposed twice, or their faults are all seen by a document that stays: what stands in its place
SAME={"6-sentences/report-a-choice-declared-twice":"report-a-choice-declared-twice","2-endings/stop-before-quote-at-get":"stop-before-quote-at-get",
 "2-endings/stop-commit-at-a-compare":"stop-commit-at-compare","2-endings/stop-commit-at-a-call-with-rules":"a-ruled-call-stopped-after-its-commit-writes-no-rule-line"}
FOR=json.loads((Path(__file__).parent/"sentences-for-new.json").read_text(encoding="utf-8"))
if out.exists(): shutil.rmtree(out)
shutil.copytree(src,out)
for p in runner.iterdir(): shutil.copy(p,out/p.name)
shutil.copy(readme,out/"README.md")
new={}
for part in ("2-endings","4-faults","5-gaps","6-sentences","8-verdict"):
    for p in sorted((mine if part=="8-verdict" else parts/part/"new-documents").glob("*.json")):
        if part+"/"+p.stem in SAME: continue
        assert p.stem not in new,p.stem; new[p.stem]=(part,p.read_bytes())
spec=importlib.util.spec_from_file_location("run",out/"run.py"); run=importlib.util.module_from_spec(spec); spec.loader.exec_module(run)
rows=[json.loads(l) for l in open(src/"expected.jsonl",encoding="utf-8")]; names={r["name"] for r in rows}; assert not names&set(new)
records={r:[tuple(json.loads(l)) for l in gzip.decompress((src/("records-%s.jsonl.gz"%r)).read_bytes()).decode().split("\n") if l] for r in run.RULES}
for r in rows:
    if r["name"] in RENAME:
        (out/"documents"/(r["name"]+".json")).rename(out/"documents"/(RENAME[r["name"]]+".json")); r["name"]=RENAME[r["name"]]
for n,(part,raw) in new.items():
    (out/"documents"/(n+".json")).write_bytes(raw); r=dict(name=n,source="review of the test set, "+part,document=run.sha(raw))
    for rule,ref in (("decided",dec),("today",tod)):
        r[rule]={}
        for o in run.OBSERVERS:
            c,t,m=run.ask_evaluator(str(ref.resolve()),raw[:-1],o); e=dict(ending=run.ending(c,t,m),exit=c); assert c in (0,2),(n,c,m)
            if c==0: e["sha256"]=run.sha(t); records[rule].append((n,o,t.decode()))
            else: assert m and not t; e["words"]=m
            r[rule][o]=e
    rows.append(r)
rows.sort(key=lambda r:r["name"])
dump=lambda x:json.dumps(x,ensure_ascii=False)+"\n"
(out/"expected.jsonl").write_text("".join(map(dump,rows)),encoding="utf-8")
for rule in run.RULES: (out/("records-%s.jsonl.gz"%rule)).write_bytes(gzip.compress("".join(dump(x) for x in sorted(records[rule])).encode(),mtime=0))
# compiled programs: what they say to a refusal, and what they can't run
c=json.loads((src/"compiled.json").read_text(encoding="utf-8")); 
for t in ("not_run","words"): c[t]={RENAME.get(k,k):v for k,v in c[t].items()}
import tempfile
with tempfile.TemporaryDirectory() as f:
    side=run.Compiled(tree,f)
    for n,(part,raw) in new.items():
        got=side.answers(n,raw[:-1]); e=next(r for r in rows if r["name"]==n)["decided"]
        if got=="rules": c["not_run"][n]=dict(kind="rules",reason="the compiler has no definitions by rules yet"); continue
        assert isinstance(got,dict),(n,got)
        if any(got[o][0]==2 for o in run.OBSERVERS): c["words"][n]={o:got[o][2] if got[o][0]==2 else None for o in run.OBSERVERS}
        print(n,"" if all(got[o][0]==e[o]["exit"] for o in run.OBSERVERS) else "SIDES DIFFER") if any(got[o][0]!=e[o]["exit"] for o in run.OBSERVERS) else None
c["not_run"]["calls-that-wait-for-each-other-until-the-work-ends"]["lines"]=128
for t in ("not_run","words"): c[t]=dict(sorted(c[t].items()))
(out/"compiled.json").write_text(json.dumps(c,indent=1,ensure_ascii=False)+"\n",encoding="utf-8")
# sentences
s=[json.loads(l) for l in open(src/"sentences.jsonl",encoding="utf-8")]; fix={(r["section"],r["words"]):r for r in map(json.loads,open(parts/"6-sentences/corrections.jsonl",encoding="utf-8"))}
assert fix.keys()<={(r["section"],r["words"]) for r in s}; s=[fix.get((r["section"],r["words"]),r) for r in s]
drop={k.split("/")[1]:v for k,v in SAME.items()}; have={r["name"] for r in rows}
for r in s:
    for k in ("tests","written"):
        if k in r: r[k]=list(dict.fromkeys(RENAME.get(n,n) if n in have or n in RENAME else drop[n] for n in r[k]))
for words,docs in FOR.items():
    hit=[r for r in s if words in r["words"]]; assert len(hit)==1,(len(hit),words)
    r=hit[0]; r.pop("why",None); r["tests"]=list(dict.fromkeys(r.get("tests",[])+docs)); assert set(docs)<=have,set(docs)-have
named={n for r in s for n in r.get("tests",())}; print("new documents that no sentence names:",sorted(set(new)-named))
(out/"sentences.jsonl").write_text("".join(map(dump,s)),encoding="utf-8")
(out/"README.md").write_text((out/"README.md").read_text(encoding="utf-8").replace("It has 280 *documents*","It has %d *documents*"%len(rows)),encoding="utf-8")
print(len(rows),"documents,",len(new),"new,",len(c["not_run"]),"not run by compiled programs")
