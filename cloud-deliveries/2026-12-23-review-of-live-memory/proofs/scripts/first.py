import sys,json,os
S=os.environ["S"]; sys.path.insert(0,S+"/rev/checks")
from runner import run, envelope
IM=S+"/build-new/evaluator"
def D(defs,arg="one",W=1000,C=1000,L=1000,**k):
    d={"pool":{"one":1,"zero":0},"declarations":[],"admissions":{"input":arg},"offered":["input"],"grant":{"W":W,"C":C,"L":L},"program":{"entry":"main","definitions":defs}}
    d.update(k); return envelope(d)
main_id={"main":{"parameters":["x"],"sites":{"r":["local","main.x"]},"root":"r"}}
if __name__=="__main__":
    for l in run(IM,D(main_id,C=0))[1]: print(json.dumps(l)[:3000])
    nul={"main":{"parameters":["x"],"sites":{"r":["call","f",[]]},"root":"r"},"f":{"parameters":[],"sites":{"r":["literal","one"]},"root":"r"}}
    r=run(IM,D(nul)); print(r[0],r[2],json.dumps(r[1])[:300], len(r[1]))
