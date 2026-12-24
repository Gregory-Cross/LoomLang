"""Exact static token replacement census. No generated mutant C is executed here."""
import sys,pathlib,json,hashlib,re,collections,time,copy
q=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(q/'tree/compiler/m2/machine'))
import calls,a1_emit
TOKEN=re.compile(r'(?P<string>"(?:[^"\\\r\n]|\\[^\r\n])*")|(?P<number>(?:0[xX][0-9a-fA-F]+|[0-9]+)[uUlL]*)|(?P<word>[A-Za-z_][A-Za-z_0-9]*)|(?P<sign>->|\+\+|--|<=|>=|==|!=|&&|\|\||<<|>>|[\[\](){},.;:+*/%&|^~!?=< >#-])')
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
def capture(d):
 hold={};orig=calls.print_check;ro=calls.print_roots;fi=calls.print_first
 def hook(defs,nodes,code,metadata,rows,bodies,entry_wrapper=None,e2=False,e3=False,drivers=None):
  orig(defs,nodes,code,metadata,rows,bodies,entry_wrapper,e2,e3,drivers)
  hold.update(defs=defs,nodes=nodes,code=code,metadata=list(metadata),rows=list(rows),bodies=[list(b) for b in bodies],wrapper=(entry_wrapper[0],list(entry_wrapper[1])) if entry_wrapper else None,e2=e2,e3=e3,drivers={k:list(v)for k,v in drivers.items()} if drivers is not None else None)
 def roots(line,*a):ro(line,*a);hold['roots']=(line,a)
 def first(line,*a):fi(line,*a);hold['first']=(line,a)
 calls.print_check=hook;calls.print_roots=roots;calls.print_first=first
 try:t,m=a1_emit.emit(raw(d),'production')
 finally:calls.print_check=orig;calls.print_roots=ro;calls.print_first=fi
 return t.decode().splitlines(),hold
def region(lines,h):
 # map exact emitted line span to checked region, no overlap.
 loc={}
 def add(seq,k):
  matches=[i for i,x in enumerate(lines) if x==seq[0] and lines[i:i+len(seq)]==seq]
  assert len(matches)==1,(k,len(matches),seq[0])
  off=matches[0]
  for i in range(len(seq)):
   assert off+i not in loc
   loc[off+i]=(k,i)
 if h['metadata']:add(h['metadata'],('metadata',))
 add(h['rows'],('rows',))
 for i,b in enumerate(h['bodies']):add(b,('body',i))
 if h['wrapper']:add(h['wrapper'][1],('wrapper',))
 for i,b in (h['drivers']or {}).items():add(b,('driver',i))
 for k in ('roots','first'):
  if k in h:add([h[k][0]],(k,))
 return loc
def check(h,k,i,line):
 if k[0] in ('roots','first'):
  try:(calls.print_roots if k[0]=='roots' else calls.print_first)(line,*h[k[0]][1])
  except Exception:return 'print_'+k[0]
  return 'accepted'
 md=h['metadata'];rows=h['rows'];bs=h['bodies'];wrap=h['wrapper'];ds=h['drivers']
 if k[0]=='metadata':md=md.copy();md[i]=line
 elif k[0]=='rows':rows=rows.copy();rows[i]=line
 elif k[0]=='body':
  bs=bs.copy();j=k[1];bs[j]=bs[j].copy();bs[j][i]=line
  try:
   plan=calls.arms.groups(h['defs'],h['nodes'],wrap is not None) if ds is not None else calls.NO_GROUPS
   calls.verify_body(j,h['defs'][j],h['nodes'],h['code'][j],bs[j],j==0,plan)
  except Exception:return 'verify_body'
 elif k[0]=='wrapper':
  wrap=(wrap[0],wrap[1].copy());wrap[1][i]=line
 elif k[0]=='driver':
  ds=ds.copy();ds[k[1]]=ds[k[1]].copy();ds[k[1]][i]=line
 try:calls.print_check(h['defs'],h['nodes'],h['code'],md,rows,bs,wrap,h['e2'],h['e3'],ds)
 except Exception:return 'print_check'
 return 'accepted'
def category(line):
 if line.startswith('static const image program='):return 'image'
 if line.startswith(('static const m1_choice','static const char *const spoiled','static const size_t ruled')):return 'late_tables'
 if line.startswith(('ticket ','uint64_t ','cell ','argument_set ','producer ','open_subject ')):return 'storage'
 if line.startswith(('const char *a1_empty','const char *a1_full','const char *a1_cell_name','const char *a1_cell_full')):return 'diagnostics'
 return 'other'
def census(d):
 begin=time.monotonic();lines,h=capture(d);rawtext=('\n'.join(lines)+'\n').encode()
 assert rawtext==(q/'texts'/f"{d['start']}.c").read_bytes()
 loc=region(lines,h);lex=[];sets=collections.defaultdict(set)
 for i,l in enumerate(lines):
  position=0;ts=[]
  for m in TOKEN.finditer(l):
   assert not l[position:m.start()].strip(),(i,position,l[position:m.start()])
   position=m.end();kind=m.lastgroup;token=m.group()
   if token==' ':continue
   sets[kind].add(token);ts.append((m.start(),m.end(),kind,token))
  assert not l[position:].strip(),(i,l[position:]);lex.append(ts)
 counts=collections.Counter();histo=collections.Counter();safe=[];diag=False
 for i,l in enumerate(lines):
  if l.startswith('const char *a1_empty'):diag=True
  k,j=loc.get(i,(None,None));cat=k[0] if k else ('diagnostics' if diag else category(l))
  for a,b,kind,old in lex[i]:
   for new in sorted(sets[kind]):
    if new==old:continue
    if k is None:
     result='unchecked'
    else:
     variant=l[:a]+new+l[b:];result=check(h,k,j,variant)
    counts[(cat,kind,result)]+=1
    # Only collect safe examples. No exploit-like token/address/count or control-flow recipes.
    if result in ('unchecked','accepted') and kind=='string' and (cat=='diagnostics' or cat=='image'):
     if cat=='diagnostics' and old.startswith(('"empty','"full')) and new.startswith(('"empty','"full')):
      key=(cat,'diagnostic-string')
     elif cat=='image':
      # exact first four strings only, known data text (no pointers). Only mutate named binder/entry to existing identifier-like string.
      strs=[(a0,b0,t0)for a0,b0,k0,t0 in lex[i] if k0=='string']
      idx=next((j0 for j0,(a0,b0,t0)in enumerate(strs) if a0==a),-1)
      if idx in (2,3) and re.fullmatch(r'"[A-Za-z_][A-Za-z0-9_.-]*"',new):
       key=(cat,'entry-name' if idx==2 else 'binder-name')
      else:continue
     else:continue
     if len([x for x in safe if x['kind']==key[1]])<1:
      safe.append(dict(start=d['start'],line=i+1,offset=a,end=b,old=old,new=new,kind=key[1]))
 out=dict(start=d['start'],token_counts={k:sum(1 for ts in lex for *_,kk,v in ts if kk==k)for k in sets},vocab_sizes={k:len(v)for k,v in sets.items()},census=sum(counts.values()),counts=[list(k)+[v]for k,v in sorted(counts.items())],safe_examples=safe,seconds=round(time.monotonic()-begin,6))
 return out
if __name__=='__main__':
 d=next(x for x in json.loads((q/'delivery/STARTS.json').read_bytes()) if x['start']==sys.argv[2]);print(json.dumps(census(d),separators=(',',':')),flush=True)
