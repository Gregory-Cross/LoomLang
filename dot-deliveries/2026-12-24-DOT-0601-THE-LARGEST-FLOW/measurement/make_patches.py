"""Generate proposed textual patches from exact reconstructed previous package."""
import pathlib,json,hashlib,difflib,sys
Q=pathlib.Path(__file__).resolve().parents[1];D=Q/'delivery';old=pathlib.Path(sys.argv[1]);out=D/'patches';out.mkdir(exist_ok=True)
def diff(path,before,after):
 return 'diff --git a/'+path+' b/'+path+'\n'+''.join(difflib.unified_diff(before.splitlines(keepends=True) if before is not None else [],after.splitlines(keepends=True),fromfile='/dev/null' if before is None else 'a/'+path,tofile='b/'+path))
def patch(name,rows):
 s=''.join(diff(*r) for r in rows);(out/name).write_text(s);assert len(s.encode())<90000,(name,len(s.encode()))
prefix='reference/lean/E4-shelf/'
rows=[]
for f in sorted((D/'shelf').iterdir()):
 if f.is_file():rows.append(('examples/16-largest-flow/'+f.name,None,f.read_text()))
# keep source data patches individually under90K
patch('01-example.patch',[r for r in rows if not r[0].endswith(('program.json','update.json'))])
patch('02-source-graph.patch',[r for r in rows if r[0].endswith('program.json')])
patch('03-comparison-graph.patch',[r for r in rows if r[0].endswith('update.json')])
proof=[]
for name in ('Math','Program','Meaning','Raw','Typed','MainRaw','Balance','Whole','Examples'):
 proof.append((prefix+'Shelf4/Flow/'+name+'.lean',None,(D/'proof'/f'{name}.lean').read_text()))
proof.append((prefix+'Shelf4/Flow.lean',None,(D/'proof/Flow.lean').read_text()))
patch('04-math-program.patch',proof[:2]);patch('05-source-proof.patch',proof[2:])
new=[(prefix+'data/program-16.json',None,(D/'shelf/program.json').read_text()),(prefix+'checks/FlowAudit.lean',None,(D/'proof/Audit.lean').read_text()),(prefix+'checks/check_flow.py',None,(D/'proof/check_flow.py').read_text())]
patch('06-theorem-graph-check.patch',new)
reg=[]
for rel in ('Shelf4.lean','THEOREMS.md','DEFINITIONS.md','checks/check.py'):
 b=(old/rel).read_text();a=b
 if rel=='Shelf4.lean':a+='\nimport Shelf4.Flow\n'
 elif rel=='THEOREMS.md':a+='\nProgram16: Flow16.certificate_optimal, LoomE4.FlowShelf.ordinaryYes and valueYes; exact submitted input, feasible net flow and maximum over same capacity-labelled edge positions. Concrete sample_returns/cycle_returns show nonvacuity. checks/FlowAudit.lean checks exact headers and standard axioms; checks/check_flow.py is a separate narrow diagnostic.\n'
 elif rel=='DEFINITIONS.md':a+='\nProgram16 input [n,s,t,edges,cut,value]; each directed edge [u,v,c,f], duplicate positions distinct, loops and incoming source allowed. Tight cut with bit s=1 and bit t=0; cut capacity equals net value.\n'
 else:
  a=a.replace('"15":"Shelf4.Matching.Program"}','"15":"Shelf4.Matching.Program","16":"Shelf4.Flow.Program"}').replace('"15":"MatchingGenerated.program"}','"15":"MatchingGenerated.program","16":"FlowGenerated.program"}')
  a=a.replace('for name in ("Statements","Audit"):','for name in ("Statements","Audit","FlowAudit"):').replace('for n in ("08","10","15"):','for n in ("08","10","15","16"):')
 assert a!=b
 reg.append((prefix+rel,b,a))
patch('07-register.patch',reg)
p=old/'pins.json';b=p.read_text();m=json.loads(b);m['dependencies']['E4-shelf']+=' + 0601 proposed flow'
rr={x['path']:x for x in m['files']}
for path,_,a in proof+new+reg:
 rel=path.removeprefix('reference/lean/');raw=a.encode();rr[rel]=dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
m['files']=[rr[k] for k in sorted(rr)]
patch('08-pins.patch',[(prefix+'pins.json',b,json.dumps(m,indent=2)+'\n')])
print('patches',len(list(out.glob('*.patch'))))
