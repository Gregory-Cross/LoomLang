"""Recreate exact earlier public corpus and frozen forty mutants. No C execution.
Actual OCaml reference solely comparison/admission oracle. Raw records transient."""
import collections,hashlib,json,pathlib,re,sys,time
q=pathlib.Path(sys.argv[1]);src=q/'inputs';out=q/'delivery';old=next((src/'dot-deliveries').glob('*0562*'));prior53=next((src/'dot-deliveries').glob('*0553*'));prior58=next((src/'dot-deliveries').glob('*0558*'))
sys.path[:0]=[str(out),str(old)]
import checker
# Prior panel script fixes q, output location and exact reference digest.
sys.argv=[sys.argv[0],str(src),str(q/'work'),sys.argv[2]]
import panel0553 as panel,reader,cutter,static_plus,machine
import panel as original
h=lambda b:hashlib.sha256(b).hexdigest()
def img_or_row(b,table,index,new,row=None):
 w,_=cutter.cut(b);p=reader.Cursor(w)
 prefix=('static','const','image','program') if table=='program' else ('static','const','node','nodes')
 while p.v[p.i:p.i+len(prefix)]!=prefix:p.take()
 p.expect('static const image program=' if table=='program' else 'static const node nodes[]=')
 start=p.i;v=reader.parts(p.group('{','}'))
 if row is not None:
  start+=1+sum(len(x)+1 for x in v[:row]);v=reader.parts(v[row])
 k=start+1+sum(len(x)+1 for x in v[:index]);a=w[k].at;z=w[k+len(v[index])-1];return b[:a]+str(new).encode()+b[z.at+len(z.value):]
def edit_array(b,name,fn):
 pat=rb'(static const [^\n;]*?\b'+name.encode()+rb'\[\]=\{)(.*?)(\};)'
 m=re.search(pat,b,re.S)
 if not m:return b
 return b[:m.start(2)]+fn(m[2])+b[m.end(2):]
def row_edit(b,m,kind,col,value):
 i=next((i for i,r in enumerate(m['rows']) if kind(r)),None)
 return b if i is None else img_or_row(b,'nodes',col,value(m['rows'][i]),i)
def old_fault(b,m,k):
 if k=='FIRST':
  v=m['first'].copy();i=next((i for i,j in enumerate(v) if j!=i),None)
  if i is None:return b
  v[i]=i;return edit_array(b,'first',lambda _:','.join(map(str,v)).encode())
 if k=='written-order':
  v=m['written'];return edit_array(b,'written',lambda _:','.join(map(str,[v[1],v[0],*v[2:],0])).encode()) if len(v)>=2 else b
 if k=='frame':
  f=m['bodies']['root'][0];return b.replace(f'cell frame[{f}]'.encode(),f'cell frame[{f+1}]'.encode(),1).replace(f'for(size_t i={f};'.encode(),f'for(size_t i={f+1};'.encode(),1)
 col,j,n={'set-cap':(12,1,'loom_a1_sets'),'position-cap':(13,2,'loom_a1_positions'),'subject-cap':(27,3,'loom_a1_subjects')}[k];x=m['caps'][j]
 return img_or_row(b.replace(f'{n}[{x}]'.encode(),f'{n}[{x-1}]'.encode(),1),'program',col,x-1) if x>=2 else b
