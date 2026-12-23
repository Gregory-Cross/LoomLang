import json,pathlib,sys
import graph,mathcheck
q=pathlib.Path(sys.argv[1]);d=q/'delivery';sys.setrecursionlimit(30000)
rows=[]
for a in range(1,26):
 f=[-a*a,0,1];assert mathcheck.mul([-a,1],[a,1])==f
 rows += [dict(id=f'R{a:02}-eisenstein',cert=dict(f=f,kind='eisenstein',p=2,shift=0),integer_factors=[[-a,1],[a,1]]),dict(id=f'R{a:02}-mod',cert=dict(f=f,kind='mod',rows=[dict(p=2,factors=[[a%2,0,1]])]),integer_factors=[[-a,1],[a,1]])]
(d/'REDUCIBLE-WRONG.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
for x in rows:
 c=x['cert'];assert not mathcheck.check(c)
 o,m=graph.model(c);assert not isinstance(o,graph.Case) or o.ch!='answer'
 print(json.dumps(dict(id=x['id'],expected=False,tag=None,shown=graph.fb.display(o),W=m.W,C=m.C,E=m.E,rows=dict(m.rows)),ensure_ascii=False),flush=True)
