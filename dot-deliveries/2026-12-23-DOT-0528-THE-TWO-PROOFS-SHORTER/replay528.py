import hashlib,json,subprocess,shutil,pathlib
q=pathlib.Path('q0528');d=q/'delivery';rep=q/'work/replay528';rep.mkdir(exist_ok=True)
for p in (q/'inputs').rglob('*'):
 if p.is_file() and 'dot-deliveries' not in p.parts:
  x=rep/p.relative_to(q/'inputs');x.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,x)
first=d/'01-0504.patch'
for path in [first]:
 subprocess.run(['patch','-p1','--batch','--dry-run','-i',str(path.resolve())],cwd=rep,check=True)
 subprocess.run(['patch','-p1','--batch','-i',str(path.resolve())],cwd=rep,check=True)
for stage in json.loads((d/'PATCH-STAGES.json').read_text()):
 raw=b''.join((d/x['path']).read_bytes() for x in stage['parts'])
 assert hashlib.sha256(raw).hexdigest()==stage['sha256']
 for path,v in stage['files'].items():
  f=rep/path;h=hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None
  assert h==v['before'],(path,h,v['before'])
 for cmd in [['patch','-p1','--batch','--dry-run'],['patch','-p1','--batch']]:subprocess.run(cmd,cwd=rep,input=raw,check=True)
 for p,v in stage['files'].items():assert hashlib.sha256((rep/p).read_bytes()).hexdigest()==v['after']
 print(stage['name'],'exact files',len(stage['files']))
print('All stage pre/post hashes verified')
