"""Compare independent models, static document checks, and isolated paper contrasts."""
import hashlib,json
from collections import Counter
from pathlib import Path
import model_a,model_b
D=Path(__file__).resolve().parent
def tree(x):return tuple(map(tree,x)) if isinstance(x,list) else x
def static(d):
 defs=d['program']['definitions'];choices={'option':2,'order':3,'truth':2,**dict(d['declarations'])}
 assert set(d)=={'batch','start','context','pool','admissions','offered','grant','declarations','program','selection','builtin_pool'}
 assert list(d['grant'])==['W','C'] and all(type(x)==int and x>=0 for x in d['grant'].values())
 assert d['context']['descriptors']['profile']=='a3b-pair' and d['context']['schedule']=='no-external-interruption'
 assert d['selection']==['main','entry',1] and d['program']['entry']=='main' and len(defs['main']['parameters'])==1 and 'root' in defs['main']
 seen={}
 for k,p in d['pool'].items():
  if type(p)==int:assert p>=0;v=p
  elif p[0]=='tuple':v=('tuple',*(seen[a] for a in p[1]))
  else:
   assert p[0]=='case' and p[2]==choices[p[1]] and 0<=p[3]<p[2]
   v=('case',p[1],p[3],seen[p[4]])
  assert v not in seen.values();seen[k]=v
 assert all(k in seen for k in d['builtin_pool']+list(d['admissions'].values()))
 assert len(d['offered'])==1 and d['offered'][0] in d['admissions']
 assert [seen[k] for k in d['builtin_pool']]==[('tuple',),('case','option',0,('tuple',))]
 totals=Counter()
 for name,df in defs.items():
  assert len(df['parameters'])==len(set(df['parameters']))>0 and not set(df['parameters'])&set(df['sites'])
  for k in [name,*df['parameters'],*df['sites']]:assert k and '.' not in k and k!='entry'
  reached=set()
  def pat(p):
   if p[0]=='var':assert p[1] and '.' not in p[1];return [p[1]]
   assert p[0]=='con' and p[1] in choices and 0<=p[2]<choices[p[1]] and len(p[3])<=1
   return [x for q in p[3] for x in pat(q)]
  def walk(s,env):
   assert s not in reached and s in df['sites'];reached.add(s);totals['sites']+=1
   n=df['sites'][s];k=n[0]
   if k=='literal':assert n[1] in seen;return
   if k=='local':assert n[1] in env;return
   if k=='let':walk(n[1],env);walk(n[2],env|{name+'.'+s});return
   if k=='case':
    assert n[1] in choices and 0<=n[2]<choices[n[1]];walk(n[3],env);return
   if k=='case_of':
    walk(n[1],env);assert n[2] in choices
    nums=[j for j,b in n[3]];assert len(nums)==len(set(nums)) and all(0<=j<choices[n[2]] for j in nums)
    assert n[4]!=None or len(nums)==choices[n[2]]
    for i,(j,b) in enumerate(n[3]):walk(b,env|{name+'.'+s+'.b'+str(i)})
    if n[4]!=None:walk(n[4],env)
    return
   if k=='call':
    assert n[1] in defs and len(n[2])==len(defs[n[1]]['parameters'])>0
    totals['calls']+=1;totals['arg_sites']+=len(n[2]);kids=n[2]
   else:assert k=='tuple';kids=n[1]
   for q in kids:walk(q,env)
  if 'root' in df:walk(df['root'],{name+'.'+p for p in df['parameters']})
  else:
   assert df['rules']
   for i,rule in enumerate(df['rules']):
    assert len(rule['patterns'])==len(df['parameters'])
    names=[x for p in rule['patterns'] for x in pat(p)]
    assert len(names)==len(set(names));walk(rule['body'],{name+'.r'+str(i)+'.'+x for x in names})
  assert set(df['sites'])==reached
 return totals
def alter_match(rules,args,mode):
 # Counterfactual mathematical heads only; never execute the changed body.
 order=range(len(rules)-1,-1,-1) if mode=='reversed' else range(len(rules))
 result=[]
 for i in order:
  binds=[];miss=None
  for pos,(p,x) in enumerate(zip(rules[i]['patterns'],args),1):
   depth=0
   while True:
    if p[0]=='var':binds.append([p[1],x]);break
    if mode=='shallow' and depth>0:break
    if type(x)==int or x[0]!='case':miss=[pos,depth,'not-case'];break
    if x[1]!=p[1]:miss=[pos,depth,'other-choice'];break
    if x[2]!=p[2]:miss=[pos,depth,'other-alternative'];break
    if not p[3]:
     if mode=='empty-fails' or (mode!='ignore-empty' and x[3]!=('tuple',)):miss=[pos,depth,'nonempty-payload']
     break
    p=p[3][0];x=x[3];depth+=1
   if miss:break
  result.append([i,miss,binds])
  if not miss:return i,result
 return None,result
