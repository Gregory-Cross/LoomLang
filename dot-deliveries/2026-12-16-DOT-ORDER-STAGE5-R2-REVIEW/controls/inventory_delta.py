"""Match historical and current scanner flags using ordered spans and unchanged lines."""
import argparse, difflib, json, pathlib
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('old',type=pathlib.Path,help='directory with typed and scans')
p.add_argument('new',type=pathlib.Path)
p.add_argument('repo',type=pathlib.Path)
a=p.parse_args()
site={'regular':{'admission.ml':{322:(502,505),346:(530,532)},'program.ml':{3788:(3846,3848)}},
      'probe':{'admission.ml':{390:(570,573),420:(604,606)},'program.ml':{4087:(4145,4147)}}}
span_raw={'admission.ml':[(570,573),(604,606)],'program.ml':[(4145,4147)]}
tests=[('name = slot_text id','arguments = elements args','indices = List.map','name indices'),
       ('value = slot_value v','target = resolve earlier sort','literal value target'),
       ('left_digits = Hashtbl.find naturals.digits_of left','right_digits = Hashtbl.find naturals.digits_of right','[left_digits; right_digits]')]
def scan(where,pr):
 out=[]; skipped=[]
 for r in (where/'scans'/f'{pr}.tsv').read_bytes().splitlines():
  t=r.decode().split('\t')
  if t[0]!='P':continue
  _,file,u,v,line,col,k,ghost,*args=t
  operands=[tuple(map(int,x.split(',')[:3])) for x in args]
  mask=31 if any(x[2]&4 for x in operands) else 15
  row=(file,int(u),int(v),int(line),int(col),k,ghost,operands)
  if sum(bool(x[2]&mask) for x in operands)>1:out.append(row)
  elif sum(bool(x[2]&(95 if mask==31 else 79)) for x in operands)>1:skipped.append(row)
 return out,skipped
def whole_lines(data,u,v):
 return data.count(b'\n',0,u)+1,data.count(b'\n',0,v-1)+1
def intervals(before,after):
 x=before.splitlines(keepends=True); y=after.splitlines(keepends=True)
 eq={}; changed=[]
 for k,i,j,u,v in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
  if k=='equal':eq.update((i+a+1,u+a+1) for a in range(j-i))
  else:changed.append((u+1,v))
 return eq,changed
def phrase(lines,lo,hi,t):
 z=b''.join(lines[lo-1:hi]).decode();pos=-1
 for match in t:
  at=z.index(match)
  assert at>pos,(lo,hi,t)
  pos=at
for (file,(lo,hi)),t in zip(((f,v) for f,rs in span_raw.items() for v in rs),tests,strict=True):
 phrase((a.repo/'reference/ocaml/src'/file).read_bytes().splitlines(keepends=True),lo,hi,t)
report={}
for pr in site:
 prior,_=scan(a.old,pr); now,skipped=scan(a.new,pr)
 dropped=[r for r in prior if r[3] in site[pr].get(r[0],{})];keep=[r for r in prior if r not in dropped]
 assert len(prior)==(12 if pr=='regular' else 14) and len(dropped)==3 and len(now)==len(keep)
 for row,t in zip(sorted(dropped,key=lambda r:(r[0],r[3])),tests,strict=True):
  file,u,v,line,*_=row;lo,hi=site[pr][file][line]
  phrase((a.new/'typed'/pr/file).read_bytes().splitlines(keepends=True),lo,hi,t)
 exact=[]
 for old,new in zip(keep,now,strict=True):
  file,u,v,l,c,k,g,args=old; file2,x,y,m,n,k2,g2,args2=new
  assert (file,c,k,g)==(file2,n,k2,g2)
  before=(a.old/'typed'/pr/file).read_bytes(); after=(a.new/'typed'/pr/file).read_bytes()
  eq,_=intervals(before,after)
  lo,hi=whole_lines(before,u,v)
  assert all(eq[i]==m+i-l for i in range(lo,hi+1)) and before[u:v]==after[x:y]
  assert [(a-u,b-u,t,before[a:b]) for a,b,t in args]==[(a-x,b-x,t,after[a:b]) for a,b,t in args2]
  exact.append({'file':file,'old':[l,c],'current':[m,n],'kind':k,'masks':[r[2] for r in args]})
 raw=(a.new/'typed'/pr/'program.ml').read_bytes()
 divider=raw.index(b'(* ---- the run ')
 assert all(r[1]<divider for r in now if r[0]=='program.ml')
 _,changed=intervals((a.old/'typed'/pr/'program.ml').read_bytes(),raw)
 near=[]
 for r in skipped:
  if r[0]!='program.ml':continue
  lo,hi=whole_lines(raw,r[1],r[2])
  if any(max(lo,x)<=min(hi,y) for x,y in changed):near.append({'line':r[3],'kind':r[5],'masks':[x[2] for x in r[7]]})
 report[pr]={'previous':len(prior),'current':len(now),'new_flags':0,'current_runtime_flags':0,
  'current_staged_run_divider_line':raw.count(b'\n',0,divider)+1,
  'removed':[{ 'file':r[0], 'old_line':r[3], 'old_column':r[4], 'current_sequencing_lines':site[pr][r[0]][r[3]]} for r in dropped],
  'exact_survivors':exact,'discounted_on_changed_program_lines':near}
print(json.dumps(report,indent=2))
