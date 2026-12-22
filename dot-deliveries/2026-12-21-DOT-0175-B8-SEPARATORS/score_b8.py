#!/usr/bin/env python3
import csv, hashlib, json, re, sys, time
from pathlib import Path
from collections import Counter
from b8_model import parse,run,ReachedSelection,bits
O=Path(__file__).resolve().parent
PIN='c951da7fc4994818d94298b0dccbdc467b598026'
OBS=['ordinary','linked-exact']
def rows(path):return list(csv.DictReader((O/path).open(),delimiter='\t'))
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))
def write(p,o):
 (O/p).write_text(dump(o)+'\n',encoding='utf-8')
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
def scope(r):return (r['projection'] if 'projection'in r else {'preentry_report':r['report']})
def no_exact(o):return {k:v for k,v in o.items() if k!='purchased'}
def one (a,b,p=''):
 if a==b:return None
 if type(a)!=type(b):return {'field':p or '/', 'baseline':a,'altered':b}
 if isinstance(a,dict):
  for k in sorted(a.keys()|b.keys(),key=lambda k:(k=='purchased',k)):
   q=p+'/'+k
   if k not in a or k not in b:
    return {'field':q,'baseline':a[k] if k in a else {'absent':True},'altered':b[k] if k in b else {'absent':True}}
   n=one(a[k],b[k],q)
   if n:return n
 if isinstance(a,list):
  for i,(x,y) in enumerate(zip(a,b)):
   d=one(x,y,f'{p}/{i}')
   if d:return d
  return {'field':p+'/#length','baseline':len(a),'altered':len(b)}
 return {'field':p,'baseline':a,'altered':b}
def private(d):return {k:v for k,v in d.items() if k!='projection' and k!='tags'}
def k(r):return dump([r['program'],r['map'],r['offers'],r['schedule'],r['selection'],sorted(r['grant'].items())])
def center(domain,n):
 for v in (n-1,n,n+1):
  if v>=0:domain.add(v)
def directory_root(arg):return Path(arg).resolve()
def sample(d):return d.get('projection',{}).get('purchased')
def audit_basis(M,fixed):
 def o(key):return fixed[key][0]
 def x(key):return fixed[key][1]
 for row,r in fixed.items():
  assert no_exact(scope(r[1]))==scope(r[0]),row
  if 'report' in r[1]:assert 'projection' not in r[0] and 'projection' not in r[1]
  else:
   assert 'purchased' in r[1]['projection'] and 'purchased' not in r[0]['projection']
   w,c=[M[3][row]['grant'][a] for a in ('W','C')]
   assert [i+j for i,j in zip(r[1]['final_available'],r[1]['prefix_paid'])]==[w,c]
   if not any(q['site']=='n0' and q['visit']==1 for q in r[1]['commits']):
    assert sample(x(row))=={'debit':[0,0],'available':r[1]['final_available']}
   else:
    q=next(q for q in r[1]['commits'] if q['site']=='n0' and q['visit']==1)
    assert sample(x(row))=={'debit':q['debit'],'available':q['after']}
 assert o('G07')['projection']['stop']['cause']=='work'
 assert o('G07')['attempts'][-1]['deficits']=={'W':8,'C':1}
 assert sample(x('G11'))=={'debit':[8,3],'available':[0,0]}
 assert sample(x('G20'))=={'debit':[68,7],'available':[0,0]}
 assert sample(x('G28'))=={'debit':[68,7],'available':[1,3]} and o('G28')['attempts'][-1]['site']=='n6'
 assert o('G30')['attempts'][-1]['site']=='n4' and o('G30')['projection']['stop']['cause']=='construction'
 assert sample(x('G32'))=={'debit':[0,0],'available':[4093,7]}
 assert sample(x('G33'))=={'debit':[68,7],'available':[4025,0]}
 assert sample(x('G40'))=={'debit':[25,2],'available':[0,1]}
 assert sample(x('G51'))=={'debit':[364,2],'available':[7825,1]}
 assert o('G47')['projection']['return']==M[0]['u1'].public()
 assert o('G48')['projection']['return']==M[0]['u0'].public()
 assert o('G12')['report']['alternatives'][0]['kind']=='admission'
 assert o('G13')['report']['alternatives'][0]['kind']=='configuration'