def new_fault(b,m,k):
 if k==1:return b.replace(b'#include "a1.h"',b'',1)
 if k==2:return b.replace(b'#include "a1.h"',b'#include "a1.h"\n#include "else.h"',1)
 if k==3:return b+b';\n'
 if k==4:return b.rsplit(b'}',1)[0]
 if k==5:return b+b'\x00'
 if k==6:return b+b'\xff'
 if k==7:return b'\\\n'+b
 if k==8:return b'??/\n'+b
 if k==9:return b+b'/* unterminated'
 if 10<=k<=18:
  col,new={10:(5,str(len(m['rows']))+'U'),11:(1,'"a3x-pair"'),12:(2,'"foreign"'),13:(3,'"foreign"'),14:(4,'other_nodes'),15:(8,'other_visits'),16:(9,'&other_projection'),17:(20,'other_choices'),18:(30,'1')}[k]
  return img_or_row(b,'program',col,new)
 if k==19:return re.sub(rb'(ticket loom_a1_tickets\[\d+\]=\{)0',rb'\g<1>1',b,count=1)
 if k==20:return b.replace(b'cell loom_a1_projection={0}',b'cell loom_a1_projection={1}',1)
 if k==21:return edit_array(b,'choices',lambda z:z.replace(b'"option"',b'"truth"',1))
 if k==22:return edit_array(b,'choices',lambda z:z.replace(b'{NULL,NULL}',b'{NULL,"0"}',1))
 if k==23:return edit_array(b,'written',lambda z:re.sub(rb'0\s*$',b'1',z))
 if k==24:return row_edit(b,m,lambda r:r['op']=='LITERAL',2,lambda r:'"foreign-literal"')
 if k==25:return row_edit(b,m,lambda r:r['op']!='ENTRY',1,lambda r:'"foreign-site"')
 if k==26:return row_edit(b,m,lambda r:r['arity']>0,10,lambda r:r['arity']+1)
 if k==27:return row_edit(b,m,lambda r:r['op']=='ADD',3,lambda r:'SUB')
 if k==28:return row_edit(b,m,lambda r:r['op']=='LOCAL',11,lambda r:r['binding']+1)
 if k==29:return row_edit(b,m,lambda r:r['parent']>0,6,lambda r:r['parent']+1)
 if k==30:return row_edit(b,m,lambda r:r['op']=='CASE',17,lambda r:r['alt']+1)
 if k==31:return re.sub(rb'(static const arm arms_\d+\[\]=\{\{)(\d+)',lambda x:x[1]+str(int(x[2])+1).encode(),b,count=1)
 if k==32:return b.replace(b'a1_receive(',b'a1_wrong_receive(',1)
 if k==33:return b.replace(b'a1_bind(',b'a1_wrong_bind(',1)
 if k==34:return b.replace(b'a1_jump(',b'a1_wrong_jump(',1)
 if k==35:return b.replace(b'A1_GUARD(stack_call,',b'A1_GUARD(stack_entry,',1)
 if k==36:return re.sub(rb'(cell pass\[\d+\]=\{frame\[)(\d+)',lambda x:x[1]+str(int(x[2])+1).encode(),b,count=1)
 if k==37:return b.replace(b'i-->0;',b'i++>0;',1)
 if k==38:return b.replace(b'a1_release(r,&f,SIZE_MAX,false)',b'a1_release(r,&f,0,false)',1)
 if k==39:return b.replace(b'volatile unsigned char',b'unsigned char',1)
 if k==40:return b.replace(b'empty read source ',b'wrong read source ',1)
 raise AssertionError(k)
