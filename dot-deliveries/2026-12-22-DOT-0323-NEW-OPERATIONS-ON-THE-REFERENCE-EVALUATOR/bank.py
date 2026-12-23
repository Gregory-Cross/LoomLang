"""Reconstruct exact prior starts independently from sealed data and graph bytes, no prior script imports."""
import json,pathlib,hashlib,copy,sys
from dataclasses import dataclass
D=pathlib.Path(__file__).resolve().parent;I=D.parent/'inputs/dot-deliveries'
L=next(I.glob('*0316*'));P=next(I.glob('*0319*'))
@dataclass(frozen=True)
class Case:ch:str;j:int;v:object
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def lines(root,pat):return [json.loads(l) for f in sorted(root.glob(pat)) for l in f.read_text().splitlines()]
def pack(v):
 if type(v)==int:return v
 if isinstance(v,Case):return ['case',v.ch,v.j,pack(v.v)]
 return ['tuple',*[pack(x) for x in v]]
def unpack(v):
 if type(v)==int:return v
 if v[0]=='case':return Case(v[1],v[2],unpack(v[3]))
 assert v[0]=='tuple';return tuple(unpack(x) for x in v[1:])
def fromjson(x):
 if type(x)==int:return x
 if type(x)==list and len(x)==3 and isinstance(x[0],str):return Case(x[0],x[1],fromjson(x[2]))
 return tuple(map(fromjson,x))
def poolval(pool,l):
 v=pool[l]
 if type(v)==int:return v
 if v[0]=='tuple':return tuple(poolval(pool,k) for k in v[1])
 if v[0]=='case':return Case(v[1],v[3],poolval(pool,v[4]))
 if v[0]=='natural':return int(v[2][::-1],2)
 raise ValueError(v)
def signed(x):return Case('signed',int(x<0),abs(x))
def dense(n):
 vec=lambda x:tuple(map(signed,x))
 return (n,n,tuple(vec([1]*n) for _ in range(n)),vec([n]*n),Case('certificate',0,(1,vec([1]*n))))
