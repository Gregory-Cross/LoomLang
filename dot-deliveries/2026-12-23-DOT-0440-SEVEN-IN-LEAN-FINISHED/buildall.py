import pathlib,subprocess,os
root=pathlib.Path('.')
seen=set()
def build(s):
 if s in seen:return
 p=root/(s.replace('.','/')+'.lean')
 if not p.exists():return
 for line in p.read_text().splitlines():
  if line.startswith('import '):
   for m in line.split()[1:]:build(m)
 seen.add(s)
 if p.with_suffix('.olean').exists():return
 print('COMPILE',s,flush=True)
 subprocess.run([os.environ['LEAN_BIN'],'-j1','-s131072','-o',str(p.with_suffix('.olean')),str(p)],check=True,timeout=120)
build('AuditUnified')
