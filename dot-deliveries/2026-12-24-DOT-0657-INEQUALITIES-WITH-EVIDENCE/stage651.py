import pathlib,sys,shutil,subprocess
q=pathlib.Path(sys.argv[1]);stage=pathlib.Path(sys.argv[2]);i=q/'inputs'
shutil.copytree(i/'reference/lean',stage/'reference/lean',dirs_exist_ok=True)
for f in sorted((i/'cloud-deliveries/2026-12-24-last-lines-four/series').glob('*.patch')):
 s=''.join('diff --git '+a for a in f.read_text().split('diff --git ')[1:]if a.startswith('a/reference/lean/'))
 if not s:continue
 p=subprocess.run(['patch','-p1','--batch','--forward'],cwd=stage,input=s,text=True,capture_output=True);print(f.name,p.returncode)
 if p.returncode:print(p.stdout[-1000:]);raise SystemExit(2)
for n in ('Meaning.lean','Reading.lean'):
 src=stage/'reference/lean/E3-shelf/Shelf'/n;dest=stage/'reference/lean/E4-shelf/Shelf4'/n;dest.parent.mkdir(parents=True,exist_ok=True)
 dest.write_text(src.read_text().replace('LoomE3','LoomE4').replace('Shelf.Meaning','Shelf4.Meaning'))
