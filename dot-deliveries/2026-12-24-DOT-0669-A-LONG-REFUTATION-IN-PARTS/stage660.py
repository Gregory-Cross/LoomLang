import pathlib,shutil,subprocess,sys
q=pathlib.Path(sys.argv[1]);w=pathlib.Path(sys.argv[2]);i=q/'inputs';shutil.copytree(i/'reference/lean',w/'reference/lean',dirs_exist_ok=True)
for f in sorted((i/'cloud-deliveries/2026-12-24-last-lines-four/series').glob('*.patch')):
 s=''.join('diff --git '+x for x in f.read_text().split('diff --git ')[1:]if x.startswith('a/reference/lean/'))
 if not s:continue
 p=subprocess.run(['patch','-p1','--batch','--forward'],cwd=w,input=s,text=True,capture_output=True);print(f.name,p.returncode);assert p.returncode==0,p.stdout[-1000:]
for name in ['Meaning.lean','Reading.lean']:
 a=w/'reference/lean/E3-shelf/Shelf'/name;b=w/'reference/lean/E4-shelf/Shelf4'/name;b.parent.mkdir(parents=True,exist_ok=True);b.write_text(a.read_text().replace('LoomE3','LoomE4').replace('Shelf.Meaning','Shelf4.Meaning'))
