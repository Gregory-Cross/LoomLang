import ast,base64,collections,copy,hashlib,inspect,itertools,json,lzma,math,pathlib,random,signal,sys,time
import model as M
import page_model_0415 as P
root=pathlib.Path(sys.argv[1]);out=root/'delivery'; inp=root/'inputs'
def dump(p,v): (out/p).write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return M.canon(x)
def norm(d):
 d=copy.deepcopy(d)
 if d['program']['entry']!='d' or set(d['program']['definitions'])!={'d'} or set(d['pool'])-{'x','y'} or 'x' not in d['pool'] or d['offered']!=['h'] or d['admissions']!={'h':'x'}:raise ValueError('unsupported graph/catalogue')
 s=d['program']['definitions']['d']['sites']
 if d['program']['definitions']['d'].get('root')!='r' or any(n[0] not in ('prim','literal','local') or n[0]=='prim' and n[1] not in M.OPS for n in s.values()):raise ValueError('unsupported graph')
 for k,v in d['pool'].items():
  if isinstance(v,list) and v[0]=='natural':
   assert len(v)==3 and len(v[2])==v[1] and set(v[2])<=set('01') and (v[1]==1 or v[2][-1]=='1')
   d['pool'][k]=int(v[2][::-1],2)
 if any(type(x)==int and x.bit_length()>4096 for x in d['pool'].values()):raise ValueError('operand width cap')
 if any(n[:2]==['prim','shl'] for n in s.values()) and any(type(x)==int and x>1024 for x in d['pool'].values()):raise ValueError('shift resource cap')
 if isinstance(d['context']['schedule'],dict) and d['context']['schedule']['cause']!='test':raise ValueError('different schedule cause, model unsupported')
 return d
# Includes original models without normalizing their safe left operands.
def guarded(d):
 s=d['program']['definitions']['d']['sites']
 if any(n[:2]==['prim','shl'] for n in s.values()) and type(d['pool'].get('y',d['pool']['x']))==int and d['pool'].get('y',d['pool']['x'])>1024:raise ValueError('shift amount cap')
 return d
panel=[]
for d in M.starts():panel.append(('0429',d,d))
for s in sorted(inp.glob('cloud-deliveries/*/*/starts.jsonl')):
 for l in s.read_bytes().splitlines():
  d=json.loads(l); panel.append(('peer-wide' if 'wide' in str(s) else 'peer-580',d,l+b'\n'))
for k in (1,7,8,15,16,31,32,63,64,65):
 z=(1<<k)-1
 for op,pairs in [('mul',[(z,z),(z,2),(0,z)]),('divmod',[(z,1),(z,z),(z-1,z),(z+1,z)]),('shl',[(z,0),(z,1),(z,k),(0,k)]),('shr',[(z,0),(z,1),(z,k),(z,k+1)])]+[(o,[(z,z),(z,1),(z+1,z)]) for o in ('and','or','xor')]:
  for j,(x,y) in enumerate(pairs):
   for mode in ('funded','work','construction'):
    d=M.doc(op,x,y,f'new-{k}-{op}-{j}-{mode}',mode)
    panel.append(('new',d,d))
docs=[]; skipped=[]
for group,d,raw in panel:
 try:
  dd=guarded(d) if group in ('new','0429') else norm(d)
  # unsupported malformed graph is intentionally model exit 2 only for original documents
  rows=[];quotes=[]
  for policy in M.POL:
   rc,l,q=M.render(dd,'ordinary',policy); rows.append((rc,l));quotes.append(q)
 except (ValueError,AssertionError,KeyError,TypeError,IndexError,OverflowError) as e:
  skipped.append({'group':group,'start':d['start'],'why':str(e) or type(e).__name__});continue
 docs.append(dict(group=group,doc=d,norm=dd,raw=raw if isinstance(raw,bytes) else canon(d),base=rows,quotes=quotes))
