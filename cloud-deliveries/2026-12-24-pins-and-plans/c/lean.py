"""lean.py DOT0597 NEW : the parts of 0597 that plan, write and walk, without its reader of C text. Prints the lines of each file."""
import ast,sys,pathlib,shutil
D,N=map(pathlib.Path,sys.argv[1:3]);N.mkdir(parents=True)
KEEP={'independent/rule_reader.py':{'Outside','Reject','check','children','enc','bind_source'},'independent/invariants.py':{'local_shape','plans','unscreened'},
 'canonical_writer.py':{'q','tag','init','write'},'plan_walk.py':None,'source_plan.py':None}
for f,keep in KEEP.items():
 s=(D/f).read_text();L=s.splitlines(True);t=ast.parse(s)
 out=[]
 for n in t.body:
  if keep is not None and isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name not in keep:continue
  a=n.lineno-1
  if isinstance(n,(ast.ImportFrom,ast.Import)):
   x=''.join(L[a:n.end_lineno]).replace(',cutter','').replace('check,bind_source,parse','check')
   if 'invariants import' in x and f=='canonical_writer.py':continue
   out.append(x)
  else:out.append(''.join(L[a:n.end_lineno]).rstrip('\n')+'\n')
 (N/pathlib.Path(f).name).write_text(''.join(out));print(pathlib.Path(f).name,''.join(out).count('\n'),'lines')
(N/'independent').mkdir()
