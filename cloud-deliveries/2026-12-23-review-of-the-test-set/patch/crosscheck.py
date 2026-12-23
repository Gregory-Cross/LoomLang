"""crosscheck.py DESK_FOLDER REF DOCUMENT_FOLDER... : the program written from the page (part 1) against the built evaluator, on new documents."""
import hashlib,json,pathlib,subprocess,sys
sys.path.insert(0,sys.argv[1]); import desk
n=bad=0
for d in sys.argv[3:]:
    for p in sorted(pathlib.Path(d).glob("*.json")):
        raw=p.read_bytes().rstrip(b"\n")
        for o in ("ordinary","linked-exact"):
            try: j=json.loads(raw); k=j["batch"]+"/"+j["start"]
            except Exception: k="x/x"
            q=subprocess.run([sys.argv[2],k,o,"program-stdin",str(len(raw))],input=raw,capture_output=True)
            e,c,t,w=desk.answer(raw,o); a=dict(ending=e,exit=c,sha256=hashlib.sha256(t if isinstance(t,bytes) else (t or "").encode()).hexdigest()); n+=1
            ok=a["exit"]==q.returncode and (q.returncode or a["sha256"]==hashlib.sha256(q.stdout).hexdigest())
            bad+=not ok
            print("same" if ok else "DIFFERENT",p.stem,o,a["ending"],q.returncode,q.stderr.decode()[:110].strip())
print(n,"answers",bad,"different")
