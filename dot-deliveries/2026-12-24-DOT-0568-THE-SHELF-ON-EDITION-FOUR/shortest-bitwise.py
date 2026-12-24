"""Separately frozen alternative, not the main selected program 09."""
import pathlib,sys,json,importlib.util,copy
q=pathlib.Path(sys.argv[1]).resolve()
p=q/'delivery/programs/09.json'
d=json.loads(p.read_bytes());defs=d['program']['definitions']
def new(f,A,u,v):
 # mask bits already checked by public checker. Both fields evaluated, implication = (not x) or y.
 n=lambda x:['local',f+'.'+x]
 def g(a,i):return ['get',a,i]
 sites={'s0':['call','eq',['s1','one1']],'s1':['prim','or',['s2','s6']],'s2':['prim','xor',['s3','one2']],
        's3':g('A0','s4'),'A0':n(A),'s4':['prim','sub',['u0','one3']],'u0':n(u),'one3':['literal','one'],
        'one2':['literal','one'],'s6':g('A1','s7'),'A1':n(A),'s7':['prim','sub',['v0','one4']],'v0':n(v),'one4':['literal','one'],'one1':['literal','one']}
 defs[f]={'parameters':[A,'u','v'],'root':'s0','sites':sites}
new('forward','S','u','v');new('backward','T','v','u')
# syntactically parameters order same as original; both v and u in scope
path=q/'delivery/09-bitwise-candidate.json'
path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
if sys.argv[2]=='run':
 sp=importlib.util.spec_from_file_location('s',q/'delivery/run-shelf.py');s=importlib.util.module_from_spec(sp);sp.loader.exec_module(s)
 for row in json.loads((q/'delivery/CASES.json').read_bytes()):
  if row['program']!='09' or row['cohort']!='primary':continue
  doc,_,claim=s.shelf.make_start(d,'shortest',row['input']);doc['context']['descriptors']['profile']='a4-pair';b=s.shelf.raw(doc)
  z=s.capture([s.ev,doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],b,seconds=35)
  z.update(id=row['id'],claim=claim,expected=row['expected']);print(json.dumps(z,ensure_ascii=False),flush=True)
