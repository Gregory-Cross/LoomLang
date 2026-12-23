"""Current exact 180 named example and 20 derived files, prior helper rules."""
import pathlib,json,ast,fcntl,hashlib
from capture64 import capture,sha
p=pathlib.Path('q0413');a=next((p/'inputs/dot-deliveries').glob('*0302*/evaluator'))
env={'json':json}
for file,wanted in [('check.py',{'observation','check_expected','lines'}),('compare-r2.py',{'render','final_row'})]:
 nodes=[n for n in ast.parse((a/file).read_text()).body if isinstance(n,ast.FunctionDef)and n.name in wanted]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),file,'exec'),env)
c=json.loads((p/'inputs/compiler/m2/editions/E3/checks.json').read_text());root=p/'fixture-replay/compiler/m2/editions/E3'
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for derived,rows in [(False,c['examples']),(True,c['derived_predictions'])]:
  for name,expected in rows.items():
   f=root/('derived/'+name+'.json'if derived else expected['file'])
   if not f.exists():print(json.dumps(dict(name=name,status='NOT_RUN-missing-bound-file')));continue
   b=f.read_bytes();d=json.loads(b)
   for o in ('ordinary','linked-exact'):
    r,x,y=capture(p/'build/evaluator',[d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],b,5)
    diff={};obs={}
    try:
     status=dict(exit=r['exit'],incomplete=r['incomplete'])
     obs=env['observation'](env['lines'](x),status)
     diff=env['check_expected'](obs,expected,o,derived)
     if 'result'in diff and isinstance(expected['result'],list)and env['render'](expected['result'])==diff['result']['actual']:del diff['result']
     if derived:
      ra=env['final_row'](x)
      if ra!=(expected['last']['row'],expected['last']['axis']):diff['last.row_axis']=ra
    except (ValueError,KeyError,TypeError,IndexError)as e:diff['parse']=str(e)
    if r['incomplete']:diff['incomplete']=r['incomplete']
    print(json.dumps(dict(name=name,observer=o,derived=derived,match=not diff,differences=diff,input_sha256=sha(b),actual=obs,**r),ensure_ascii=False),flush=True)
