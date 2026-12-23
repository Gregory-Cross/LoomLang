import pathlib,json,hashlib,importlib.util,sys,collections
P=pathlib.Path(__file__).resolve().parent
# Load only helper definitions before restore/panel generation; no native action.
s=(P/'draw-replay.py').read_text();s=s[:s.index('arch=restore();')]
name='draw_recheck';ns={'__file__':str(P/'draw-replay.py'),'__name__':name};exec(compile(s,'draw-replay-helper','exec'),ns)
D=ns['D'];render=ns['render'];verify=ns['verify'];sha=ns['sha'];S=P/'R1-DRAW-SVG';out=[]
for row in map(json.loads,open(P/'R1-DRAW-RUNS.jsonl')):
 if row['cohort']=='grid':out.append({'key':row['key'],'source':'R1 original grid no calls; unchanged guard','match':row['match']});continue
 b=(P/'R1-DRAW-RAW'/(row['key']+'.jsonl')).read_bytes();assert sha(b)==row['stdout_sha256'];modes={}
 for mode in row['modes']:
  try:
   svg=render(b,mode);checks=verify(b,svg,mode);ok=all(checks.values());modes[mode]={'match':ok,'checks':checks,'sha256':sha(svg.encode())}
  except Exception as e:modes[mode]={'match':False,'error':str(e)};ok=False
  if ok:(S/(row['key']+'-'+mode+'-final.svg')).write_text(svg)
 out.append({'key':row['key'],'source':'same exact record','match':all(x['match']for x in modes.values()),'modes':modes})
(P/'R1-DRAW-RECOMPARE.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')
print(sum(x['match']for x in out),'/',len(out),'after narrowing host due guard')
# Original exact malformed-copy panel: reuse source case-generating part, without unbound earlier 0347 executable.
arch=ns['restore']();raw={pathlib.Path(k).stem:v for k,v in arch.items()if k.startswith('records/')and k.endswith('.jsonl')}
import copy
src=(P/'hostile_check.py').read_text()
start=src.index('def pack(');end=src.index('tmp=p/')
# Predefined exact raw data in place of old unbound files.
H={'json':json,'copy':copy,'load':lambda k:([json.loads(l)for l in raw[k].splitlines()],raw[k])}
exec(compile(src[start:end],'hostile-case-definitions','exec'),H)
rows=[]
for name,key,b,want,mode in H['cases']:
 try:D.parse(b,'E3',mode);err=None;svg=D.draw(*D.parse(b,'E3',mode),'hybrid','synthetic')
 except Exception as e:err=str(e);svg=None
 rows.append({'name':name,'key':key,'mode':mode,'input_sha256':sha(b),'expected_refuse':want,'refused':svg is None,'match':(svg is None)==want,'reason':err})
print('original hostile',sum(x['match']for x in rows),len(rows))
(P/'R1-HOSTILE-REPLAY.json').write_text(json.dumps(rows,indent=1)+'\n')
try:D.draw(*D.parse(raw['fresh-repeat-projection'],'E3','fresh-candidate'),'hybrid','linux-capture');fresh=False
except ValueError as e:fresh=True
assert fresh
print('future contradictory caller label refused')
