"""Prices of all short divisions, a<b<=64: the evaluator, the page's formula, the C text and the reviewer's evaluator."""
import subprocess, json, sys, ctypes, os
from multiprocessing import Pool
S=sys.argv[1]; EV=S+"/ev-new/evaluator"; sys.path.insert(0,S+"/own4"); import e4
bits=lambda n:max(1,n.bit_length())
def doc(x,y,W,C): return json.dumps({"admissions":{"h":"x"},"batch":"P","builtin_pool":[],"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"C":C,"W":W},"offered":["h"],"pool":{"x":x,"y":y} if x!=y else {"x":x},"program":{"definitions":{"d":{"parameters":["p"],"root":"r","sites":{"a":["local","d.p"],"b":["literal","y" if x!=y else "x"],"r":["prim","divmod",["a","b"]]}}},"entry":"d"},"selection":["d","r",1],"start":"s"}).encode()
def row(raw):
    p=subprocess.run([EV,"P/s","ordinary","program-stdin",str(len(raw))],input=raw,capture_output=True); assert p.returncode==0,p.stderr
    o=e4.evaluate(raw,"ordinary"); assert (o[0],o[1].encode())==(0,p.stdout)
    return next(o for o in map(json.loads,p.stdout.splitlines()) if o.get('occurrence')=='r')
def one(ab):
    a,b=ab
    if a<b:
        x,y=(1<<a)-1 if a>1 else a%2, 1<<(b-1); p=bits(2*(a+b+2)); w=3*a+b+8+8*p
        r=row(doc(x,y,w+3,a+4)); assert r["event_debit"]==[w,a+4] and r["settled"]==[0,0],(ab,r["event_debit"],w)
        r=row(doc(x,y,w+2,a+4)); assert r["deficits"]==[1,0] and r["terminal"]["stop"]["axis"]=="work"
        # the count of the steps: digits of the remainder that the Stage reads and writes, one 0, three cells
        r=row(doc(x,y,w+3,a+4)); st=[f for f in r["fragments"] if f["phase"]=="Stage"][0]; n=sum(abs(g["first"]-g["last"])+1 for g in st["digit_ranges"])+st["natural_stages"][0]["width"]+3
        assert n==a+4==r["fragments"][0]["e4_price"]["gamma"]; return a,b,w,"short"
    r=row(doc((1<<a)-1 if a>1 else 1,(1<<b)-1 if b>1 else 1,3,1000)); s=r["fragments"][1]["width_evidence"]["possible_widths"]; want=(a+4,a+4) if b==1 else (max(5,a-b+4),a+4)
    assert (s["lower"],s["upper"])==want,(ab,s); return a,b,want,"funded"
if __name__=="__main__":
    with Pool(4) as P: got=P.map(one,[(a,b) for a in range(1,65) for b in range(1,65)],32)
    print(len(got),"pairs of widths;",sum(g[3]=="short" for g in got),"short: price 3a+b+8+8p paid exactly and refused one below, gamma = a+4 = steps counted from the Stage;",sum(g[3]=="funded" for g in got),"funded: S as decided")
    lib=ctypes.CDLL(S+"/q.so"); lib.q.argtypes=[ctypes.c_size_t]*2+[ctypes.POINTER(ctypes.c_size_t)]; bad=0
    for a,b,v,k in got:
        o=(ctypes.c_size_t*4)(); lib.q(a,b,o)
        bad+= (o[0]!=v) if k=="short" else ((o[2],o[3])!=v)
    print("C text:",len(got)-bad,"equal,",bad,"different")
    t={ (a,b):v for a,b,v,k in got if k=="short"}; print("examples w:",{f"{a}/{b}":t[a,b] for a,b in [(1,2),(2,3),(3,4),(8,16),(31,32),(63,64)]})
