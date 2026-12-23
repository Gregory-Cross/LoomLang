"""Compare frozen fresh-name author records to transcribed hand site/slot lists."""
import gzip,json,pathlib
S=pathlib.Path('../suite/set')
f=lambda k:['formed',k]
none=['builtin','none']
expect={
'names-of-a-length-the-document-has':[('d.a',None),('d.b',None),('d.x',[f(1),f(2)])],
'one-site-at-both-places-of-a-prim':[('d.b',None),('d.b',None),('d.x',None)],
'stop-commit-at-the-second-visit':[('f.y',['n']),('d.a',[f(1)]),('f.y',[f(2)])],
'get-inside-and-outside':[('d.x',['two','four',none,none,none])],
'names-of-tuples-with-the-same-parts-in-another-order':[('d.a',['n','m']),('d.b',['m','n']),('d.x',[f(1),f(2)])],
'contents-that-differ-in-one-point':[],
'prices-of-compare':[(f'd.{x}',[['builtin','empty-tuple']]) for x in 'abcef']+[('d.x',[f(k) for k in range(1,6)])],
'prices-of-length':[('d.a',None),('d.b',None),('d.x',[f(1),f(2),none,none])],
'prices-of-sub':[('d.'+x,None) for x in 'abce']+[('d.x',[f(k) for k in range(1,5)])],
'another-choice-over-the-empty-tuple-is-not-none':[('d.c1',[]),('d.c',[f(1)]),('d.x',[none,'z',f(2)])],
'case-numbers-are-compared-as-numbers':[('d.y',['n'])],
'wrong-kinds-in-compare':[('d.x',[none,none,none])],
'wrong-kinds-in-get':[('d.x',[none,none,none])],
'wrong-kinds-in-sub':[('d.x',[none,none,none])],
'names-of-values-in-the-document':[('d.a',None),('d.b',['two']),('d.c',[]),('d.e1',[]),('d.e',[f(4)]),('d.g',None),('d.x',[f(1),f(2),f(3),f(5),f(6)])],
'names-of-formed-values-in-analysis-and-rules':[('d.y1',['one']),('d.y',[f(1)]),('d.z4',['one']),('d.z1',[f(3)])],
'stop-commit-at-an-add-with-its-exact-price':[('d.n0',None)]}
seen={};total=0
for l in gzip.open(S/'records-frozen.jsonl.gz','rt'):
 n,o,t=json.loads(l)
 if n not in expect:continue
 rs=[json.loads(q) for q in t.split('\n') if q]
 def contains_key(x,k):
  if isinstance(x,dict):return k in x or any(contains_key(v,k) for v in x.values())
  if isinstance(x,list):return any(contains_key(v,k) for v in x)
  return False
 assert not contains_key(rs,'interned')
 vals=[]
 for r in rs:
  if r.get('kind')!='private-event':continue
  for q in r['fragments']:
   if q.get('phase')!='Commit':continue
   p=q.get('publication',{});ref=p.get('reference')
   if isinstance(ref,list) and ref[:1]==['formed'] and r['event'] in ('add','sub','compare','length','tuple','case'):
    vals.append((r['site'],ref,p.get('slots')))
 expected=[(site,f(i),sl) for i,(site,sl) in enumerate(expect[n],1)]
 assert vals==expected,(n,o,vals,expected)
 seen[n,o]=1;total+=len(vals)
 print(json.dumps({'name':n,'observer':o,'formation_sites_references_slots':vals,'interned_present':False,'agree':True},ensure_ascii=False))
assert len(seen)==2*len(expect)
print('PASS documents',len(expect),'observers',len(seen),'formation publications',total)