draw,drawname=panel.draws();print('draw:',drawname,flush=True)
items=[('stored',p.stem,p.read_bytes()[:-1]) for p in sorted((src/'compiler/m2/editions/E3/tests/documents').glob('*.json'))]+[('drawn',f'draw-{i}',(json.dumps(draw(i),separators=(',',':'))+'\n').encode()) for i in range(500)]
counts=collections.Counter();ledger=[];bases={};newcases={};largest=None
for cohort,n,raw in items:
 try:d=json.loads(raw)
 except Exception:counts[cohort,'bad JSON']+=1;continue
 if not panel.no_rules(d):counts[cohort,'outside shape']+=1;continue
 try:b=panel.a1_emit.emit(raw,'production')[0]
 except Exception:counts[cohort,'no image']+=1;continue
 counts[cohort,'image']+=1
 try:m=static_plus.check(reader.read(b,d),d);old_static=True
 except Exception:old_static=False;m=None
 try:checker.check_caps(checker.read_text(b,d),d);new_static=True
 except Exception as e:new_static=False
 counts[cohort,'old static',old_static]+=1;counts[cohort,'new static',new_static]+=1
 if old_static!=new_static:ledger.append([cohort,n,'static',old_static,new_static,h(b)])
 if not old_static:continue
 bases[n]=(b,d,m)
 if largest is None or len(b)>largest[0]:largest=(len(b),n,h(b))
 for k in range(1,41):
  if k not in newcases:
   z=new_fault(b,m,k)
   if z!=b:newcases[k]=(n,b,z,d)
 for o in ('ordinary','linked-exact'):
  try:status,real=original.actual(raw,d,o)
  except Exception as e:status='capture unknown';counts[cohort,status]+=1;continue
  counts[cohort,status]+=1
  if status!='admitted':continue
  try:ma=machine.Machine(m,d);_,end,sample,_=ma.run();oldrec=ma.printer.render(o,end,sample);old_ok=True
  except Exception as e:old_ok=False;oldrec=None
  t=time.monotonic();ok,rec=checker.examine(b,d,o);elapsed=time.monotonic()-t
  counts[cohort,'old model',old_ok]+=1;counts[cohort,'new model',ok]+=1
  if old_ok!=ok:ledger.append([cohort,n,o,'model decision',old_ok,ok,h(b)])
  if old_ok and ok and oldrec!=rec:ledger.append([cohort,n,o,'old/new bytes differ',h(oldrec),h(rec)])
  if ok:
   line,why=original.compare(rec,real);counts[cohort,'actual '+why]+=1
   if why!='exact':ledger.append([cohort,n,o,'actual differs',line,why,h(rec),h(real)])
   else:counts[cohort,'exact lines']+=line
  if n=='wide-numbers-through-branches-and-calls-3':print('largest',o,'C bytes',len(b),'check seconds',round(elapsed,6),'record bytes',len(rec),'exact',ok and rec==real,flush=True)
print('counts',repr(sorted(counts.items(),key=str)),flush=True);print('largest',largest,flush=True)
# Frozen historical exact text mutations: hash-check each regenerated pre/post.
oldresults=[]
for n,k,bh,mh,oldstatus,reason in json.loads((prior53/'faults.json').read_text()):
 b,d,m=bases[n];z=panel.mutate(b.decode(),k).encode();assert h(b)==bh and h(z)==mh,(n,k)
 try:checker.check_caps(checker.read_text(z,d),d);new=True
 except Exception:new=False
 oldresults.append([n,k,bh,mh,oldstatus,new])
for a in json.loads((prior58/'TEXT-FAULTS.json').read_text()):
 n,k=a['name'],a['kind'];b,d,m=bases[n];z=old_fault(b,m,k);assert h(b)==a['base_sha'] and h(z)==a['mutant_sha'],(n,k)
 try:checker.check_caps(checker.read_text(z,d),d);new=True
 except Exception:new=False
 oldresults.append([n,k,h(b),h(z),'new relation refused',new])
print('old faults',len(oldresults),collections.Counter((str(x[-2]),x[-1]) for x in oldresults),flush=True)
newresults=[]
for k in range(1,41):
 if k not in newcases:newresults.append([k,'NOT RUN: no exact target']);continue
 n,b,z,d=newcases[k];ok,res=checker.examine(z,d);newresults.append([k,n,h(b),h(z),ok,'yes' if ok else res.decode()])
print('new faults',collections.Counter(str(x[-2]) for x in newresults),flush=True)
(out/'COMPARISON.json').write_text(json.dumps(ledger,indent=2)+'\n');(out/'OLD-FAULTS.json').write_text(json.dumps(oldresults,indent=2)+'\n');(out/'NEW-FAULTS.json').write_text(json.dumps(newresults,indent=2)+'\n')
