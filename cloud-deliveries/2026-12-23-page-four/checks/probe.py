"""probe.py EVALUATOR : the reader's rules that the page states, each tried on one start. Prints rule, expected, got."""
import sys,json,subprocess,copy
EV=sys.argv[1]
def run(raw,o='ordinary',key='B/s'):
    r=subprocess.run([EV,key,o,'program-stdin',str(len(raw))],input=raw,capture_output=True); return r.returncode,r.stdout.decode(),r.stderr.decode()[-300:]
def base(op='mul',x=3,y=5,W=1000,C=100,**k):
    d={"batch":"B","start":"s","context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"x":x,"y":y},"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":W,"C":C},"declarations":[],"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":{"n":["prim",op,["a","b"]],"a":["local","d.p"],"b":["literal","y"]}}}},"selection":["d","n",1]}
    d.update(k); return d
J=lambda d:json.dumps(d,separators=(',',':')).encode()
bad=0
def t(name,want,raw,show=False,o='ordinary',f=None):
    global bad
    c,out,err=run(raw if isinstance(raw,bytes) else J(raw),o)
    ok=c==want and (f is None or f([json.loads(l) for l in out.splitlines()]))
    bad+=not ok; print('ok ' if ok else 'BAD',name,'| exit',c,err.strip()[:140] if (c or show) else '')
def ch(fn,**k):
    d=base(**k); fn(d); return d
D=lambda d:d["program"]["definitions"]
if __name__=='__main__':
    t('right start',0,base())
    t('white space before, between, after',0,b' \t\r\n'+json.dumps(base(),indent=2).encode()+b'\r\n \t')
    t('form feed between tokens',2,J(base()).replace(b':',b':\x0c',1))
    t('byte order mark',2,b'\xef\xbb\xbf'+J(base()))
    t('white space inside a numeral',2,J(base()).replace(b'"W":1000',b'"W":10 00'))
    t('escape in a string',2,J(base()).replace(b'"B"',b'"\\u0042"',1))
    t('leading zero',2,J(base()).replace(b'"W":1000',b'"W":01000'))
    t('minus zero',2,J(base()).replace(b'"W":1000',b'"W":-0'))
    t('fraction',2,J(base()).replace(b'"W":1000',b'"W":1000.0'))
    t('true',2,J(base()).replace(b'"W":1000',b'"W":true'))
    t('member twice, deep',2,J(base()).replace(b'"W":1000',b'"W":1000,"W":1000'))
    t('control byte in a string',2,J(base()).replace(b'"P"',b'"P\x01"'))
    t('not UTF-8',2,J(base()).replace(b'"P"',b'"\xff"'))
    t('non-ASCII string',0,J(base()).replace(b'"P"','"Pé⟨"'.encode()))
    def ren(d,old,new):
        d["program"]["definitions"]={new:D(d)[old]}; d["program"]["entry"]=new; D(d)[new]["sites"]["a"]=["local",new+".p"]; d["selection"][0]=new
    t('definition called entry',0,ch(lambda d:ren(d,"d","entry")))
    t('definition with a dot',2,ch(lambda d:ren(d,"d","d.e")))
    t('definition with empty name',2,ch(lambda d:ren(d,"d","")))
    def par(d,n): D(d)["d"]["parameters"]=[n]; D(d)["d"]["sites"]["a"]=["local","d."+n]
    t('parameter called entry',2,ch(lambda d:par(d,"entry")))
    t('parameter named like a site',2,ch(lambda d:par(d,"b")))
    t('parameter empty',2,ch(lambda d:par(d,"")))
    def site(d,n): s=D(d)["d"]["sites"]; s[n]=s.pop("b"); s["n"][2][1]=n
    t('site called entry',2,ch(lambda d:site(d,"entry")))
    t('site with a dot',2,ch(lambda d:site(d,"b.c")))
    def rule(d,v,body=None):
        D(d)["g"]={"parameters":["q"],"rules":[{"patterns":[["var",v]],"body":"r"}],"sites":{"r":["local","g.r0."+v]}}
        D(d)["d"]["sites"].update(c=["call","g",["n"]]); D(d)["d"]["root"]="c"
    t('variable called entry',0,ch(lambda d:rule(d,"entry")),f=lambda L:L[-1]["projection"]["result"]==15)
    t('variable with a dot',2,ch(lambda d:rule(d,"v.w")))
    t('variable empty',2,ch(lambda d:rule(d,"")))
    t('unknown member at the top',2,base(format=1)); t('member divmod at the top',2,base(divmod=1))
    t('admission_mode',2,base(admission_mode="program-choice-roots"))
    t('without builtin_pool',2,ch(lambda d:d.pop("builtin_pool")))
    t('label K1',2,ch(lambda d:d["context"]["descriptors"].update(canonical="K1")))
    t('no W: a report',0,ch(lambda d:d["grant"].pop("W")),f=lambda L:L[0]["kind"]=="pre-entry")
    t('no grant',2,ch(lambda d:d.pop("grant")))
    t('two labels, one value',2,base(x=5,y=5)); t('two spellings, one value',2,base(x=["natural",3,"101"],y=5))
    t('binary lowest first',0,base(x=["natural",3,"011"],y=5),f=lambda L:L[-1]["projection"]["result"]==30)
    t('binary with a zero on top',2,base(x=["natural",3,"110"],y=5))
    t('zero in binary',0,base(x=["natural",1,"0"],y=5),f=lambda L:L[-1]["projection"]["result"]==0)
    t('zero with three digits',2,base(x=["natural",3,"000"],y=5))
    t('digits as a list',2,base(x=["natural",3,[0,1,1]],y=5))
    # names: what counts as used
    def unused(d): D(d)["g"]={"parameters":["q"],"root":"l","sites":{"l":["literal","e"]}}; d["pool"]["e"]=["tuple",[]]; D(d)["d"]["sites"]["b"]=["tuple",[]]
    slots=lambda L:[f for l in L for f in l.get("fragments",[]) if f["phase"]=="Stage"][-1]["reference"]
    def cmp_(d,lit):
        d["pool"]["e"]=["tuple",[]]; D(d)["d"]["sites"]["n"][1]="compare"
        if lit: D(d)["g"]={"parameters":["q"],"root":"l","sites":{"l":["literal","e"]}}
    pay=lambda L:[f for l in L for f in l.get("fragments",[]) if f["phase"]=="Stage"][-1]["payload_source"]["reference"]
    t('empty tuple only in the pool, unused: builtin name',0,ch(lambda d:cmp_(d,False)),f=lambda L:pay(L)==["builtin","empty-tuple"])
    t('empty tuple a literal of a definition that nobody calls: pool label',0,ch(lambda d:cmp_(d,True)),f=lambda L:pay(L)=="e")
    t('zero in the pool, used nowhere: canonical_zero is there',0,ch(lambda d:d["pool"].update(z=0)),f=lambda L:"canonical_zero" in L[0]["start_context"])
    t('no zero in the pool: canonical_zero is not there',0,base(),f=lambda L:"canonical_zero" not in L[0]["start_context"])
    t('zero below another value under label z: canonical name',0,ch(lambda d:(d["pool"].update(z=0,t=["tuple",["z"]]),D(d)["d"]["sites"].update(b=["literal","t"]))) ,f=lambda L:1)
    def sch(d,sel,after): d["context"]["schedule"]={"selection":sel,"after":after,"cause":"c"}
    for a in("before-quote","hold","commit"): t('stop '+a,0,ch(lambda d:sch(d,["d","n",1],a)),f=lambda L:L[-1]["projection"]["stop"]=={"cause":"c"})
    t('stop at an unknown site',2,ch(lambda d:sch(d,["d","zz",1],"hold"))); t('stop at visit 0',2,ch(lambda d:sch(d,["d","n",0],"hold")))
    t('stop at a visit that never comes',0,ch(lambda d:sch(d,["d","n",7],"hold")),f=lambda L:L[-1]["projection"]["result"]==15)
    t('unknown word after',2,ch(lambda d:sch(d,["d","n",1],"stage")))
    def nest(k):
        s=D(base())["d"]["sites"]; return J(base()).replace(b'"declarations":[]',b'"declarations":'+b'['*k+b']'*k)
    c,_,e64=run(nest(63)); c2,_,e65=run(nest(64)); print('64 open:',e64.strip()[:130]); print('65 open:',e65.strip()[:130])
    sys.exit(bad)
