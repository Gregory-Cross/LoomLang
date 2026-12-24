import sys; sys.path.insert(0,sys.argv[4])
from image import *
import subprocess, os
H=Path(sys.argv[3]); import a2_subject, hashlib, a1_offer
def doc(n):
    s=start({"c":["case","mark",2**64+1 if n=="number" else 2,"a"],"a":["local","main.x"]},"c")
    s["declarations"]=[["mark",2**65]] if n=="number" else [["mark",5],["mark",5]]; s["selection"]=["main","entry",1]; return s
if sys.argv[5]=="sha":
    for n in ("number","twice"): (H/f"{n}.sha").write_text(a1_bundle.a1_emit.digest(a2_subject.record(json.loads(raw(doc(n))))) if hasattr(a1_bundle,"a1_emit") else hashlib.sha256(a2_subject.record(json.loads(raw(doc(n))))).hexdigest())
else:
    print("the recipe's flags:",[f for f in a1_offer.FLAGS if str(f).startswith("-W")])
    for n in ("number","twice"):
        s=doc(n); t=(H/f"{n}.c").read_text()
        ev=evaluator(s)["ordinary"]; l=ev[1].splitlines()
        print(n,"evaluator: exit",ev[0],"last line:",l[-1][-260:] if l else ev[2])
        # an image from the layout's text, its own recipe but warnings no errors
        ok=start({"c":["case","mark",2,"a"],"a":["local","main.x"]},"c"); ok["declarations"]=[["mark",5]]; ok["selection"]=["main","entry",1]
        def edited(*a,**k): _,meta=emit(raw(ok),"production"); return t.encode(),meta
        for strict in (True,False):
            a1_bundle.emit=edited; keep=subprocess.run; flags=a1_offer.FLAGS; a1_offer.FLAGS=type(flags)(f for f in flags if strict or f!="-Werror")
            def r(c,*a,**k):
                if not strict and isinstance(c,list): c=[x for x in c if x not in ("-Werror",)]
                p=keep(c,*a,**k); return p
            subprocess.run=r
            try:
                prog=compiled.build(f"hole {n} {strict}",ok,"production",[])
                try: offer=compiled.emit.prepare(raw(s),"ordinary")[1]
                except Exception as e: print("  offer:",e); raise
                got=compiled.child(prog,offer); g=got[1].splitlines(); print("  image,","-Werror" if strict else "no -Werror",": exit",got[0],g[-1][-260:] if g else got[2])
            except (Exception,SystemExit) as e: print("  image,","-Werror" if strict else "no -Werror",": not built:",str(e)[-300:])
            finally: a1_offer.FLAGS=flags; subprocess.run=keep; a1_bundle.emit=emit
