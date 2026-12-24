"""Task 3: starts that the runtime answers with a report, on the unchanged text of sum. And two big tables."""
from run import *
import subprocess,sys
d=doc("sum"); p=image("sum",text("sum"))
def show(what,e,observer="ordinary"):
    try: c,o,m,_,_=B.run(p,e,observer=observer)
    except Exception as x: print("%-42s refused before the image: %s %s"%(what,type(x).__name__,x)); return
    print("%-42s exit %d, %d bytes, message %r\n     first 200: %s"%(what,c,len(o),m.strip(),o[:200].decode()))
    at=o.find(b'"cause"'); print("     about the cause: ...%s"%o[max(0,at-60):at+70].decode(errors="replace"))
c=lambda **k:dict(json.loads(json.dumps(d)),**k)
show("unknown selection (linked-exact)",c(selection=["sum","nosuch",1]),"linked-exact")
show("unknown definition (linked-exact)",c(selection=["nosuch","entry",1]),"linked-exact")
show("structural selection sum.look",c(selection=["sum","look",1]),"linked-exact")
show("visit 0",c(selection=["sum","dec",0]),"linked-exact")
show("the same unknown selection, ordinary",c(selection=["sum","nosuch",1]))
show("no W",c(grant={"C":200})); show("no C",c(grant={"W":1000})); show("empty grant",c(grant={}))
show("handle not admitted",c(offered=["zz"]))
show("two at once: no W and handle",c(grant={"C":200},offered=["zz"]))
if len(sys.argv)>1:
    a=go(p,d)
    for n in ("40000000",str(2**64+1),"1"+"0"*30):
        try: q=image("sum",text("sum").replace("508",n)); subprocess.run(["true"]); b=go(q,d); print("tickets",n,"exit",b[0],b[2],"same record" if b==a else "OTHER")
        except (SystemExit,Exception) as x: print("tickets",n,"no run:",str(x).strip()[:260].replace("\n"," | "))