def start16(doc,payload,W,C,key):
 pool=copy.deepcopy(doc['pool']);by={poolval(pool,k):k for k in pool};counts=dict(doc['declarations']);counts.update(order=3,option=2,truth=2)
 def install(v):
  if v in by:return by[v]
  if type(v)==int:assert v>=0;val=v
  elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
  else:val=['tuple',[install(x) for x in v]]
  k='pnew'+str(len(pool));assert k not in pool;by[v]=k;pool[k]=val;return k
 label=install(payload)
 return {'batch':'DOT0316','start':key,'context':{'admission':'dot0316','admission_map':'dot0316-map','build':'dot-study','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'arithmetic-libraries','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':[doc['program']['entry'],'entry',1],'builtin_pool':doc['builtin_pool']}
COUNTS={'truth':2,'option':2,'order':3,'pcert':2,'claim':3,'prime':1,'composite':1,'unknown':1}
CONSTS={'zero':0,'one':1,'two':2,'three':3,'four':4,'empty':(),'true':Case('truth',1,()),'false':Case('truth',0,()),'none':Case('option',0,()),'prime':Case('prime',0,()),'composite':Case('composite',0,()),'unknown':Case('unknown',0,())}
def start19(obj,name):
 pool={};by={}
 def install(v,label=None):
  if v in by:return by[v]
  if type(v)==int:assert v>=0;row=v
  elif type(v)==tuple:row=['tuple',[install(x) for x in v]]
  elif isinstance(v,Case):row=['case',v.ch,COUNTS[v.ch],v.j,install(v.v)]
  else:raise ValueError(v)
  k=label or 'v'+str(len(pool));assert k not in pool;by[v]=k;pool[k]=row;return k
 for k,v in CONSTS.items():install(v,k)
 root=install(obj)
 return {'batch':'DOT0319','start':name,'context':{'admission':'author','admission_map':'map','build':'draft-e4-js','descriptors':{'canonical':'educational','hash':'candidate-label','profile':'a4-pair'},'export':'b','program':'pratt-checker','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':10000000,'C':10000000},'declarations':[[k,v] for k,v in COUNTS.items() if k not in ('truth','option','order')],'program':load(P/'PROGRAM-E4.json'),'selection':['check','entry',1],'builtin_pool':['empty','none']}
def raw(r):
 k=r['kind'];key=r['key']
 if k=='prime':
  doc=start19(fromjson(r['payload']),key);b=(json.dumps(doc,separators=(',',':'))+'\n').encode()
 elif k=='primitive':b=(L/(key+'.json')).read_bytes()
 else:
  d=load(L/('gcd-program.json' if k=='gcd' else k+'-new-program.json'))
  payload=r['payload']
  v=dense(payload[1]) if payload[0]=='dense-ones' else unpack(payload)
  doc=start16(d,v,*r['price'][:2],key if k=='gcd' else k+'-'+key)
  b=(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n').encode()
 assert len(b)==r['bytes'] if 'bytes' in r else True
 assert sha(b)==r['sha256'],(k,key,sha(b),r['sha256'])
 return b
def peer16():
 out={}
 for rr in lines(L,'NATIVE-RUNS-*.jsonl')+lines(L,'CONTINUATION-RUNS-*.jsonl')+lines(L,'PRIORITY-RUNS-*.jsonl'):
  if rr['arm']!='new':continue
  k=(rr['kind'],rr['key'])
  if k in out:assert out[k]['outcome']=='NOT RUN-budget'
  out[k]=rr
 return out
def meta16(r):
 p=r['price'];return dict(peer_pass=r.get('passed',False),peer_outcome=r.get('outcome'),peer_exit=r.get('exit'),peer_incomplete=r.get('incomplete'),peer_bytes=r.get('stdout',{}).get('bytes',r.get('stdout_bytes')),peer_sha=r.get('stdout',{}).get('sha256',r.get('stdout_sha256')),peer_wall=r.get('wall_s'),peer_price=p)
def rows():
 pp=peer16()
 for pat in ('panel-*.jsonl','curves-*.jsonl','SYSTEM-REFINEMENT.jsonl'):
  for y in lines(L,pat):
   assert y['new']['match'];r=y['new'];k=(y['kind'],y['key'])
   yield dict(card=316,kind=k[0],key=k[1],payload=y['payload'],cohort=y['cohort'],category='panel' if pat.startswith('panel') else 'refinement' if pat.startswith('SYSTEM') else 'curve',price=r['price'],expected=r['answer'],sha256=r['sha256'],bytes=r['bytes'],observer='ordinary',**(meta16(pp[k]) if k in pp else dict(peer_pass=False,peer_outcome='model-only')))
 for y in lines(L,'gcd-[0-9]*.jsonl'):
  k=('gcd',y['key']);assert y['match']
  yield dict(card=316,kind='gcd',key=y['key'],payload=y['payload'],cohort='gcd',category='gcd',price=y['price'],expected=y['expected'],sha256=y['sha256'],bytes=y['bytes'],observer='ordinary',**meta16(pp[k]))
 for q in sorted(L.glob('primitive-*.json')):
  k=('primitive',q.stem);v=pp[k];b=q.read_bytes();assert sha(b)==v['doc_sha']
  yield dict(card=316,kind='primitive',key=q.stem,category='primitive',cohort='primitive',price=v['price'],expected=v['expected'],sha256=sha(b),bytes=len(b),observer='ordinary',**meta16(v))
 predictions={x['id']:x for x in load(P/'PREDICTIONS.json') if x['edition']==4}
 statuses={(x['id'],x['observer']):x for x in lines(P,'E4-RESULTS-*.jsonl')}
 for y in lines(P,'CERTIFICATES-*.jsonl'):
  name=y['id'];pr=predictions[name]
  for obs in ['ordinary']+(['linked-exact'] if name in ('p7','composite15','unknown17') else []):
   r=statuses[name,obs]
   yield dict(card=319,kind='prime',key=name,payload=y['input'],cohort=y['group'],category='prime',n=y['n'],price=pr['paid']+[pr['events']],expected=pr['result'],sha256=r['input_sha256'],observer=obs,peer_pass=r['matches'],peer_outcome=r['status'],peer_exit=r['exit'],peer_incomplete=r.get('incomplete'),peer_bytes=r['stdout_bytes'],peer_sha=r['stdout_sha256'],peer_linked=[r['projection'].get('selected_debit'),r['projection'].get('available')] if r.get('projection') and obs=='linked-exact' else None)
def id(r):return r['card'],r['kind'],r['key'],r['observer']
def main():
 rr=list(rows());assert len(set(map(id,rr)))==len(rr)
 # Check every full input independently; no execution.
 for r in rr:raw(r)
 # Interleave peer successes and previous incomplete by increasing predicted E, so no starvation by a gigantic case.
 # Put first explicit frontiers/record cases into separate scheduled top-priority list below.
 rr.sort(key=lambda r:(r['price'][2],id(r)))
 for i in range(0,len(rr),75):
  (D/f'PLAN-{i//75:03}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in rr[i:i+75]))
 print('bank',len(rr),'historical peer complete',sum(r['peer_pass'] for r in rr),'all reconstructed SHA match')
if __name__=='__main__':main()
