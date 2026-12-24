'''Actual emitted program.c, GNU GCC14 with -mabi=ms, no COFF/PE/unwind proof.
Only @PLT suffix removed from direct call textual names, extract function to .size.'''
import pathlib,sys,ast,re,json,subprocess,hashlib,time,collections,tempfile
from graphlib import CycleError,TopologicalSorter
q=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(q/'stage/compiler/m2/machine'));import a1_bundle,a1_emit
class Refusal(Exception):pass
def require(ok,msg,**kw):
 if not ok:raise Refusal(msg)
def agree(a,b,msg,**kw):require(a==b,msg)
NAMES={'GENERATED','OURS','STEPS','RETURNS','CLEARS','ANSWER','Body','number','fixed_stack','silent_end','checked_driver','checked_sites'}
def load(p):
 src=p.read_text();tree=ast.parse(src);ns=dict(re=re,CycleError=CycleError,TopologicalSorter=TopologicalSorter,require=require,agree=agree);chosen=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in NAMES or isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in NAMES];exec(compile(ast.Module(body=chosen,type_ignores=[]),p.name,'exec'),ns);return ns
old,new=load(q/'original.py'),load(q/'fixed.py')
def check(ns,f,lines,plan):
 t=time.perf_counter()
 try:ns['checked_sites'](f,ns['Body'](lines,{'symbol':f}),plan);v='ACCEPT'
 except Refusal as e:v='REFUSE '+str(e)
 except Exception as e:v='ERROR '+type(e).__name__+':'+str(e)[:100]
 return v,time.perf_counter()-t

def case(name,raw):
 try:made,_=a1_bundle.bundle(raw,'production',None,0);plans=a1_bundle.call_sites(raw)
 except Exception as e:return {'name':name,'emit':'REFUSED/ERROR','reason':str(e)[:160]}
 try:
  with tempfile.TemporaryDirectory(dir=q) as tmp:
   p=pathlib.Path(tmp)
   for n,b in made.items():
    if n=='program.c' or n.endswith('.h'):(p/n).write_bytes(b)
   r=subprocess.run(['gcc','-std=c11','-O0','-fno-inline','-fno-lto','-mabi=ms','-S','-isystem',str(q/'stage/compiler/m2/editions/E3/tests/linux'),'program.c','-o','program.s'],cwd=p,capture_output=True,text=True,timeout=30)
   if r.returncode:return {'name':name,'emit':'OK','gcc':'ERROR','reason':r.stderr[:200]}
   asm=(p/'program.s').read_text()
 except subprocess.TimeoutExpired:return {'name':name,'emit':'OK','gcc':'TIMEOUT'}
 res=[]
 for f,plan in plans.items():
  m=re.search(r'^'+re.escape(f)+r':\s*$',asm,re.M)
  if not m:res.append({'function':f,'old':'ERROR missing label','new':'ERROR missing label','instructions':0});continue
  tail=asm[m.end():];e=re.search(r'^\s*\.size\s+'+re.escape(f)+r'\s*,',tail,re.M)
  if not e:res.append({'function':f,'old':'ERROR missing end','new':'ERROR missing end','instructions':0});continue
  lines=[re.sub(r'@PLT$','',x.strip()) for x in tail[:e.start()].splitlines() if x.strip()]
  a,b=check(old,f,lines,plan),check(new,f,lines,plan);res.append({'function':f,'old':a[0],'new':b[0],'old_seconds':round(a[1],6),'new_seconds':round(b[1],6),'instructions':len(old['Body'](lines,{}).code),'hands':len(plan.get('hands',[])),'asm_sha256':hashlib.sha256(('\n'.join(lines)+'\n').encode()).hexdigest()})
 return {'name':name,'emit':'OK','gcc':'OK','functions':res}
if __name__=='__main__':
 kind=sys.argv[1];lo,hi=map(int,sys.argv[2:]);docs=[]
 if kind=='pilot':
  ds=json.loads((q/'stage/compiler/m2/development/a1_hand.json').read_text());docs=[(x['name'],a1_emit.encode(x['start'])) for x in ds if x['name'] in ('pass-on','wide','at-the-limit','by-rules','entry-in-it')]
 elif kind=='draw':
  # Exact 0545 panel seeds, same bound generator. Do not use private old scratch.
  pd=next((q/'inputs/dot-deliveries').glob('*0545*'))/'PANEL.json';seeds=json.loads(pd.read_text())['seeds'];src=next((q/'inputs/dot-deliveries').glob('*0542*'))/'classifier.py'
  # 0549 has prior generated seed roster but no independent draw.py file among inputs. Use old bound manifest member generator only if present.
  candidates=list((q/'inputs').rglob('draw.py'))
  if not candidates:raise SystemExit('draw.py not individually bound: 300 set not reproducible')
  sys.path.insert(0,str(candidates[0].parent));import draw;docs=[(str(i),a1_emit.encode(draw.make(i))) for i in seeds]
 elif kind=='new':
  import new_draw;docs=[(str(i),a1_emit.encode(new_draw.make(i))) for i in range(549,849)]
 elif kind=='E4':
  raw=(q/'stage/compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n')[:-1];docs=[(json.loads(x)['start'],x+b'\n') for x in raw]
 else:
  root=q/f'stage/compiler/m2/editions/{kind}/tests/documents';docs=[(p.stem,p.read_bytes()) for p in sorted(root.glob('*.json'))]
 for name,raw in docs[lo:hi]:print(json.dumps(case(name,raw),separators=(',',':')),flush=True)
