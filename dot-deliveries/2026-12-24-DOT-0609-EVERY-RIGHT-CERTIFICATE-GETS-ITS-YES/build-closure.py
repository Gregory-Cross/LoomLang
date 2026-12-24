import pathlib,sys,subprocess,re
q=pathlib.Path(sys.argv[1]).resolve();t=pathlib.Path((q/'workpath').read_text().strip());base=t/'reference/lean';out=t/'olean'
seen=set();ordered=[]
def find(module):
 prefix=module.split('.')[0]
 root={'LoomE3':'E3','LoomE4':'E4','Borrow':'E4','Shelf':'E3-shelf','Shelf4':'E4-shelf'}.get(prefix)
 if not root:return None,None
 return base/root,base/root/(module.replace('.','/')+'.lean')
def build(m):
 if m in seen:return
 seen.add(m);r,s=find(m)
 if s is None:return
 if not s.is_file():raise RuntimeError('missing bound staged source '+m)
 obj=out/(m.replace('.','/')+'.olean')
 if obj.is_file():return
 for line in s.read_text().splitlines():
  if not line.startswith('import '):continue
  for d in line.split()[1:]:build(d)
 obj.parent.mkdir(parents=True,exist_ok=True)
 log=q/'delivery'/('CLOSURE-'+m+'.log')
 with log.open('w') as f:
  rr=subprocess.run([str(q/'lean.sh'),'--root='+str(r),'-o',str(obj),str(s)],stdout=f,stderr=subprocess.STDOUT)
 print(m,rr.returncode,flush=True)
 if rr.returncode:raise RuntimeError('build failed '+m)
 ordered.append(m)
for m in sys.argv[2:]:build(m)
print('compiled',len(ordered))
