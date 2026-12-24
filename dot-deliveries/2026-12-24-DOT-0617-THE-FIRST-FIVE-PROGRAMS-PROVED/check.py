"""Check the new first-five proof packet, after exact bound core has been staged.
No installation or network activity; use only a caller-created scratch directory.
"""
import argparse,hashlib,json,os,pathlib,re,shutil,subprocess,sys
p=argparse.ArgumentParser();p.add_argument('--stage',required=True);p.add_argument('--lean-bin',required=True);p.add_argument('--lock',required=True);p.add_argument('--edition',choices=['e3','e4'],required=True);p.add_argument('--shelf',required=True)
a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;stage=pathlib.Path(a.stage).resolve();bin=pathlib.Path(a.lean_bin).resolve();lock=pathlib.Path(a.lock).resolve()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for r in json.loads((here/'PROGRAMS.json').read_text()):
 f=here/r['path'];assert sha(f)==r['sha256'];assert sha(pathlib.Path(a.shelf)/f.parent.name/f.name)==r['sha256']
# Core source/object binding, checked before using cached modules.
for ln in (here/'CACHE-MATCH.tsv').read_text().splitlines():
 s,path,obj=ln.split('\t');src=stage/'reference/lean'/path
 mod=pathlib.Path(path).relative_to(pathlib.Path(path).parts[0]).with_suffix('.olean')
 assert sha(src)==s,(src,'source mismatch')
 assert sha(stage/'olean'/mod)==obj,(mod,'object mismatch')
work=stage/('check-'+a.edition);work.mkdir()
for src in sorted((here/'proof'/a.edition).glob('*.lean')):
 text=re.sub(r'/-.*?-/|--[^\n]*','',src.read_text(),flags=re.S)
 # Quoted strings are diagnostic text, not declarations.
 text=re.sub(r'"(?:\\.|[^"\\])*"','',text)
 for token in ('sorry','axiom','native_decide','skipKernelTC','implemented_by','extern','csimp','unsafe'):
  assert not re.search(r'\b'+token+r'\b',text),(src,token)
 shutil.copyfile(src,work/src.name)
env={**os.environ,'LEAN_PATH':str(work)+':'+str(stage/'olean'),'PATH':str(bin)+':'+os.environ.get('PATH',''),'LEAN_NUM_THREADS':'1'}
def run(*args, capture=False):
 argv=['flock','-w','180',str(lock),'bash','-c','ulimit -v 8388608; exec timeout 150s "$@"','_',*map(str,args)]
 r=subprocess.run(argv,cwd=work,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 b=r.stdout
 if r.returncode or b'warning:' in b or b'error:' in b: raise RuntimeError((args,r.returncode,b.decode(errors='replace')[-3000:]))
 if not capture:print(b.decode(errors='replace'),end='')
 return b
modules=[]
for i in range(1,6):modules.extend([f'Program{i:02}',f'Proved{i:02}'])
for m in modules:run(bin/'lean','-j1','-s65536','-o',m+'.olean',m+'.lean')
audit=run(bin/'lean','-j1','-s65536','Audit617.lean')
assert re.search(rb'audited theorems: [1-9][0-9]*',audit)
expected=subprocess.check_output([sys.executable,str(here/'read617.py'),str(pathlib.Path(a.shelf).resolve())])
actual=run(bin/'lean','-j1','-s65536','--run','GraphRead617.lean',capture=True)
assert actual==expected
print('graph frames SHA256',hashlib.sha256(actual).hexdigest())
run(bin/'leanchecker',*[m for m in modules])
print('PASS exact five programs, statement audit and kernel re-read',a.edition)
