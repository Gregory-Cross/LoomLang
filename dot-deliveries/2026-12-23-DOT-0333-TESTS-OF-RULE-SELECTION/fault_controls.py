"""Pure bounded decision and synthetic record controls only; no native process or source edits."""
from pathlib import Path
import sys,json,hashlib,copy,collections,time,tempfile,importlib.util
Q=Path(sys.argv[1]).resolve();W=Q/'work';D=Q/'delivery';P=W/'panel';SHA=lambda b:hashlib.sha256(b).hexdigest()
def load(name):
 s=importlib.util.spec_from_file_location(name,D/(name+'.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pm=load('panel');cm=load('compare');rows=list(map(json.loads,(W/'comparisons.jsonl').open()));idx={(x['id'],x['observer']):x for x in map(json.loads,(W/'raw-index.jsonl').open())};assert len(rows)==290 and all(x['model_match'] and not x['extra_wire_checks'] for x in rows)
models={};docs={}
def model(id):
 if id not in models:
  doc=json.load((P/(id+'.json')).open());m=pm.Model(doc);m.run();models[id]=m;docs[id]=doc
 return models[id],docs[id]
def pure(id,n,actual):
 m,doc=model(id);prior={}
 def fit(p,r,depth):
  if p[0]=='var':return True
  w=m.get(r)
  if type(w)==int or w[0]!='case':return n==3
  if n!=2 and (w[1]!=p[1] or w[2]!=2):return False
  if n!=1 and w[3]!=p[2]:return False
  if not p[3]:return n==4 or m.get(w[4])==['tuple',[]]
  return n==5 or fit(p[3][0],w[4],depth+1)
 for h in actual['rules']:
  if h['selection']=='unreached':continue
  target=h['target'];headlist=doc['program']['definitions'][target]['rules'];choices=[]
  lo=prior.get(target,0) if n==10 else 0
  for j,p in enumerate(headlist):
   if j<lo:continue
   if all((n in (6,7,8) and pos>=n-4) or fit(pat,arg,0) for pos,(pat,arg) in enumerate(zip(p['patterns'],h['ready']),1)):choices.append(j)
  chosen=(choices[-1] if n==9 else choices[0]) if choices else None;orig=h['selected']['rule'] if h['selection']=='matched' else None
  if chosen is not None:prior[target]=chosen
  if chosen!=orig:return {'notice':True,'path':'decision@'+h['site']+'#'+str(h['visit']),'expected':orig,'alternate':chosen}
 return {'notice':False}

def synthetic(id,n,actual):
 z=copy.deepcopy(actual)
 for h in z['rules']:
  if h['selection']=='unreached':continue
  rejected=h['rejected'];selected=h.get('selected')
  for w in rejected:
   if n==11:w['discarded']=[b for b in w['discarded'] if b[2]>w['failure']['position']]
   if n==12 and w['failure']['reason']=='non-case':w['failure']['reason']='different-tag'
   if n==13 and w['failure']['reason']=='non-empty-payload':w['failure']['depth']-=1
   if n==14:w['discarded']=[]
   if n==16:w['accesses'].reverse()
   if n==17:w['accesses']=[a for a in w['accesses'] if not(a[0]=='header' and a[2]>0)]
  if n==18 and rejected:h['rejected']=rejected[1:]
  if selected:
   if n==15:selected['substitution'].reverse()
   if n==16:selected['accesses'].reverse()
   if n==17:selected['accesses']=[a for a in selected['accesses'] if not(a[0]=='header' and a[2]>0)]
   if n==19:selected['rule']=0
  else:
   if n==20:h['failure']['argument_references'].reverse()
   if n==21:
    a=h['failure']['argument_references'];h['failure']['argument_references']=[v for j,v in enumerate(a) if v not in a[:j]]
 if z.get('end',{}).get('ending')=='failure':
  if n==20:
   for k in ('arguments','refs'):z['end'][k].reverse()
  if n==21:
   a=z['end']['refs'];ii=[j for j,v in enumerate(a) if v not in a[:j]]
   for k in ('arguments','refs'):z['end'][k]=[z['end'][k][j] for j in ii]
 if n==22:z['rules']=[r for r in z['rules'] if r['selection']!='unreached']
 if n==23:
  for e in z['events']:
   if e['event']=='call' and e['terminal']=='commit-stop':z['rules'].append({'site':e['site'],'visit':e['visit'],'selection':'unreached'});break
 if n==24:
  for h in z['rules']:h['visit']=1
 diff=cm.diffs(actual,z);return {'notice':True,'path':diff[0][0],'expected':diff[0][1],'alternate':diff[0][2]} if diff else {'notice':False}
def missing_origin(id,obs):
 if not id.startswith('R23'):return {'notice':False}
 path=W/'raw'/(id+'-'+obs+'.jsonl');b=path.read_bytes();items=[json.loads(x) for x in b.split(b'\n')[:-1]];changed=False
 for x in items:
  if x.get('transition')=='rule-selection':
   for a in x['ready_arguments']:
    if 'origin' in a:del a['origin'];changed=True
 if not changed:return {'notice':False}
 raw=('\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in items)+'\n').encode();prior=cm.RAW
 with tempfile.TemporaryDirectory() as td:
  try:
   cm.RAW=Path(td);(cm.RAW/path.name).write_bytes(raw);index=dict(idx[id,obs],stdout_sha=SHA(raw));_,extra,_=cm.parse(index)
  finally:cm.RAW=prior
 return {'notice':bool(extra),'path':'bare-none-origin','expected':'structural origin','alternate':'absent','wire_checks':extra}

def optimum(cover,universe,mandatory=()):
 covered=0
 for x in mandatory:covered|=cover[x]
 rest=universe&~covered
 options={k:(v&rest) for k,v in cover.items() if v&rest}
 bymask={}
 for k,v in sorted(options.items()):bymask.setdefault(v,k)
 opts=[(v,k) for v,k in bymask.items() if not any(v!=w and v|w==w for w in bymask)];opts.sort(key=lambda p:(-p[0].bit_count(),p[1]));memo={};best=[];r=rest
 while r:
  v,k=max(opts,key=lambda p:(p[0]&r).bit_count());assert v&r;best.append(k);r&=~v
 nodes=0;tic=time.monotonic();capped=False
 def go(r,path):
  nonlocal nodes,best,capped
  nodes+=1
  if nodes>200000 or time.monotonic()-tic>10:capped=True;return
  if not r:
   if len(path)<len(best):best=path[:]
   return
  if memo.get(r,10**9)<=len(path):return
  memo[r]=len(path)
  maxgain=max((v&r).bit_count() for v,k in opts);low=(r.bit_count()+maxgain-1)//maxgain
  if len(path)+low>=len(best):return
  bits=[1<<j for j in range(25) if r>>j&1];bit=min(bits,key=lambda b:sum(bool(v&b) for v,k in opts))
  for v,k in opts:
   if v&bit:go(r&~v,path+[k])
 go(rest,[])
 result=list(mandatory)+best;cov=0
 for k in result:cov|=cover[k]
 assert cov==universe
 return {'size':len(result),'mandatory':list(mandatory),'additional':best,'selected':result,'nodes':nodes,'candidate_sets':len(opts),'complete':not capped,'covered_faults':cov.bit_count()}

def main():
 cover=collections.defaultdict(int);outputs=[];count=collections.Counter();witness={}
 for row in rows:
  id=row['id'];obs=row['observer'];a=row['normalized'];cover[id]|=0
  for n in range(1,26):
   if n<=10:z=pure(id,n,a) if a.get('rules') else {'notice':False}
   elif n==25:z=missing_origin(id,obs)
   else:z=synthetic(id,n,a)
   f='F'+str(n).zfill(2);outputs.append({'fault':f,'id':id,'observer':obs,**z})
   if z['notice']:cover[id]|=1<<(n-1);count[f]+=1;witness.setdefault(f,{'id':id,'observer':obs,**z})
 U=0
 for m in cover.values():U|=m
 print('faults noticed',U.bit_count(),'of25, cells',len(outputs));assert U.bit_count()==25
 opt=optimum(cover,U);protected=sorted(id for id in cover if id.endswith('-N'));pr=optimum(cover,U,protected);(W/'fault-results.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in outputs));(W/'fault-summary.json').write_text(json.dumps({'fault_counts':dict(count),'first_witness':witness,'cover':{id:['F'+str(j+1).zfill(2) for j in range(25) if m>>j&1] for id,m in cover.items()},'minimum':opt,'minimum_normal_protected':pr},indent=2)+'\n');print('minimum',opt);print('protected',pr)
if __name__=='__main__':main()
