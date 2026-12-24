import pathlib,subprocess,sys,re
q=pathlib.Path(sys.argv[1]).resolve();tree=q/'work/tree';src=q/'inputs/cloud-deliveries'
base=next(src.glob('*three-installs/p'));e4=next(src.glob('*edition-four-final/series'))
# include all changes to runtime/machine/integration/tools/reference sources required by compiler/reference; docs and test files only when bound/preimage or new.
prefixes=('compiler/m2/machine/','compiler/m2/runtime/','compiler/m2/integration/','reference/ocaml/src/','reference/ocaml/run.py','compiler/m2/editions/E4/')
for p in sorted(base.glob('*.patch'))+sorted(e4.glob('*.patch')):
 if p.name.startswith('04-'):continue
 raw=p.read_bytes();chunks=re.split(b'(?=^diff --git )',raw,flags=re.M);want=[]
 for ch in chunks:
  if not ch.startswith(b'diff --git '):continue
  path=ch.split(b'\n',1)[0].split(b' b/',1)[-1].decode()
  if path.startswith(prefixes):want.append(ch)
 if not want:continue
 b=b''.join(want)
 for args in (['git','apply','--check','-'],['git','apply','-']):
  r=subprocess.run(args,input=b,cwd=tree,capture_output=True);print(p.name,len(want),args[2] if len(args)>3 else 'apply',r.returncode,r.stderr.decode()[:500],flush=True)
  if r.returncode:raise SystemExit('blocked')
