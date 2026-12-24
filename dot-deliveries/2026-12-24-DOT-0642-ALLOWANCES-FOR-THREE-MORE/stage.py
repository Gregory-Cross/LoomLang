import pathlib,sys,subprocess,shutil
Q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);I=Q/'inputs'
shutil.copytree(I/'reference/lean',T/'reference/lean',dirs_exist_ok=True)
F=I/'cloud-deliveries/2026-12-24-three-proofs-read'
patches=[next((F/'clean').glob(f'{i:02d}-*.patch')) for i in range(1,7)]+[next((F/'series').glob(f'{i:02d}-*.patch')) for i in (2,3,4)]+[next((F/'clean').glob(f'{i:02d}-*.patch')) for i in (10,11)]
F=I/'cloud-deliveries/2026-12-24-proofs-joined/e3'
patches+=list(sorted(F.glob('*.patch')))
for p in patches:
 s=''.join('diff --git '+x for x in p.read_text().split('diff --git ')[1:] if x.startswith('a/reference/lean/'))
 if not s:continue
 r=subprocess.run(['patch','-p1','--batch','--forward'],input=s,text=True,cwd=T,capture_output=True)
 print(p.name,r.returncode,len(s))
 if r.returncode:print(r.stdout[-1000:]);raise SystemExit(2)
