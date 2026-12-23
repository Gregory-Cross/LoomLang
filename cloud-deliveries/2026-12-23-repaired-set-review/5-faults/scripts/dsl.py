import json
def doc(name, defs, pool, inp, W=9999, C=9999, profile="a3b-pair", decl=(), sched=None, sel=None, bp=(), after=None, cause="t"):
    """defs: list of (name, params, root or rules, sites)"""
    d={}
    for n,ps,body,sites in defs:
        x={"parameters":list(ps)}
        if isinstance(body,str): x["root"]=body
        else: x["rules"]=[{"body":b,"patterns":p} for p,b in body]
        x["sites"]=sites; d[n]=x
    g={"C":C,"W":W}
    return {"admissions":{"h":inp},"batch":"E3","builtin_pool":list(bp),
     "context":{"admission":"A0","admission_map":"M","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":profile},
       "export":"b","program":"P","schedule":{"selection":sched,"after":after,"cause":cause} if sched else "no-external-interruption","scope":"serial-root"},
     "declarations":[list(x) for x in decl],"grant":g,"offered":["h"],"pool":pool,
     "program":{"entry":defs[0][0],"definitions":d},
     "selection":sel or [defs[0][0],"entry",1],"start":name}
def dump(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
