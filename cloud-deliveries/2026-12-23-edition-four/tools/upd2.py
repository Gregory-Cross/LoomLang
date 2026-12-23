import sys,json,re,hashlib
S=sys.argv[1]; T=S+"/tree/compiler/m2/development/"; sys.path.insert(0,S+"/mk"); from writer import write,CHOICES
p=T+"stream_compare_test.json"; L=open(p,encoding="utf-8").read().split("\n"); d=lambda o:json.dumps(o,ensure_ascii=False,separators=(",",":")); n=0
for i,l in enumerate(L):
    if '"divmod.short"' not in l: continue
    tail="," if l.endswith(",") else ""; r=json.loads(l.rstrip(",")); 
    if d(r)+tail!=l: print("style",l[:100], d(r)[:100])
    c,t,_=write(json.dumps(r["start"]),r["observer"],CHOICES); new=[json.loads(x) for x in t.splitlines()]; assert len(new)==len(r["records"])
    for a,b in zip(r["records"],new):
        if a.get("start_context",0) is None: assert b["start_context"]==r["context"]; b["start_context"]=None
        assert list(a)==sorted(a)
    r["records"]=new; r["sha256"]=hashlib.sha256(t.encode()).hexdigest(); L[i]=d(r)+tail; n+=1
open(p,"w",encoding="utf-8",newline="\n").write("\n".join(L)); print(n,"record remade")
p=T+"plan_runs.py"; s=open(p,encoding="utf-8").read()
def e(a,b):
    global s
    assert s.count(a)==1,a; s=s.replace(a,b)
e("(2 * (a + 4) if a < b else","(a + 4 if a < b else")
e("""def bitwise_steps(r):
    \"\"\"The steps of and, or, xor over r columns. PROPOSED: the choice of R+1 is the owner's and is open. Only this line decides it here.\"\"\"
    return r + 1


""",""); e("4 * p + bitwise_steps(r)","4 * p + r + 1")
e("The steps of and, or, xor are its R+1, which is PROPOSED. ENDS","ENDS")
e('(0, 5, 51, 5, "⟨0,0⟩"), (6, 45, 70, 7, "⟨0,6⟩")','(0, 5, 46, 5, "⟨0,0⟩"), (6, 45, 63, 7, "⟨0,6⟩")')
e('"divmod-6-45": (81, 7,','"divmod-6-45": (74, 7,')
open(p,"w",encoding="utf-8",newline="\n").write(s)
p=T+"a4_compared.py"; s=open(p,encoding="utf-8").read(); e("PROPOSED: and, or, xor cost R+1 steps. With another price\nthe streams are made again from the evaluator.\n","\n"); s=s.replace("with the parts of a division. \n","with the parts of a division.\n"); open(p,"w",encoding="utf-8",newline="\n").write(s)
