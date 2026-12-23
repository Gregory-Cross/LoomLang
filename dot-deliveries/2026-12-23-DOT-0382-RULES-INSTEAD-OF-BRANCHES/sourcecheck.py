from rewrite import *
import hashlib,subprocess
repo=Q.parent/'public-queue-r4/repo.git';base='49c09ddd647938657351d35596f18ebc79bb8036'
def sha(b):return hashlib.sha256(b).hexdigest()
m=load(folder('0302')/'evaluator/DEPENDENCIES.json')
for x in m['files']:
 p=x['path']
 if not(p=='reference/ocaml/run.py' or p.startswith('reference/ocaml/src/')):continue
 b=subprocess.check_output(['git','--git-dir='+str(repo),'show',base+':'+p]);assert sha(b)==x['sha256'] and len(b)==x['bytes'];print(p,sha(b),len(b))
im=Q.parent/'workshop-base356/build/evaluator';print('image',sha(im.read_bytes()),im.stat().st_size);assert sha(im.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
for p in folder('0302').rglob('DEPENDENCIES.json'):
 if 'evaluator' in p.parts:continue
 print('MANIFEST',p.relative_to(folder('0302')))
 m=load(p)
 for x in m.get('files',[]):
  path=x['path']
  try:b=subprocess.check_output(['git','--git-dir='+str(repo),'show',base+':'+path],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:print('ABSENT',path);continue
  if sha(b)!=x['sha256'] or len(b)!=x['bytes']:print('CHANGED',path,x['sha256'],sha(b),x['bytes'],len(b))
for line in (folder('0302')/'compiler/source-sha256.txt').read_text().splitlines():
 digest,path=line.split(None,1);path=path.strip()
 try:b=subprocess.check_output(['git','--git-dir='+str(repo),'show',base+':'+path],stderr=subprocess.DEVNULL)
 except subprocess.CalledProcessError:print('ABSENT',path);continue
 if sha(b)!=digest:print('CHANGED',path,digest,sha(b),len(b))