dump('UNSUPPORTED.json',skipped)
print('panel',len(panel),'modeled',len(docs),'skipped',len(skipped),flush=True)
# Mutation enumerator exactly one AST expression at a time. Scope only invoice; source bank is executable page model.
src=inspect.getsource(P.invoice); tree=ast.parse(src)
nodes=list(ast.walk(tree)); alternatives={
 ast.Add:ast.Sub,ast.Sub:ast.Add,ast.Mult:ast.Add,ast.Lt:ast.LtE,ast.LtE:ast.Lt,ast.Gt:ast.GtE,ast.GtE:ast.Gt,ast.Eq:ast.NotEq,ast.NotEq:ast.Eq,ast.BitAnd:ast.BitOr,ast.BitOr:ast.BitXor,ast.BitXor:ast.BitOr,ast.LShift:ast.RShift,ast.RShift:ast.LShift}
bank=[]
for i,n in enumerate(nodes):
 if isinstance(n,ast.BinOp) and type(n.op) in alternatives:bank.append((i,'binary',type(n.op).__name__,alternatives[type(n.op)].__name__))
 elif isinstance(n,ast.Compare) and len(n.ops)==1 and type(n.ops[0]) in alternatives:bank.append((i,'compare',type(n.ops[0]).__name__,alternatives[type(n.ops[0])].__name__))
 elif isinstance(n,ast.Constant) and type(n.value)==int and n.value in (0,1,2,3,4,8):bank.append((i,'integer',n.value,n.value+1))
 elif isinstance(n,ast.IfExp):bank.append((i,'ifexp','conditional','negated'))
 # selected calls target quotient/remainder and range directions separately; general syntax no edits outside invoice
# explicit source substitutions (single lines)
explicit=[
 ('carry-drop','n=x*y','n=(x*y)%(1<<max(a,b))'),
 ('quotient-off-one','n=divmod(x,y)','n=(x//y-1,x%y+y) if x>=y and x%y==0 else divmod(x,y)'),
 ('quotient-rem-swapped','n=divmod(x,y)','n=tuple(reversed(divmod(x,y)))'),
 ('remainder-subtraction-reversed','n=divmod(x,y)','n=(x//y, y-x%y)'),
 ('wrong-zero-alias','slots=[Z,rx]','slots=[rx,Z]'),
 ('zero-mul-width','n=x*y','n=x*y if x and y else 1<<max(a,b)'),
 ('shift-zero','n=x<<y','n=x<<max(1,y)'),
 ('shift-mask','n=x<<y','n=x<<(y%8)'),
 ('shift-right-round-up','n=x>>y','n=(x+(1<<y)-1)>>y if y<1025 else 0'),
 ('width-truncation','c=B(n);v=','c=max(a,b);v='),
 ('stage-range-reverse','digit_ranges=emit,natural=n','digit_ranges=list(reversed(emit)),natural=n'),
 ('size-range-reverse','size=size,stage=stage','size=list(reversed(size)),stage=stage'),
]
def make(i,kind,old,new):
 t=ast.parse(src);n=list(ast.walk(t))[i]
 if kind=='integer':n.value=new
 elif kind=='compare':n.ops[0]=getattr(ast,new)()
 elif kind=='binary':n.op=getattr(ast,new)()
 elif kind=='ifexp':n.test=ast.UnaryOp(op=ast.Not(),operand=n.test)
 return ast.unparse(ast.fix_missing_locations(t))
entries=[]
for j,(i,k,o,n) in enumerate(bank):
 entries.append(dict(id=f'A{j:03}',family=k,line=nodes[i].lineno,old=o,new=n,text=make(i,k,o,n)))
for label,o,n in explicit:
 assert src.count(o)==1,(label,src.count(o))
 entries.append(dict(id=label,family='targeted-source',old=o,new=n,text=src.replace(o,n)))
