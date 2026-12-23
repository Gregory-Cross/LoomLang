"""Post-cover. Hypothetical independent first-visible effects, not executable independent evaluator mutations."""
import pathlib,json,sys,collections
q=pathlib.Path(sys.argv[1]);out=q/'delivery';manifest=json.loads((out/'minimum-set/expected.json').read_text())
hits={str(i):[] for i in range(1,21)}
names=['AND remove top overlap bit','OR truncate shorter width','XOR substitute OR','XOR equal values reuse zero name','SHL zero amount shifted by one','SHL amount reduced modulo eight','SHR far emits one','SHR rounded up','SHL zero emits unjustified copy range','MUL discard carry above max width','MUL gamma uses max not R','MUL construction max operand width','DIVMOD exact equality loses quotient unit','DIVMOD reversed remainder subtraction','DIVMOD swapped tuple slots','DIVMOD remainder formed before quotient','DIVMOD zero wrongly nonzero T','MUL wrong-kind fresh none','MUL underfunded work still sizes','DIVMOD construction failure keeps hold']
def b(v):return max(1,v.bit_length())
def unpack(v):return int(v[2][::-1],2) if isinstance(v,list) and v[0]=='natural' else v
for d in manifest:
 doc=json.loads((out/'minimum-set/documents'/d['document']).read_bytes())
 if doc['program']['definitions']['d']['sites']['r'][0]!='prim':continue
 pool={k:unpack(v) for k,v in doc['pool'].items()}
 sites=doc['program']['definitions']['d']['sites']
 # model-predicted operands need role from the actual event source; use header refs; nested formed names may map via stage
 for a in d['records']:
  rows=[json.loads(l) for l in (out/'minimum-set/records'/a['file']).read_text().splitlines()]
  vals=dict(pool)
  def key(x):return json.dumps(x,sort_keys=True)
  vals={key(k):v for k,v in vals.items()};vals[key(['canonical','natural-zero'])]=0
  for ev in rows:
   op=ev.get('event')
   if op not in ('and','or','xor','shl','shr','mul','divmod'):continue
   fs={f['phase']:f for f in ev['fragments']}
   if not ev.get('source',{}).get('operands'):continue
   rr=[r['reference'] for r in ev['source']['operands']]
   x,y=[vals.get(key(r)) for r in rr]
   quote=fs.get('Quote',{});price=quote.get('e4_price',{});stage=fs.get('Stage',{})
   found=[]
   if type(x)==type(y)==int:
    if op=='and' and stage and (x&y)&(1<<(min(b(x),b(y))-1)):found.append(1)
    if op=='or' and stage and (x|y)>>min(b(x),b(y)):found.append(2)
    if op=='xor' and stage and x&y:found.append(3)
    if op=='xor' and stage and x==y:found.append(4)
    if op=='shl' and stage and y==0 and x:found.append(5)
    if op=='shl' and stage and y>=8 and x:found.append(6)
    if op=='shr' and stage and y>=b(x):found.append(7)
    if op=='shr' and stage and 0<y<=4096 and x%(1<<y):found.append(8)
    if op=='shl' and stage and x==0 and y:found.append(9)
    if op=='mul' and stage and b(x*y)>max(b(x),b(y)):found.append(10)
    if op=='mul' and 'gamma' in price and x is not None:found.append(11)
    if op=='mul' and stage and b(x*y)!=max(b(x),b(y)):found.append(12)
    if op=='divmod' and stage and y and x>=y and x%y==0:found.append(13)
    if op=='divmod' and stage and y and x%y!=y-x%y:found.append(14)
    if op=='divmod' and stage and len(set(map(key,stage.get('slots',[]))))>1:found.append(15)
    if op=='divmod' and stage and y and 'natural_stages'in stage:found.append(16)
    if op=='divmod' and y==0 and price.get('T')==0:found.append(17)
    if op=='mul' and ev['phase']=='WorkCheck' and ev['deficits'][0]>0:found.append(19)
    if op=='divmod' and ev['phase']=='ConstructionCheck' and 'Release'in fs:found.append(20)
   elif op=='mul' and stage and stage.get('reference')==['builtin','none']:found.append(18)
   for i in found:hits[str(i)].append({'document':d['document'],'policy':a['policy'],'observer':a['observer'],'site':ev['site'],'phase':ev['phase'],'x':x,'y':y})
   if stage and 'natural'in stage:vals[key(stage['reference'])]=stage['natural']
   for n in stage.get('natural_stages',[]):vals[key(n['reference'])]=n['natural']
res=[dict(n=i,hypothesis=names[i-1],hits=hits[str(i)])for i in range(1,21)]
(out/'MINIMUM-BLIND-SCORE.json').write_text(json.dumps(res,indent=2)+'\n')
print('blind witnessed',sum(bool(r['hits'])for r in res),'missed', [r['n'] for r in res if not r['hits']])
