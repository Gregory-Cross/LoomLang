"""Frozen panel: compare two evaluators event-by-event; audit structural shape and ledgers."""
import hashlib,json,collections,pathlib
import model_a,model_b
P=pathlib.Path(__file__).resolve().parent
def compact(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n'
def sha(b):return hashlib.sha256(b).hexdigest()
def verify_inputs():
 q=json.loads((P/'INPUT_BINDINGS.json').read_text())
 assert q==json.loads((P.parent/'public-inputs.json').read_text())
 for r in q['files']:assert sha((P.parent/'inputs'/r['path']).read_bytes())==r['sha256']
 return len(q['files'])
def static(d):
 assert set(d)==set('batch start context pool admissions offered grant declarations program selection builtin_pool'.split())
 assert set(d['context'])==set('admission admission_map build descriptors export program schedule scope'.split())
 assert d['context']['descriptors']['profile']=='a3b-pair' and set(d['context']['schedule'])=={'selection','after','cause'}
 assert d['selection']==['main','entry',1] and len(d['offered'])==1
 pool=d['pool']
 def decode(k,path=()):
  assert k in pool and k not in path;v=pool[k];p=path+(k,)
  if type(v)==int:assert v>=0;return ('natural',v)
  if v[0]=='tuple':return ('tuple',tuple(decode(x,p) for x in v[1]))
  assert v[0]=='case' and v[1] in ('option','c') and v[2]==2 and 0<=v[3]<2
  return ('case',v[1],v[3],decode(v[4],p))
 assert len(set(decode(k) for k in pool))==len(pool)
 assert all(k in pool for k in d['builtin_pool']) and d['admissions'][d['offered'][0]] in pool
 defs=d['program']['definitions'];total=calls=positions=0
 assert d['program']['entry']=='main' and len(defs['main']['parameters'])==1 and 'root' in defs['main']
 for f,spec in defs.items():
  ps=spec['parameters'];sites=spec['sites'];seen=set();assert ps and len(set(ps))==len(ps) and set(ps).isdisjoint(sites)
  assert 'entry' not in sites and ('root' in spec)^('rules' in spec)
  def walk(o,scope):
   nonlocal total,calls,positions
   assert o in sites and o not in seen;seen.add(o);total+=1
   n=sites[o];k=n[0]
   if k=='local':assert len(n)==2 and n[1] in scope
   elif k=='literal':assert len(n)==2 and n[1] in pool
   elif k=='call':
    assert n[1] in defs and n[2] and len(defs[n[1]]['parameters'])==len(n[2]);calls+=1;positions+=len(n[2])
    for x in n[2]:walk(x,scope)
   elif k=='case':assert n[1]=='c' and 0<=n[2]<2;walk(n[3],scope)
   elif k=='tuple':
    for x in n[1]:walk(x,scope)
   elif k=='case_of':
    assert n[2]=='c' and sorted(x[0] for x in n[3])==[0,1] and n[4] is None;walk(n[1],scope)
    for i,(_,x) in enumerate(n[3]):walk(x,scope|{f'{f}.{o}.b{i}'})
   else:raise AssertionError(n)
  if 'root' in spec:walk(spec['root'],{f'{f}.{p}' for p in ps})
  else:
   assert spec['rules']
   for ri,r in enumerate(spec['rules']):
    assert len(r['patterns'])==len(ps);names=[]
    for pat in r['patterns']:
     while pat[0]=='con':
      assert pat[1]=='c' and 0<=pat[2]<2 and len(pat[3])<=1
      if not pat[3]:break
      pat=pat[3][0]
     if pat[0]=='var':names.append(pat[1])
    assert len(set(names))==len(names)
    walk(r['body'],{f'{f}.r{ri}.{x}' for x in names})
  assert seen==set(sites)
 f,o,v=d['context']['schedule']['selection'];assert f in defs and v>0 and defs[f]['sites'][o][0] not in ('case_of','let')
 assert d['context']['schedule']['after'] in ('before-quote','hold','commit')
 return total,calls,positions
def ledger(d,answer):
 paid=0;balances=[d['grant'][k] for k in ('W','C')];matches=0;attempts=0;seen=set();sample=None
 events=collections.Counter()
 for x in answer['rows']:
  if x[0]=='event':
   assert x[10]==paid
   for a in x[11]:
    assert 0<a<=paid and a not in seen;seen.add(a)
   if x[13]=='before-quote':assert x[7] is None and x[8]==[0,0] and x[11]==[]
   elif x[13] in ('paid','commit'):
    assert x[7]==x[8];paid+=1;events[x[6]]+=1
   elif x[13]=='hold':assert x[8]==[0,0] and x[15]==[x[7]]
   else:
    assert x[13] in ('work','construction') and x[8]==[0,0]
    assert x[14]==[max(0,q-b) for q,b in zip(x[7],balances)]
   balances=[b-a for b,a in zip(balances,x[8])]
   assert x[9]==balances and min(balances)>=0
   if x[1:4]==d['selection'] and x[13] in ('paid','commit'):sample=[x[8],x[9]]
  if x[0]=='match':matches+=1;attempts+=len(x[9]);assert x[-1]==paid
 t=answer['terminal']
 assert t['paid']==paid and t['available']==balances and t['committed_pair']==[d['grant']['W']-balances[0],d['grant']['C']-balances[1]]
 assert answer['linked']==(sample if sample is not None else [[0,0],balances])
 if t['kind'] in ('interrupt','work','construction'):
  cuts=[x[1:] for x in answer['rows'] if x[0]=='subject-cut']
  assert cuts==[x[1:] for x in t['abstract_close'] if x[0]=='subject']
 if t['kind']=='interrupt':
  e=[x for x in answer['rows'] if x[0]=='event'][-1]
  assert e[13]==t['after'] and e[1:5]==t['site'] and e[1:4]==d['context']['schedule']['selection']
  assert not any(x[0]=='match' and x[1:5]==e[1:5] for x in answer['rows'])
  assert t['outstanding']==(e[7] if e[13]=='hold' else [0,0])
 return dict(paid=paid,match_records=matches,attempted_heads=attempts,by_kind=dict(events))
def main():
 print('input hashes:',verify_inputs())
 docs=[json.loads(x) for x in (P/'STARTS.jsonl').read_text().splitlines()]
 ix=json.load(open(P/'INDEX.json'))
 assert len(docs)==len(ix)==100
 assert len({(d['start'],sha(compact(d).encode())) for d in docs})==100
 stats=collections.Counter();totals=collections.Counter();arows=[];controls=[];rows=0;dem=[]
 for d,i in zip(docs,ix):
  assert d['start']==i['id']
  sites,calls,positions=static(d);totals.update(sites=sites,calls=calls,argument_positions=positions)
  a=model_a.run(d);b=model_b.run(d)
  assert a==b,(d['start'],a,b)
  k=ledger(d,a);totals.update(paid=k['paid'],match_records=k['match_records'],attempted_heads=k['attempted_heads'])
  t=a['terminal'];expected='interrupt' if i['group']!='C' or i['family']==1 else 'work' if i['family'] in (2,3) else 'construction'
  assert t['kind']==expected,(i,t)
  stats[t['kind']]+=1;rows+=len(a['rows'])
  ar=dict(id=d['start'],family=i,**a,counts=k);arows.append(ar)
  # Counterfactual same start with no schedule, used only to confirm family target.
  u=model_a.run(d,True);v=model_b.run(d,True);assert u==v,(d['start'],'control')
  expect0={'S':'return','U':'failure','C':'work' if i['family']<=3 else 'construction'}[i['group']]
  assert u['terminal']['kind']==expect0
  # S/U target occurs in the healthy trace, and U targets last paid call before failure.
  if i['group'] in ('S','U'):
   events=[x for x in u['rows'] if x[0]=='event' and x[1:4]==i['target']]
   assert len(events)==1 and events[0][13]=='paid'
   if i['group']=='U':
    assert u['terminal']['site'][:3]==i['target'] and len([x for x in u['rows'] if x[0]=='match' and x[1:4]==i['target']])==1
   else:
    assert all(x[10] is not None for x in u['rows'] if x[0]=='match')
  controls.append(dict(id=d['start'],terminal=u['terminal'],rows=len(u['rows'])))
  if i['variant']==1:
   dem.append(dict(id=d['start'],terminal=t['kind'],site=t['site'],paid=t['paid'],availability=t['available'],attempts=k['attempted_heads'],closure=t['abstract_close']))
 print('counts:',stats,'rows:',rows,'totals:',totals)
 assert stats=={'interrupt':84,'work':8,'construction':8}
 (P/'ANSWERS.jsonl').write_text(''.join(compact(x) for x in arows))
 (P/'CONTROLS.jsonl').write_text(''.join(compact(x) for x in controls))
 (P/'RESULTS.json').write_text(json.dumps(dict(primary=100,counterfactual=100,ends=stats,rows=rows,counts=totals,representatives=dem),indent=2)+'\n')
 print('PASS all 100 primary and 100 unscheduled controls; all event rows and terminal ledgers, static source and B08 normalizations compared')
if __name__=='__main__':main()