def faults(d,a):
 found=set();incoming={}
 for r in a['trace']:
  if r[0]!='M':continue
  _,caller,site,visit,act,depth,target,status,raw,attempts,chosen,paid=r
  args=tree(raw);rules=d['program']['definitions'][target]['rules']
  if status=='unreached':
   # The extra matcher attempt (at least one) would have no right to exist.
   assert rules;found.add('10_match_before_payment');continue
  new,dep,kind=status
  base=json.loads(json.dumps([chosen,attempts]))
  for mode,tag in [('reversed','01_reverse_written_order'),('shallow','02_shallow_pattern'),('ignore-empty','04_ignore_empty_payload'),('empty-fails','05_reject_empty_payload')]:
   alt=json.loads(json.dumps(alter_match(rules,args,mode)))
   if alt!=base:found.add(tag)
  if chosen is not None:
   stale={x:y for z in attempts[:-1] for x,y in z[2]}
   current=dict(attempts[-1][2])
   if any(x in stale and stale[x]!=y for x,y in current.items()):found.add('03_keep_rejected_bindings')
  if len(args)>1 and args!=args[::-1]:
   alt=json.loads(json.dumps(alter_match(rules,args[::-1],'normal')))
   if alt!=base or chosen is None:found.add('06_reverse_argument_vector')
  if kind=='jump':
   prev=incoming[caller,act]
   alt=json.loads(json.dumps(alter_match(rules,prev,'normal')))
   if alt!=base or prev!=args:found.add('07_stale_jump_vector')
  incoming[target,new]=args
  found.add('08_duplicate_body_entry_fee')
 if 'failure' in a['terminal']:found.add('09_replace_failure_by_none')
 return found
def main():
 inp=json.loads((D/'INPUT_BINDINGS.json').read_bytes());src=D.parent/'inputs'
 for r in inp['files']:assert hashlib.sha256((src/r['path']).read_bytes()).hexdigest()==r['sha256']
 lines=(D/'STARTS.jsonl').read_bytes().splitlines(keepends=True);index=json.loads((D/'START-INDEX.json').read_text())
 assert len(lines)==len(index)==100
 sums=Counter();families={};faultmap={};answer=[]
 for line,ix in zip(lines,index):
  assert hashlib.sha256(line).hexdigest()==ix['sha256'] and len(line)==ix['bytes'];d=json.loads(line)
  sums.update(static(d));a=model_a.run(d);b=model_b.run(d)
  if a!=b:
   (D/'DISAGREEMENT-A.json').write_text(json.dumps(a,indent=2,ensure_ascii=False)+'\n')
   (D/'DISAGREEMENT-B.json').write_text(json.dumps(b,indent=2,ensure_ascii=False)+'\n')
   raise AssertionError(d['start'])
  typ=next(k for k in ('result','failure','stop') if k in a['terminal'])
  assert typ==('result' if ix['family'].startswith('S') else 'stop' if ix['family']=='F8' else 'failure')
  sums[typ]+=1;sums['paid']+=a['events_paid'];sums['work']+=a['paid'][0];sums['construction']+=a['paid'][1];sums['lines']+=len(a['trace'])
  for k,c in a['counts'].items():sums[k]+=c
  calls=[r for r in a['trace'] if r[0]=='M']
  sums['match_records']+=len(calls);sums['attempted_heads']+=sum(len(r[9]) for r in calls)
  sums['unreached_match']+=sum(r[7]=='unreached' for r in calls)
  sums['jumps']+=sum(isinstance(r[7],list) and r[7][2]=='jump' for r in calls)
  fam=families.setdefault(ix['family'],Counter());fam[typ]+=1;fam['paid']+=a['events_paid'];fam['work']+=a['paid'][0];fam['construction']+=a['paid'][1];fam['heads']+=sum(len(r[9]) for r in calls)
  if ix['family']=='F3':assert any(r[0]=='A-enter' for r in a['trace']) and not any(r[0]=='A-select' for r in a['trace'])
  if ix['family']=='F4':assert not any(r[0]=='L' for r in a['trace'])
  if ix['family']=='F6':assert calls[-1][8][0][2]==1 and calls[-1][7][2]=='jump'
  if ix['family']=='F7':args=a['terminal']['failure']['payload']['arguments'];assert len(args)==2 and args[0]==args[1]
  if ix['family']=='F8':assert calls[-1][7]=='unreached' and not calls[-1][9]
  for f in faults(d,a):faultmap.setdefault(f,[]).append(d['start'])
  answer.append(dict(**a,family=ix['family']))
 assert sums['result']==60 and sums['failure']==35 and sums['stop']==5 and len(faultmap)==10
 print(json.dumps(dict(counts=sums,families=families),indent=2))
 print('fault counts',json.dumps({k:len(v) for k,v in sorted(faultmap.items())}))
 # Keep one logical doc and answer per line. Chunk only if actual byte cap requires.
 raw=[(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode() for x in answer]
 chunks=[];cur=b'';idx=[];ansindex=[]
 for a,r in zip(answer,raw):
  if len(cur)+len(r)>240000:chunks.append(cur);cur=b''
  ansindex.append({'id':a['start'],'file':'ANSWERS-%02d.jsonl'%(len(chunks)+1),'line':cur.count(b'\n')+1,'bytes':len(r),'sha256':hashlib.sha256(r).hexdigest()});cur+=r
 if cur:chunks.append(cur)
 for i,c in enumerate(chunks,1):(D/('ANSWERS-%02d.jsonl'%i)).write_bytes(c)
 (D/'ANSWER-INDEX.json').write_text(json.dumps(ansindex,indent=2)+'\n')
 (D/'RESULTS.json').write_text(json.dumps(dict(counts=sums,families=families),indent=2)+'\n')
 (D/'FAULTS.json').write_text(json.dumps(dict(sorted(faultmap.items())),indent=2)+'\n')
 print('all 100 complete normalized lines agree, files',len(chunks),'; start bytes',sum(map(len,lines)),'; answer bytes',sum(map(len,raw)))
if __name__=='__main__':main()
