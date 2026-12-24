"""Text controls for newly added static invariants; no mutated text executed as C."""
import json,pathlib,re,sys,hashlib,collections
import panel0553 as panel,reader,cutter,machine0553,static_plus,machine
q=panel.root;out=panel.out;h=lambda b:hashlib.sha256(b).hexdigest();caught=collections.Counter();ledger=[]
def img_replace(b,idx,new):
 w,e=cutter.cut(b);p=reader.Cursor(w)
 while p.v[p.i:p.i+4]!=('static','const','image','program'):p.take()
 p.expect('static const image program=');beg=p.i;fields=reader.parts(p.group('{','}'));j=beg+1+sum(len(x)+1 for x in fields[:idx]);a=w[j].at;z=w[j+len(fields[idx])-1];return b[:a]+str(new).encode()+b[z.at+len(z.value):]
def mut(b,m,kind):
 if kind=='FIRST':
  a=m['first'];i=next((i for i,j in enumerate(a) if j!=i),None)
  if i is None:return None
  a=a.copy();a[i]=i;return re.sub(rb'(static const size_t first\[\]=\{)[^}]+(\};)',lambda z:z[1]+','.join(map(str,a)).encode()+z[2],b,count=1)
 if kind=='written-order':
  a=m['written']
  if len(a)<2:return None
  v=[a[1],a[0],*a[2:],0];return re.sub(rb'(static const size_t written\[\]=\{)[^}]+(\};)',lambda z:z[1]+','.join(map(str,v)).encode()+z[2],b,count=1)
 if kind=='frame':
  # Single root-only, inflate frame and matching stop sweep; old accepts as safe layout.
  if len(m['bodies'])!=1:return None
  f=m['bodies']['root'][0];return b.replace(f'cell frame[{f}]'.encode(),f'cell frame[{f+1}]'.encode(),1).replace(f'for(size_t i={f};'.encode(),f'for(size_t i={f+1};'.encode(),1)
 col,j,n={'set-cap':(12,1,'loom_a1_sets'),'position-cap':(13,2,'loom_a1_positions'),'subject-cap':(27,3,'loom_a1_subjects')}[kind];x=m['caps'][j]
 if x<2:return None
 return img_replace(b.replace(f'{n}[{x}]'.encode(),f'{n}[{x-1}]'.encode(),1),col,x-1)
kinds=['FIRST','written-order','frame','set-cap','position-cap','subject-cap'];draw,_=panel.draws();items=[(p.stem,p.read_bytes()[:-1]) for p in sorted((q/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[(f'draw-{i}',(json.dumps(draw(i),separators=(',',':'))+'\n').encode()) for i in range(500)]
for name,raw in items:
 if all(caught[k]>=2 for k in kinds):break
 try:d=json.loads(raw);b=panel.a1_emit.emit(raw,'production')[0];m=reader.read(b,d);static_plus.check(m,d);machine0553.Machine(m,d).run()
 except Exception:continue
 for k in kinds:
  if caught[k]>=2:continue
  z=mut(b,m,k)
  if z is None or z==b:continue
  try:old=reader.read(z,d);machine0553.Machine(old,d).run()
  except Exception:continue
  try:static_plus.check(old,d);v='PASSED NEW'
  except static_plus.Reject as e:v=str(e)
  caught[k]+=1;ledger.append(dict(name=name,kind=k,base_sha=h(b),mutant_sha=h(z),old='structural+model complete',new=v))
print('counts',dict(caught),'new survivors',sum(x['new']=='PASSED NEW' for x in ledger));(out/'TEXT-FAULTS.json').write_text(json.dumps(ledger,indent=2)+'\n')
