"""quiet build against the evaluator: same last line, and its price = the last committed pair. argv: list, part, parts"""
import importlib.util,json,pathlib,sys,os,shutil
S=pathlib.Path(os.environ["S"]); T=S/os.environ.get("TREE","quiet")
spec=importlib.util.spec_from_file_location("lc",T/"compiler/linux-compile.py"); lc=importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
def side(raw):
    try: return lc.evaluator(S/"ev/evaluator",raw,"ordinary")
    except Exception: return lc.Side([str(S/"ev/evaluator"),"x/x","ordinary","program-stdin",str(len(raw))],raw)
names=[l.rstrip("\n").split("\t") for l in open(sys.argv[1])]; bad=0; n=0
for i,(name,path) in enumerate(names):
    if i%int(sys.argv[3])!=int(sys.argv[2]): continue
    raw=pathlib.Path(path).read_bytes(); f=S/"work"/f"q{sys.argv[2]}-{i}"
    try: lc.build(raw,f,sys.argv[4] if len(sys.argv)>4 else "gcc")
    except Exception as e: print("NOT COMPILED",name,str(e)[:60]); continue
    b=lc.compiled(f,raw,"ordinary"); out=b""
    while b.open: b.read(); out+=b.held
    b.end(False,1e18); a=side(raw); eo=b""
    while a.open: a.read(); eo+=a.held
    a.end(False,1e18); L=eo.split(b"\n")[:-1]; pair=[0,0]
    for l in reversed(L):
        if b'"committed_pair":' in l and "committed_pair" in (j:=json.loads(l)): pair=j["committed_pair"]; break
    said=b.said.decode().split("\n")[0]
    ok=out==L[-1]+b"\n" and said=="price %d %d"%tuple(pair) if L else a.exit==b.exit
    if L and json.loads(L[-1])["kind"]=="pre-entry": ok=out==eo
    n+=1; bad+=not ok
    if not ok: print("DIFFERENT",name,b.exit,out[-200:],L[-1][-200:] if L else "",said,pair)
    shutil.rmtree(f,ignore_errors=True)
print("part",sys.argv[2],"tried",n,"different",bad)
