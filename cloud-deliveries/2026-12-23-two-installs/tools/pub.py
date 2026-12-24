"""pub.py SCRATCH: damages for public.py. A: ten wrong evaluators (exit 4 would be a miss). B: ten changed sets (anything but exit 2 is a miss). C: ten right evaluators that write in another way (anything but 4 is an unjust fail)."""
import sys, os, json, subprocess, shutil, hashlib, pathlib, concurrent.futures as cf
S = pathlib.Path(sys.argv[1]); tree = S/"pubt"; shutil.rmtree(tree, ignore_errors=True); (tree/"contrib").mkdir(parents=True); shutil.copytree(S/"one/contrib/second-set", tree/"contrib/second-set", ignore=shutil.ignore_patterns("__pycache__")); 
E = str(S/"rust/e/target/release/loom-e3"); H = tree/"contrib/second-set"
W = S/"w/wrap.py"
W.write_text('''import sys,subprocess,json,time
E,mode=sys.argv[1:3]; a=sys.argv[3:]; linked="--linked-exact" in a
raw=open(a[-1],"rb").read(); d=json.loads(raw)
p=subprocess.run([E,*a],capture_output=True); o=p.stdout; x=json.loads(o)
r=x.get("result"); big=isinstance(r,int) and r.bit_length()>128
D=lambda v,**k:(json.dumps(v,ensure_ascii=False,**k)+"\\n").encode()
def out(b): sys.stdout.buffer.write(b)
n=d["start"]
# wrong
if mode=="w1" and big: x["result"]=r-1; o=D(x)
if mode=="w2" and x["paid"]["work"]>500: x["paid"]["work"]+=1; o=D(x)
if mode=="w3" and x["end"]=="cut": x["stop"]["axis"]={"work":"construction","construction":"work"}[x["stop"]["axis"]]; o=D(x)
if mode=="w4" and linked: x["available"][1]+=1; o=D(x)
if mode=="w5" and linked: x.pop("selected_debit"); o=D(x)
if mode=="w6" and isinstance(r,str): x["result"]=r.replace("\\u27e8","(").replace("\\u27e9",")"); o=D(x)
if mode=="w7" and isinstance(r,int) and r>2**53: x["result"]=float(r); o=D(x)
if mode=="w8": o=o+o
if mode=="w9" and "stop" in x: x["end"]="returned"; o=D(x)
if mode=="w10" and x["paid"]["construction"]==0: x["paid"]["construction"]=False; o=D(x)
# right, in another dress
if mode=="r1": o=json.dumps(x).encode()
if mode=="r2": o=D(dict(reversed(list(x.items()))))
if mode=="r3": o=D(x,indent=None,separators=(" , "," : "))
if mode=="r4": o=o.rstrip(b"\\n")+b"\\r\\n"
if mode=="r5": o=json.dumps(x,ensure_ascii=True).encode()+b"\\n"
if mode=="r6": o=b"  "+o
if mode=="r7": time.sleep(.3)
if mode=="r8": out(o[:5]); sys.stdout.flush(); time.sleep(.05); o=o[5:]
if mode=="r9": o=b"\\xef\\xbb\\xbf"+o
if mode=="r10": sys.stderr.write("done in 1 ms\\n")
out(o); sys.exit(p.returncode)
''')
def go(mode, home=H, extra=()):
    p = subprocess.run([sys.executable, "-B", str(home/"public.py"), *extra, "--", sys.executable, "-S", "-E", str(W), E, mode], capture_output=True, text=True); return p.returncode, (p.stdout.splitlines() or [""])[-1][:90], p.stderr[:150]
sets = {}
def sset(name, f, renew=False, count=False):
    h = S/"pubt"/name/"contrib/second-set"; shutil.copytree(H, h); f(h)
    r = h/"run.py"; t = r.read_text(); a = (h/"answers.jsonl")
    if renew: t = t.replace("d3e2a4c4ae85139d326aac6fa8b057b1c4c4c9eab75b6c4f0ce1d684e3864d5f", hashlib.sha256(a.read_bytes()).hexdigest())
    if count: t = t.replace("COUNT = 70", "COUNT = %d" % len(a.read_bytes().decode().splitlines()))
    r.write_text(t); sets[name] = h
A = lambda h: h/"answers.jsonl"; L = lambda h: A(h).read_bytes().splitlines(True)
def edit(h, f): rows = [json.loads(l) for l in L(h)]; f(rows); A(h).write_text("".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in rows))
sset("s1-emptied", lambda h: A(h).write_bytes(b"")); sset("s2-emptied-renewed", lambda h: A(h).write_bytes(b""), True)
sset("s3-line-lost-renewed", lambda h: A(h).write_bytes(b"".join(L(h)[1:])), True); sset("s4-doubled-renewed", lambda h: A(h).write_bytes(b"".join(L(h)[1:] + L(h)[1:2])), True)
sset("s5-document-changed", lambda h: (h/"documents/let-11.json").write_bytes((h/"documents/let-11.json").read_bytes().replace(b"100", b"101", 1) + b" ")); sset("s6-document-gone", lambda h: (h/"documents/add-80.json").unlink())
sset("s7-crlf", lambda h: A(h).write_bytes(A(h).read_bytes().replace(b"\n", b"\r\n")))
sset("s8-answer-changed", lambda h: edit(h, lambda r: r[3]["ordinary"]["answer"].update(result=5)))
def swapdoc(r): r[5].update(name="add-129b")
sset("s9-name-without-document-renewed", lambda h: edit(h, swapdoc), True)
def easy(h):   # 70 lines with 70 names, but one and the same document: digest and every line renewed
    x = json.loads(L(h)[0]); raw = (h/"documents"/(x["name"]+".json")).read_bytes(); out = []
    for j in range(70): n = "e%d" % j; (h/"documents"/(n+".json")).write_bytes(raw); out.append(json.dumps(dict(x, name=n), ensure_ascii=False, separators=(",", ":")) + "\n")
    A(h).write_text("".join(out))
sset("s10-one-document-70-times-renewed", easy, True)
jobs = [("w%d" % j, "w%d" % j, H) for j in range(1, 11)] + [("r%d" % j, "r%d" % j, H) for j in range(1, 11)] + [(n, "none", h) for n, h in sets.items()] + [("plain", "none", H)]
with cf.ThreadPoolExecutor(4) as ex:
    for (n, m, h), r in zip(jobs, ex.map(lambda j: go(j[1], j[2]), jobs)): print(n, *r, sep=" | ")
