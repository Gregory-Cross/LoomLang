"""One tiny program for each odd name, as definition, site and parameter: is its text accepted?"""
import sys; sys.path.insert(0,sys.argv[3])
from image import *; import subprocess
S=sys.argv[4]; L=[]
for i,n in enumerate(["main-2","a b","\u00e9","e\u0301","\U0001d538","\uffee","%s","??/","\u6b63","0","if","\U0001d53d","\u00ef","\uffef","a.b",'a"b',"a\\b"]):
    for role in "dsp":
        d,o,p=[n if role==r else q for r,q in zip("dsp",("f","r","v"))]
        s=start({"r":["call",d,["a"]],"a":["local","main.x"]},"r",pool={}); s["selection"]=["main","entry",1]; s["declarations"]=[]
        s["program"]["definitions"][d]=dict(parameters=[p],root=o,sites={o:["local",f"{d}.{p}"]})
        a=evaluator(s)["ordinary"]
        try: t=text(s)
        except Exception as e: print(ascii(n),role,"evaluator",a[0],a[2][:80],"| emitter",e); continue
        open(f"{S}/n{i}{role}.json","wb").write(raw(s)); open(f"{S}/n{i}{role}.c","w").write(t); L.append((n,role,f"{S}/n{i}{role}",a[0]))
open(f"{S}/list","w").write("".join(f"{f}.json {f}.c\n" for _,_,f,_ in L))
r=subprocess.run([sys.argv[5],f"{S}/list"],capture_output=True,text=True).stdout.splitlines()
for (n,role,_,a),x in zip(L,r): print(ascii(n),role,"evaluator",a,"|",x.rsplit(" ",1)[0])
