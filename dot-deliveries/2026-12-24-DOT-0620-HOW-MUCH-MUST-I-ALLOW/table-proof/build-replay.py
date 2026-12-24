import pathlib,subprocess,re,hashlib,os,sys,shutil
r=pathlib.Path('q0620').resolve(); h=r/'table-helper'; t=pathlib.Path((h/'workpath').read_text().strip())
root=pathlib.Path.cwd(); lean=root/'q0327/toolchain/lean-4.34.0-linux/bin/lean'; lock=root/'loom-workshop-r5/build.lock'
source=t/'reference/lean'; roots=[source/'E3',source/'E3-shelf']; ole=t/'olean';ole.mkdir(exist_ok=True); cache=pathlib.Path(os.environ.get('CACHE0617','/nonexistent-cache'))
cachemap={}
for line in (r/'inputs/dot-deliveries/2026-12-24-DOT-0617-THE-FIRST-FIVE-PROGRAMS-PROVED/CACHE-MATCH.tsv').read_text().splitlines():
 a,p,b=line.split('\t'); cachemap[p]=(a,b)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seen=set()
def build(m):
 if m in seen:return
 seen.add(m)
 p=pathlib.Path(m.replace('.','/')+'.lean'); src=next((x/p for x in roots if (x/p).is_file()),None)
 if src is None:return
 for line in src.read_text().splitlines():
  if line.startswith('import '): 
   for d in line.split()[1:]:build(d)
 dest=ole/p.with_suffix('.olean'); dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():return
 src_rel=str(src.relative_to(source)); old=cache/p.with_suffix('.olean')
 if src_rel in cachemap and old.is_file() and (sha(src),sha(old))==cachemap[src_rel]:
  shutil.copy2(old,dest);print('cache',src_rel,*cachemap[src_rel],flush=True);return
 env=dict(os.environ, LEAN_PATH=str(ole),LEAN_NUM_THREADS='1')
 print('build',m,sha(src),flush=True)
 subprocess.run(['flock','-w','180',str(lock),'sh','-c','ulimit -v 8388608; exec timeout 150 "$@"','sh',str(lean),'-j1','-s131072','-o',str(dest),str(src.relative_to(next(x for x in roots if src.is_relative_to(x))))],cwd=next(x for x in roots if src.is_relative_to(x)),env=env,check=True)
build('Shelf.Table.Typed')
