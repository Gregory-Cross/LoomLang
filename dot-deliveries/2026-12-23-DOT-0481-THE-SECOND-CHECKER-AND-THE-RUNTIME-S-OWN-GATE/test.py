import pathlib, json, re, hashlib, sys, copy, importlib.util, subprocess, resource
Q=pathlib.Path(__file__).resolve().parent.parent;D=Q/'delivery';I=Q/'inputs';W=Q/'work';W.mkdir(exist_ok=True)
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sys.path.insert(0,str(I/'compiler/m2/machine'))
import a1_emit,a2_subject
P=next((I/'dot-deliveries').glob('*0473*'))
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=load('old',P/'certify.py');new=load('new',D/'certify.py')
def sha(b):return hashlib.sha256(b).hexdigest()
def subject(d):return sha(a2_subject.record(d))
def emit(d):return a1_emit.emit(a1_emit.written(d),'production')[0]
def read(n):return json.loads((P/'blind-goods'/(n+'.json')).read_bytes())
def log(name,row):
 with (D/(name+'.jsonl')).open('a') as f:f.write(json.dumps(row)+'\n')
def both(d,c,sub=None):
 sub=subject(d) if sub is None else sub
 return [old.check(d,c,sub),new.check(d,c,sub)]
def variant(d,n):
 d=copy.deepcopy(d);d['start']='gate481-'+str(n);d['context']['program']='Gate'+str(n)
 # produce distinct sites by adding leading let with unused natural literal in entry or using arithmetic on it
 e=d['program']['definitions']['d']; e['sites']['extra']=['literal','one']; e['sites']['pref']=['let','extra',e['root']];e['root']='pref'
 return d
docs=[]
for n in range(200):
 stem=['self','cross','shared','rules','deep'][n%5]
 d=variant(read(stem),n)
 # Distinct program structures; different number of prefix wrappers and occasional get/length/add/sub.
 e=d['program']['definitions']['d']
 for j in range(n//5):
  k='p'+str(j);v='v'+str(j);e['sites'][v]=['literal','one'];e['sites'][k]=['let',v,e['root']];e['root']=k
 docs.append(d)
# A plain profile, length/get and sub, distinct controls.
for n,sites in enumerate([
 {'r':['get','p','z'],'p':['tuple',['x','y']],'x':['local','d.p'],'y':['literal','one'],'z':['literal','zero']},
 {'r':['length','p'],'p':['tuple',['x','y']],'x':['local','d.p'],'y':['literal','one']},
 {'r':['prim','sub',['x','y']],'x':['local','d.p'],'y':['literal','one']}]):
 d=read('shared');d['start']='op'+str(n);d['program']['definitions']['d']={'parameters':['p'],'root':'r','sites':sites};d['context']['descriptors']['profile']='a3a-pair';docs.append(d)
(D/'PANEL-FREEZE.json').write_text(json.dumps([{'start':d['start'],'sha256':sha(a1_emit.written(d))} for d in docs],indent=2)+'\n')
for d in docs:
 try:c=emit(d);a,b=both(d,c);log('PANEL',dict(start=d['start'],source=sha(c),old=a,new=b))
 except Exception as e:log('PANEL',dict(start=d['start'],emit_refusal=str(e)[:180]))
# exact source-level grammar mutations
for name,stem,fn in [
 ('tags-order','rules',lambda s:re.sub(r'(static const struct case_tag tags_6.*\n)(static const pattern heads_6.*\n)',r'\2\1',s)),
 ('formals-alias','rules',lambda s:s.replace('formals_1,','formals_01,')),
 ('unused-label','shared',lambda s:s.replace('activation f={.cells=frame};\n','activation f={.cells=frame};\nbody:\n')),
 ('rule-cell-zero','rules',lambda s:s.replace('tags_6+0,1,1,','tags_6+0,1,0,')),
 ('analysis-cell-zero','self',lambda s:re.sub(r'(static const arm arms_\d+\[\]=\{\{\d+,)\d+,',r'\g<1>0,',s)),
 ]:
 d=read(stem);c=emit(d);m=fn(c.decode()).encode(); assert m!=c,(name,c.decode()[:300])
 log('MUTANTS',dict(id=name,source=sha(m),good=both(d,c),trial=both(d,m)))
 (W/(name+'.c')).write_bytes(m);(W/(name+'.json')).write_bytes(a1_emit.written(d))
# CLI: actual invocation on the generated source and bound digest
d=read('shared');c=emit(d);a=W/'start.json';b=W/'good.c';a.write_bytes(a1_emit.written(d));b.write_bytes(c);bad=W/'bad.json';bad.write_text('{')
for n,args in [('right',[a,b,subject(d)]),('wrong',[a,b,'0'*64]),('none',[a,b]),('broken',[bad,b,subject(d)]),('missing',[W/'absent.json',b,subject(d)])]:
 p=subprocess.run([sys.executable,'-B',str(D/'certify.py'),*map(str,args)],capture_output=True,timeout=15)
 log('CLI',dict(id=n,exit=p.returncode,out=p.stdout.decode().splitlines()[0].replace(str(Q),'q0481')[:200] if p.stdout else '',stderr_sha256=sha(p.stderr)))
