"""Previously frozen 0564 fresh programs now against actual E4 reference.
All reused source and ledgers are exact named 0568 input files. Do not change prior report."""
import pathlib,sys,json,subprocess,hashlib,collections
q=pathlib.Path(sys.argv[1]).resolve();prior=next((q/'inputs/dot-deliveries').glob('*0564*'))
sys.path[:0]=[str(prior/'code'),str(prior),str(q/'tree/compiler/m2/machine')]
import fresh,panel
h=lambda b:hashlib.sha256(b).hexdigest()
ledger={}
for p in sorted(prior.glob('fresh-*.part-*.jsonl.txt')):
 for line in p.open():
  z=json.loads(line);ledger[z['i'],z['observer']]=z
assert len(ledger)==2000
lo,hi=map(int,sys.argv[2:]);out=[];count=collections.Counter()
for i in range(lo,hi):
 d=fresh.draw(i);raw=fresh.raw(d);_,text,pre,_=panel.pred(raw)
 for obs,r in pre.items():
  z=ledger[i,obs];assert h(raw)==z['start'] and h(text)==z['text'] and h(r)==z['pred'] and len(r)==z['pred_bytes'] and z['status']=='exact'
  x=subprocess.run([str(q/'e4build/evaluator'),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=10)
  status='exact' if x.returncode==0 and not x.stderr and x.stdout==r else 'different-or-incomplete';count[status]+=1
  out.append(dict(i=i,observer=obs,start=h(raw),pred=h(r),actual=h(x.stdout),bytes=len(x.stdout),exit=x.returncode,stderr_bytes=len(x.stderr),status=status))
(q/f'supplement-{lo}.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in out))
print(lo,hi,dict(count),flush=True)
