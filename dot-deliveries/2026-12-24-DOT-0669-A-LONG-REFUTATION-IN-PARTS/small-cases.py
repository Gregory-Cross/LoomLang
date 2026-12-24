"""Two independent complete tiny mathematical subtheorems. No 14-number parts."""
import pathlib,sys,json,hashlib
Q=pathlib.Path(sys.argv[1]);W=pathlib.Path(sys.argv[2]);D=pathlib.Path(__file__).parent;P0=next((Q/'inputs/dot-deliveries').glob('*0660*'));P4=next((Q/'inputs/dot-deliveries').glob('*0664*'));sys.path.insert(0,str(P0));import generate660 as old
(W/'starts').mkdir(parents=True,exist_ok=True)
n,c=5,2;orig=json.loads((P4/'CERT-5-2.json').read_text())['initial'];assert len(orig)==22
v=lambda i,t:2*(i-1)+t+1
rows=[];cases=[]
for t in (0,1):
 u=1-t;ini=orig+[[v(1,t)]]
 def idx(ls):return next(i for i,a in enumerate(orig)if set(a)==set(ls))
 hints=[len(orig),idx([-v(1,t),-v(2,t)]),idx([v(2,t),v(2,u)]),idx([-v(2,u),-v(4,u)]),idx([v(4,t),v(4,u)]),idx([-v(1,t),-v(4,t),-v(5,t)]),idx([v(5,t),v(5,u)]),idx([-v(2,u),-v(3,u),-v(5,u)]),idx([v(3,t),v(3,u)]),idx([-v(1,t),-v(3,t),-v(4,t)])]
 # Independent signed-set propagation, no search; exactly one unit until final conflict.
 known=set();audit=[]
 for j,i in enumerate(hints):
  cl=ini[i];assert not any(x in known for x in cl);unset=[x for x in cl if -x not in known]
  if j+1==len(hints):assert not unset;audit.append({'id':i,'clause':cl,'conflict':True})
  else:assert len(unset)==1;known.add(unset[0]);audit.append({'id':i,'clause':cl,'unit':unset[0]})
 name=f'five-two-colour-first-{t}';ds=[[[],hints]];doc=old.start(name,n*c,ini,ds);raw=(json.dumps(doc,separators=(',',':'))+'\n').encode();(W/'starts'/f'{name}.json').write_bytes(raw)
 cases.append(dict(name=name,n=n,c=c,branch=t,originals=orig,branch_unit=ini[-1],derived=ds,propagation=audit));rows.append(dict(name=name,n=n,c=c,branch=t,initial=len(ini),derived=1,hint_literals=0+sum(len(ini[i])for i in hints),group='small',expected='1',start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'SMALL-CASES.json').write_text(json.dumps(cases,indent=2)+'\n');(D/'PLAN-small.json').write_text(json.dumps(rows,indent=2)+'\n');(W/'PLAN.json').write_text(json.dumps(rows));print([(r['name'],r['hint_literals'])for r in rows])
