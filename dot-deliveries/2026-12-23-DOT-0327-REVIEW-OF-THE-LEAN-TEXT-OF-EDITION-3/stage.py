from pathlib import Path
import json,hashlib,subprocess
Q=Path(__file__).resolve().parents[1];G=Q.parent/'public-queue-r4/repo.git';S=Q/'peer';source='reference/lean/E3/';commit='e907dbfa48186d2007b150dc279f3aaf09d43cc2';SHA=lambda b:hashlib.sha256(b).hexdigest()
def git(*a):return subprocess.check_output(['git',f'--git-dir={G}',*a])
files=json.load((Q/'public-inputs.json').open())['files'];assert all(SHA((Q/'inputs'/x['path']).read_bytes())==x['sha256'] and (Q/'inputs'/x['path']).stat().st_size==x['bytes'] for x in files)
for name in git('ls-tree','-r','--name-only',commit,source).decode().splitlines():
 b=git('show',commit+':'+name);relative=name.removeprefix(source);p=S/relative;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);files.append({'path':name,'sha256':SHA(b),'bytes':len(b),'commit':commit})
print('staged public blobs',len(files),'Lean subtree',len(list(S.rglob('*.*'))))
(Q/'delivery/INPUT_BINDINGS.json').write_text(json.dumps({'number':327,'base':'e28a039cd2a833427b9fce6cfe2321a429c5151c','files':files},separators=(',',':'))+'\n')
