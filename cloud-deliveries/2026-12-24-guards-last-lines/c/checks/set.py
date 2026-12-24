"""c_set.py CHECKER_DIR STARTS.jsonl K N: every start that has a text; the checker's answer beside the evaluator's record, both observers."""
import collections,json,subprocess,sys
sys.dont_write_bytecode=True; ck,file,k,n=sys.argv[1:5]; sys.argv=["x",ck,"0/1"]
import c_tokens as c, os
T=collections.Counter()
for i,l in enumerate(open(file,encoding="utf-8",errors="surrogatepass")):
    if i%int(n)!=int(k): continue
    raw=l.encode("utf-8","surrogatepass")
    try: t=c.a1_emit.emit(raw,"production")[0]; d=json.loads(l)
    except Exception: T["no text"]+=1; continue
    for o in ("ordinary","linked-exact"):
        ok,r=c.checker.examine(t,d,o); p=subprocess.run([os.environ["LOOM_EVALUATOR"],f"{d['batch']}/{d['start']}",o,"program-stdin",str(len(raw))],input=raw,capture_output=True)
        kind="refuses" if p.returncode else "reports before entry" if b'"kind":"pre-entry"' in p.stdout[:400] and p.stdout.count(b"\n")==1 else "record"
        got="yes, same record" if ok and p.stdout==r else "yes" if ok else "no"
        T[got+" | evaluator: "+kind]+=1
        if kind=="record" and got!="yes, same record" or got=="no" and "Error" in r.decode(): print(i,o,got,kind,"" if ok else r.decode()[:120])
for x in sorted(T.items()): print("##",*x)
