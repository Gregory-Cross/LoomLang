"""usage: eight.py DELIVERY E3BIN E4BIN E4MJS. My eight false claims on the real evaluators: right program, then the programs with one guard dropped."""
import sys,json,subprocess
sys.argv,a=[sys.argv[0],sys.argv[1]],sys.argv
from start import start;import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import panel_strength as ps
import plant
def real(who,ed,q,x):
    raw=start(x,'x',ed,q);argv=['node',a[4],'ordinary'] if who=='E4-mjs' else [a[ed-1],'DOT0319/x','ordinary','program-stdin',str(len(raw))]
    return json.loads(subprocess.run(argv,input=raw,capture_output=True).stdout.splitlines()[-1])['projection']['result']
def prune(q):                                  # the reader refuses sites that no root reaches
    for df in q['definitions'].values():
        S=df['sites'];seen=set();todo=[df['root']]
        while todo:
            z=todo.pop()
            if z in seen: continue
            seen.add(z);n=S[z];k=n[0]
            todo+= [n[1],n[2]] if k in('let','get') else n[2] if k in('call','prim') else n[1] if k=='tuple' else [n[1]] if k=='length' else [n[1]]+[b for _,b in n[3]] if k=='case_of' else []
        df['sites']={k:v for k,v in S.items() if k in seen}
    return q
def js(x): return x if type(x) is int else [x.ch,x.t,js(x.v)] if isinstance(x,ps.K) else [js(y) for y in x]
for n,x in zip(ps.NAMES,ps.MINE): print(n,json.dumps(js(x),separators=(',',':')))
for who,ed in(('E3-ocaml',3),('E4-ocaml',4),('E4-mjs',4)):
    p=json.load(open(f'{a[1]}/PROGRAM-E{ed}.json'));print(who,'right program',[real(who,ed,p,x) for x in ps.MINE])
    for d,s,w,q in plant.plants(p,'drop',['prime']):
        if s in('s20','s82','s127'): print(who,w,[(n,r) for n,x in zip(ps.NAMES,ps.MINE) for r in [real(who,ed,prune(q),x)] if r.startswith('prime')])
