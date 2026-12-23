import pathlib,random,json,sys,subprocess,hashlib,collections,gzip,base64
import blind
P=pathlib.Path(__file__).resolve().parent;R=P.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def draws():
 rng=random.Random(406)
 for i in range(3000):
  prof=rng.choice(['a3a-pair','a3b-pair']);d={'batch':'Draw406','start':str(i),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':prof},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'h':'n1'},'pool':{'n0':0,'n1':1,'n2':2,'n3':3,'e':['tuple',[]],'a':['case','a',2,0,'n2'],'t':['tuple',['n1','n2']]},'builtin_pool':['e'],'declarations':[['a',2]],'offered':['h'],'grant':{'W':rng.randrange(0,100),'C':rng.randrange(0,9)},'program':{'entry':'d','definitions':{}},'selection':['d','entry',1]}
  d['admissions']['h']=rng.choice(list(d['pool']))
  defs=d['program']['definitions'];sites={};defs['d']={'parameters':['p'],'root':'z0','sites':sites}
  def expr(depth,env):
   n='z'+str(len(sites));sites[n]=None
   kinds=['local','literal']
   if depth:kinds+=['tuple','case','prim','length','get','let','call']+(['case_of'] if prof=='a3b-pair' else [])
   k=rng.choice(kinds)
   child=lambda:expr(depth-1,env)
   if k=='local':x=[k,rng.choice(env)]
   elif k=='literal':x=[k,rng.choice(list(d['pool']))]
   elif k=='tuple':x=[k,[child() for _ in range(rng.randrange(3))]]
   elif k=='case':x=[k,'a',rng.randrange(2),child()]
   elif k=='prim':x=[k,rng.choice(['add','sub','compare']),[child(),child()]]
   elif k=='length':x=[k,child()]
   elif k=='get':x=[k,child(),child()]
   elif k=='let':x=[k,child(),expr(depth-1,env+['d.'+n])]
   elif k=='call':x=[k,'f',[child()]]
   else:x=[k,child(),'a',[[0,expr(depth-1,env+['d.'+n+'.b0'])]],child()]
   sites[n]=x;return n
  expr(rng.randrange(1,4),['d.p'])
  if any(x[0]=='call' for x in sites.values()):
   if prof=='a3b-pair' and rng.randrange(2):defs['f']={'parameters':['p'],'rules':[{'patterns':[['con','a',rng.randrange(2),[['var','x']]]],'body':'r'}]+([{'patterns':[['var','y']],'body':'s'}] if rng.randrange(2) else []),'sites':{'r':['local','f.r0.x']}}
   else:defs['f']={'parameters':['p'],'root':'r','sites':{'r':['local','f.p']}}
   if 'rules'in defs['f'] and len(defs['f']['rules'])>1:defs['f']['sites']['s']=['local','f.r1.y']
  priced=[['d','entry',1]]+[[dn,o,1] for dn,f in defs.items() for o,x in f['sites'].items() if x[0] not in ('let','case_of')]
  d['selection']=rng.choice(priced)
  if rng.randrange(4)==0:d['context']['schedule']={'selection':rng.choice(priced),'after':rng.choice(['hold','commit','before-quote']),'cause':'draw'}
  if i%37==0:d['grant'].pop('C')
  if i%41==0:d['extra']=0
  if i%43==0:d['selection']=['d','missing',0]
  yield d
def inputs():
 for d in json.load(open(R/'inputs/reference/ocaml/a3b-program-starts.json')):yield 'stored',d
 for d in draws():yield 'drawn',d
def freeze():
 with open(P/'EXPECTED.jsonl','w') as f:
  for group,d in inputs():
   raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
   for o in ['ordinary','linked-exact']:
    rc,b=blind.evaluate(raw,o);f.write(json.dumps(dict(group=group,start=d['start'],observer=o,input_sha256=sha(raw),rc=rc,sha256=sha(b),bytes=len(b)),sort_keys=True)+'\n')
def run():
 expected=iter(open(P/'EXPECTED.jsonl'));counts=collections.Counter();first={}
 with open(P/'COMPARISON.jsonl','w') as out:
  for group,d in inputs():
   raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
   for o in ['ordinary','linked-exact']:
    e=json.loads(next(expected));assert e['input_sha256']==sha(raw)
    rc,b=blind.evaluate(raw,o);assert (rc,sha(b))==(e['rc'],e['sha256'])
    try:r=subprocess.run([str(R/'build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=5)
    except subprocess.TimeoutExpired:counts[group,'timeout']+=1;continue
    status='equal' if (rc,b)==(r.returncode,r.stdout) else 'refusal-disagreement' if rc!=r.returncode else 'record-disagreement'
    counts[group,status]+=1
    row=dict(e,actual_rc=r.returncode,actual_sha256=sha(r.stdout),actual_bytes=len(r.stdout),status=status)
    if status!='equal':
     a=b.splitlines();z=r.stdout.splitlines();diff=next((i for i,(p,q) in enumerate(zip(a,z)) if p!=q),min(len(a),len(z)))
     key=status
     if rc==r.returncode==0 and diff<len(a) and diff<len(z):
      aa=json.loads(a[diff]);zz=json.loads(z[diff]);keys=[k for k in sorted(aa.keys()|zz.keys()) if aa.get(k)!=zz.get(k)];key+= ':'+str(aa.get('event',aa.get('transition',aa.get('kind'))))+':'+','.join(keys)
     row['difference']=key;row['first_line']=diff+1
     if key not in first or len(raw)<first[key]['size']:
      first[key]=dict(size=len(raw),document=d,observer=o,blind=a[diff].decode() if diff<len(a) else None,reference=z[diff].decode() if diff<len(z) else None,stderr=r.stderr.decode(errors='replace'))
    out.write(json.dumps(row,sort_keys=True)+'\n')
 json.dump(first,open(P/'DIFFERENCES.json','w'),ensure_ascii=False,indent=2,sort_keys=True)
 print(dict(counts));print('categories',len(first))
if __name__=='__main__':globals()[sys.argv[1]]()
