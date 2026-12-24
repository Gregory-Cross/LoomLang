"""asan.py : the driver's array too small, every unit built with the address sanitizer; and the unchanged texts, which must be silent"""
import tempfile; from two import *
hands={r["name"]:r["start"] for r in json.loads((M2/"development/a1_hand.json").read_bytes())}
docs=dict(turns=four(dict(text_docs())["turns"]),mutual=own("mutual"),jump=jump,two=two,**{k:hands[k] for k in ("pass-on","widens","hundred","waits")})
def go(d,f):
    u=bundle(d,64); u["program.c"]=f(u["program.c"].decode()).encode()
    with tempfile.TemporaryDirectory(dir=WORK) as t:
        for n,b in u.items(): Path(t,n).write_bytes(b)
        q=subprocess.run(["gcc",*c_forms.FLAGS,"-g","-fsanitize=address,undefined","-isystem",SHIM,*(n for n in u if n.endswith(".c")),"-o","x"],cwd=t,capture_output=True,text=True); assert not q.returncode,q.stderr[-900:]
        os.environ["ASAN_OPTIONS"]="detect_leaks=0"; return run(Path(t,"x"),d)
for n,d in docs.items():
    z=go(d,lambda t:t); print(n,"unchanged: exit",z.exit,"reports",sum("ERROR: Addr" in l or "runtime error" in l for l in z.err),z.err[:1])
    k=[int(x) for x in re.findall(r"cell pass\[(\d+)\];\na1_carry",bundle(d,64)["program.c"].decode())]
    for m in range(1,max(k,default=0)):
        f=lambda t:re.sub(r"cell pass\[(\d+)\];\na1_carry\(r,call,given,pass,\d+\)",lambda x:"cell pass[%d];\na1_carry(r,call,given,pass,%d)"%((min(m,int(x[1])),)*2),t)
        z=go(d,f); e=[l for l in z.err if "ERROR: Addr" in l or "runtime error" in l]; w=[l.strip().split(" in ")[1].split(" ")[0] for l in z.err if re.match(r"\s*#0 ",l)][:1]
        print("   room",m,"for",k,": exit",z.exit,re.sub(r"0x\w+","..",e[0])[-110:] if e else "NO REPORT",w)
