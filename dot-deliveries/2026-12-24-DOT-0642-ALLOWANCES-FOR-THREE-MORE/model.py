"""Author aggregate model instrumentation of the bound allow.py count.
E3-only, ordinary valid start. No raw records or evaluator internals recorded.
"""
import sys,json,pathlib,collections
Q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(Q/'inputs/examples'))
import run
from formulas import pell,prime,eisen
# Extract the one newly added public source file verbatim from the bound patch.
p=Q/'inputs/cloud-deliveries/2026-12-24-allow-this-much/owner/a-allow.patch'
s=p.read_text().split('diff --git a/examples/allow.py b/examples/allow.py')[1]
s='\n'.join(l[1:]for l in s.splitlines()if l.startswith('+')and not l.startswith('+++'))
# Use only the count model and its definitions, not command code.
s=s.split('# What is proved:')[0]
# Per-event family aggregate exactly same arithmetic, grouping by operation and current definition.
# Calls charged to callee label; literal/local aggregate generic. Compare model with actual separately.
s=s.replace('W, C, steps, values, todo =','global totals, result\n    totals=collections.defaultdict(lambda:[0,0,0])\n    totals["entry"]=[1,0,1]\n    W, C, steps, values, todo =')
s=s.replace('W += 1\n            continue','W += 1; totals["call"][0]+=1; totals["call"][2]+=1\n            continue')
s=s.replace('values.append(v); W += w; C += c','values.append(v); W += w; C += c\n            key=e[1] if kind=="prim" else kind\n            a=totals[key];a[0]+=w;a[1]+=c;a[2]+=1')
s=s.replace('W += 1; continue','W += 1; totals[kind][0]+=1; totals[kind][2]+=1; continue')
s=s.replace("return W, C, 'a result'","result=values[0]\n    return W, C, 'a result'")
ns={'collections':collections,'__name__':'model_bound'};exec(compile(s,'allow-bound-model','exec'),ns)
D=pathlib.Path(__file__).parent
def prediction(r):
 n=r['number'];d=r['data'];p=json.loads(next((Q/'inputs/examples').glob(n+'-*/program.json')).read_text())
 b={'08':prime,'10':pell,'12':eisen}[n](p,d)
 doc,_,_=run.make_start(p,{'08':'prime','10':'pell','12':'polynomial'}[n],dict(data=d,grant=dict(W=0,C=0)))
 out=ns['count'](doc);assert out and out[2]=='a result'
 sums=[sum(p[i]for p in ns['totals'].values())for i in (0,1)]
 assert sums==list(out[:2]),(sums,out)
 return dict(id=r['id'],number=n,grant=b,paid=out[:2],return_model=ns['result'],tariffs=dict(ns['totals']),ratio=[b[i]/out[i]for i in (0,1)],bounded=all(b[i]>=out[i]for i in (0,1)))
if __name__=='__main__':
 o=[]
 for r in json.loads((D/'PANEL.json').read_text()):
  x=prediction(r);o.append(x);print(json.dumps(x),flush=True)
 (D/'MODEL.json').write_text(json.dumps(o,indent=2)+'\n')
