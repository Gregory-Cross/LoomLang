import pathlib,subprocess,os,sys
root=pathlib.Path('.')
seen=set()
def build(m):
 if m in seen:return
 p=root/(m.replace('.','/')+'.lean')
 if not p.exists():return
 for l in p.read_text().splitlines():
  if l.startswith('import '):
   for s in l.split()[1:]:build(s)
 seen.add(m)
 if p.with_suffix('.olean').exists():return
 print('COMPILE',m,flush=True)
 subprocess.run([os.environ['LEAN_BIN'],'-j1','-s131072','-o',str(p.with_suffix('.olean')),str(p)],check=True,timeout=120)
build(sys.argv[1])