# output-level faults, selected in advance independently of reader set
wire=[('omit-key',x) for x in ('e4_price','R','T','gamma','p','divisor_classification','K','L','header_size','work_certificate','width_evidence','possible_widths','deficit_image','exact_deficit','digit_ranges','natural_stages','slot_origins','binary_digits','holds_released','event_debit','committed_prefix_after','attempted_debit','publication','selected_debit')]
wire += [('stop-nonzero-debit','stop'),('omit-release','Release'),('divmod-formation-order','natural_stages')]
entries += [dict(id=f'W{i:02}',family='wire',mode=m,target=t) for i,(m,t) in enumerate(wire)]
dump('BANK.json',entries)
print('bank',len(entries),flush=True)
def wirehit(e,lines):
 mode,target=e['mode'],e['target']
 def walk(x):
  if type(x)==dict:
   if mode=='omit-key' and target in x:return True
   if mode=='omit-release' and x.get('phase')=='Release':return True
   if mode=='stop-nonzero-debit' and x.get('kind')=='private-event' and x['event_debit']==[0,0] and 'stop' in x.get('terminal',{}):return True
   if mode=='divmod-formation-order' and len(x.get('natural_stages',[]))==2:return True
   return any(walk(y) for y in x.values())
  if isinstance(x,list):return any(map(walk,x))
  return False
 return walk(lines)
# source variant comparison: invoice cache prefilter, exact full ordinary record only when invoice differs.
orig=P.invoice
baseline_iv={};getkey=lambda args:canon(args)
def cached_orig(*args):
 key=getkey(args)
 if key not in baseline_iv:baseline_iv[key]=orig(*args)
 return copy.deepcopy(baseline_iv[key])
# collect each document's actually executed invoice calls using instrumentation
calls=[]
for d in docs:
 ks=[]
 for pol in M.POL:
  kk=[]
  def collect(*args):
   key=getkey(args);kk.append((key,args));return cached_orig(*args)
  P.invoice=collect
  M.render(d['norm'],'ordinary',pol)
  ks.append(kk)
 calls.append(ks)
P.invoice=orig
print('unique calls',len(baseline_iv),flush=True)
matrix=[0]*len(docs);counts=[];target=out/'MUTATION-JOURNAL.jsonl'
deadline=time.monotonic()+160
def alarm(s,f):raise TimeoutError('individual cap')
signal.signal(signal.SIGALRM,alarm)
with target.open('w') as log:
 for j,e in enumerate(entries):
  if time.monotonic()>deadline:break
  hits=unknown=0; tested=0
  if e['family']=='wire':
   for i,d in enumerate(docs):
    # linked-only member counted analytically from actual linked rendering for chosen policy; ordinary other fields
    test=any(wirehit(e,l) for rc,l in d['base'])
    if e['target']=='selected_debit' and not test:
     test=any(wirehit(e,M.render(d['norm'],'linked-exact',p)[1]) for p in M.POL)
    if test:matrix[i]|=1<<j;hits+=1
    tested+=1
  else:
   ns=dict(P.__dict__);exec(e['text'],ns);f=ns['invoice'];cache={}
   def mut(*args):return copy.deepcopy(cache[getkey(args)])
   for i,d in enumerate(docs):
    if time.monotonic()>deadline:break
    has=False;bad=False
    for pol,cc,(rc,l) in zip(M.POL,calls[i],d['base']):
     changed=False
     try:
      for key,args in cc:
       if key not in cache:
        signal.setitimer(signal.ITIMER_REAL,0.05)
        try:cache[key]=f(*args)
        except Exception as er:cache[key]=er
        finally:signal.setitimer(signal.ITIMER_REAL,0)
       v=cache[key]
       if isinstance(v,Exception):raise v
       if v!=baseline_iv[key]:changed=True
      if not changed:continue
      P.invoice=mut;signal.setitimer(signal.ITIMER_REAL,0.05)
      # nested operation mutant may yield new args; lazy compute if absent
      def mut(*args):
       key=getkey(args)
       if key not in cache:cache[key]=f(*args)
       v=cache[key]
       if isinstance(v,Exception):raise v
       return copy.deepcopy(v)
      P.invoice=mut
      x=M.render(d['norm'],'ordinary',pol)
      if (x[0],x[1])!=(rc,l):has=True;break
     except Exception:bad=True
     finally:P.invoice=orig;signal.setitimer(signal.ITIMER_REAL,0)
    if has:matrix[i]|=1<<j;hits+=1
    elif bad:unknown+=1
    tested+=1
  r=dict(id=e['id'],family=e['family'],observed_hit=hits,unknown=unknown,untested=len(docs)-tested)
  counts.append(r);log.write(json.dumps(r)+'\n');log.flush()
  if j%10==0:print(j,r,flush=True)