def main(source):
 guard=json.loads((O/'FREEZE.json').read_text())
 for name,expected in guard['files'].items():
  if hash_bytes((O/name).read_bytes())!=expected:raise ValueError('freeze mismatch '+name)
 bindings=json.loads((O/'INPUT_BINDINGS.json').read_text())
 for x in bindings:
  if hash_bytes((source/Path(x['path']).name).read_bytes())!=x['sha256']:raise ValueError('source mismatch '+x['path'])
 clauses=rows('CLAUSES.tsv');variants=rows('ALTERNATIVES.tsv')
 assert len(variants)<=128 and len(variants)==len({a['id'] for a in variants})
 assert len(clauses)==len({a['id'] for a in clauses})
 for a in clauses:
  s=(source/a['source']).read_text().splitlines();i=int(a['line'])
  assert 1<=i<=len(s) and s[i-1].strip()
  assert set(a['alternative'].split('|'))<=({'—'}|{v['id'] for v in variants}),a
 M=parse(source/'CASES-DIVMOD-COMPARE.md')
 case_rows=M[3]
 fixed={key:[run(M,r,o) for o in OBS] for key,r in case_rows.items()}
 assert len(fixed)==51
 audit_basis(M,fixed)
 altflags={};mutresults={};counts={}
 for v in variants:
  m=v['id']; flags={}; rows_found={}
  for gid,r in case_rows.items():
   A,B=fixed[gid]
   ua,ub=(run(M,r,o,m) for o in OBS)
   x,y=scope(A),scope(B);u,w=scope(ua),scope(ub)
   a=one(x,u);b=one(y.get('purchased',{}),w.get('purchased',{}),'/purchased') if 'projection' in B and 'projection' in ub else None
   p=one(private(A),private(ua)) if not a else None
   flags[gid]='OX' if a and b else 'O' if a else 'X' if b else 'P' if p else '.'
   if a or b or p:rows_found[gid]={z:q for z,q in zip(('ordinary','additional_exact','private'),(a,b,p)) if q}
  altflags[m]=flags;mutresults[m]=rows_found;counts[m]=dict(Counter(flags.values()))
 matrix={}
 for a in clauses:
  scope_tags=set(a['tag'].split('|')); mm=a['alternative'].split('|')
  matched={gid:(['-' if not scope_tags.intersection(A['tags']) and 'T0' not in scope_tags else 
                 ('R' if m=='—' or altflags[m][gid]=='.' else altflags[m][gid]) for m in mm])
              for gid,(A,_) in fixed.items()}
  matrix[a['id']]={'alternatives':mm,'row_order':list(fixed),'codes':['/'.join(v) if len(v)>1 else v[0] for v in matched.values()]}
 # Derive and write axis choices independently of competing rules.
 thresholds={}; candidates={}; generated=0
 for gid,r in case_rows.items():
  g=r['grant']
  if set(g)!=set('WC'):opts=[g];thr={'original':g,'unchanged_incomplete':True}
  else:
   W={0,g['W']};C={0,g['C']};hi={**r,'grant':{'W':10**9,'C':10**9}}; basis=[]
   if all(h in M[1][r['map']] for h in r['offers']):
    b=run(M,hi,'ordinary')
    reaches=[rec for rec in b['reached'] if rec[:2]==r['selection'][1:]]
    assert len(reaches)==1
    rr=reaches[0][-1]
    try:run(M,hi,'ordinary',threshold_probe=True);raise AssertionError('selected quote unattained')
    except ReachedSelection as e:pw,pc,nw,nc=e.args[0]
    basis=[('enter',1,0),('reach occurrence',10**9-rr[0],10**9-rr[1]),('reach selected quote',pw,pc),('pay selected',pw+nw,pc+nc)]
    for why,w,c in basis:center(W,w);center(C,c)
   thr={'original':g,'centers':basis,'W':sorted(W),'C':sorted(C)}
   if len(W)>16 or len(C)>16:raise ValueError('CAPPED axis choices '+gid)
   opts=[{'W':w,'C':c} for w,c in itertools.product(sorted(W),sorted(C))]
  thresholds[gid]=thr
  for gg in opts:
   generated+=1
   z={**r,'grant':gg}
   kk=k(z)
   if kk not in candidates:candidates[kk]=[z,[]]
   candidates[kk][1].append(gid)
 if generated>51*16*16:raise ValueError('CAPPED candidate count')
 def order(pair):
  r,keys=pair;g=r['grant']; bad=set(g)!=set('WC')
  return (M[2][r['program']]['nodes'],10**18 if bad else sum(g.values()),g.get('W',10**18),r['program'],keys[0])
 labels=sorted(candidates.values(),key=order)
 write('THRESHOLDS.json',{'axis_cap':16,'raw_candidate_labels':generated,'canonical_candidates':len(labels),'rule':'enter, selected reach, selected quote, selected pay; +/-1 around supplied centers','rows':thresholds})
 survivors=[m for m,cs in counts.items() if not (cs.get('O',0)+cs.get('OX',0)+cs.get('X',0))]
 armed=set(survivors); certificates={}; prefix={m:hashlib.sha256() for m in survivors};private_count=Counter()
 for i,(r,keys) in enumerate(labels):
  if not armed:break
  for j,ob in enumerate(OBS):
   b=run(M,r,ob)
   for m in sorted(armed):
    a=run(M,r,ob,m)
    d=one(scope(b),scope(a))
    if d:
     certificates[m]={
      'result':'separator','candidate_rank':i+1,'observer_index':j,
      'earlier_comparisons':2*i+j,'earlier_equal_digest':prefix[m].hexdigest(),
      'start':{k:v for k,v in r.items() if k not in ('key','line')},'source_keys':keys,
      'program_sites':M[2][r['program']], 'baseline':scope(b),'altered':scope(a),'first_difference':d}
     armed.remove(m)
    else:
     p=private(b)!=private(a)
     private_count[m]+=p
     prefix[m].update((dump([i+1,j,k(r),scope(b),p])+'\n').encode())
 for m in armed:
  certificates[m]={'result':'finite exhaustion','earlier_comparisons':2*len(labels),'earlier_equal_digest':prefix[m].hexdigest(),
                   'private_difference_count':private_count[m],'minimum_private_measurement':'Collect phase/access/origin trace outside purchased projections; projection equality is not a universal theorem.' if private_count[m] else 'No difference in exported private trace over this family; no global equivalence claim.'}
 # Three controls deliberately compare exported evidence rather than running real implementation.
 controls={}
 reduced={gid:a for gid,a in fixed.items() if gid!='G07'}
 controls['remove_distinguishing_row']={'detected':list(reduced)!=list(case_rows),'row':'G07','role':'both positive deficits; CONSTRUCTION_FIRST selects construction'}
 changed=dict(scope(fixed['G04'][1]));changed['purchased']=dict(changed['purchased']);changed['purchased'].pop('debit')
 controls['erase_purchased_debit']={'detected':one(scope(fixed['G04'][1]),changed) is not None,'difference':one(scope(fixed['G04'][1]),changed)}
 forced={**case_rows['G13'],'grant':{'W':0,'C':3}}
 controls['missing_grant_as_zero']={'detected':scope(fixed['G13'][0])!=scope(run(M,forced,'ordinary')),
  'difference':one(scope(fixed['G13'][0]),scope(run(M,forced,'ordinary')))}
 assert all(c['detected'] for c in controls.values())
 write('FIXED.json',{'observations':OBS,'starts':case_rows,'cases':fixed,
                     'counts':dict(Counter(('report:'+d[0]['report']['alternatives'][0]['kind']) if 'report'in d[0] else 'return' if 'return' in d[0]['projection'] else d[0]['projection']['stop']['kind']+':'+d[0]['projection']['stop']['cause'] for d in fixed.values()))})
 write('MATRIX.json',{'legend':{'-':'absent premise','R':'reached only','P':'private difference','O':'ordinary or preentry report difference','X':'additional exact difference','OX':'both'},'clauses':matrix,'alternative_flags':altflags,'first_differences':mutresults,'counts':counts})
 write('MINIMAL.json',{'order':['reachable syntax nodes','W+C','W','program','first source row','observer ordinary then linked-exact'],'candidate_count':len(labels),'rows_without_fixed_public_distinction':survivors,'certificates':certificates,'controls':controls})
 print(dump({'clauses':len(clauses),'alternatives':len(variants),'base_observations':102,'fixed_mutant_observations':102*len(variants),'raw_candidates':generated,'unique_candidates':len(labels),
        'max_axis':max(max(len(x.get('W',[])),len(x.get('C',[]))) for x in thresholds.values()),'minimized_found':sum(x['result']=='separator' for x in certificates.values()),'exhausted':len(armed),'surviving_fixed':survivors,
        'counts':json.loads((O/'FIXED.json').read_text())['counts'],'max_occurrences':max(len(d[0]['reached']) for d in fixed.values()),'controls':len(controls)}))
if __name__=='__main__':main(Path(sys.argv[1]))