dump('MUTATION-MATRIX.json',{'order':[{'group':d['group'],'start':d['doc']['start'],'bits':hex(bits)} for d,bits in zip(docs,matrix)],'bank':[e['id'] for e in entries],'completed':len(counts)})
full=0
for b in matrix:full|=b
# dominated row dedup and greedy cover. Exact branch-and-bound 30 s, no global optimal claim if cap.
unique={}
for i,b in enumerate(matrix):
 if b:unique.setdefault(b,i)
items=sorted(unique.items(),key=lambda v:-v[0].bit_count()); kept=[]
for b,i in items:
 if not any(b&k==b for k,j in kept):kept.append((b,i))
remaining=full;best=[]
while remaining:
 b,i=max(kept,key=lambda x:(x[0]&remaining).bit_count());best.append(i);remaining&=~b
greedy=best[:];deadline2=time.monotonic()+25;visited=0;expired=False
bybit={k:[(b,i) for b,i in kept if b>>k&1] for k in range(len(entries)) if full>>k&1}
def solve(left,selected):
 global best,visited,expired
 visited+=1
 if visited%1024==0 and time.monotonic()>deadline2:expired=True
 if expired:return
 if not left:
  if len(selected)<len(best):best=selected[:]
  return
 if len(selected)+math.ceil(left.bit_count()/max((b&left).bit_count() for b,i in kept))>=len(best):return
 k=min((j for j in bybit if left>>j&1),key=lambda j:len(bybit[j]))
 for b,i in sorted(bybit[k],key=lambda x:-(x[0]&left).bit_count()):
  solve(left&~b,selected+[i])
  if expired:return
solve(full,[])
dump('COVER.json',dict(documents=len(docs),panel=len(panel),unsupported=len(skipped),bank=len(entries),completed=len(counts),witnessed=full.bit_count(),greedy=len(greedy),selected=best,optimal_within_observed_matrix=not expired,search_nodes=visited,undominated=len(kept),unwitnessed=[e['id'] for j,e in enumerate(entries) if not(full>>j&1)]))
print('cover',len(best),greedy,'exact?',not expired,'witnessed',full.bit_count(),flush=True)
# freeze selected BEFORE reading blind fault list.
(out/'SET-FREEZE.sha256').write_text(sha((out/'COVER.json').read_bytes())+'  COVER.json\n')
for sub in ('documents','records'): (out/'set'/sub).mkdir(parents=True,exist_ok=True)
manifest=[]
for i in best:
 d=docs[i];name=f'doc-{i:04}.json';(out/'set/documents'/name).write_bytes(d['raw']);row=dict(document=name,group=d['group'],start=d['doc']['start'],sha256=sha(d['raw']),records=[])
 for pol in M.POL:
  for obs in ('ordinary','linked-exact'):
   rc,l,q=M.render(d['norm'],obs,pol);raw=b''.join(map(canon,l));f=f'doc-{i:04}-{M.POL.index(pol)}-{obs}.jsonl';(out/'set/records'/f).write_bytes(raw)
   row['records'].append(dict(policy=pol,observer=obs,exit=rc,file=f,bytes=len(raw),sha256=sha(raw)))
 row['policy_sensitive']=row['records'][0]['sha256']!=row['records'][2]['sha256']
 row['kills']=[e['id'] for j,e in enumerate(entries) if matrix[i]>>j&1]
 manifest.append(row)
dump('set/expected.json',manifest)
dump('SUMMARY.json',{'panel_groups':dict(collections.Counter(g for g,d,r in panel)),'modeled_groups':dict(collections.Counter(d['group'] for d in docs)),'policy_sensitive_selected':sum(x['policy_sensitive'] for x in manifest),'elapsed':time.monotonic()-(deadline-160)})
