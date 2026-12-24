"""Candidate patch changes only docs/start and adds complete tutorial starts."""
import pathlib,difflib,hashlib,subprocess,shutil,json
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery'
files={f'docs/start/{p.name}':p for p in (d/'docs/start').iterdir() if p.is_file()}
for p in sorted((d/'examples').glob('*.json')):
 files[f'docs/start/long-loop-starts/{p.name}']=p
output=[]
scratch=q/'patch-check';scratch.mkdir(exist_ok=True)
for name,path in sorted(files.items()):
    old=q/'inputs'/name
    if old.exists():before=old.read_text();a='a/'+name
    else:before='';a='/dev/null'
    after=path.read_text()
    output.extend(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile=a,tofile='b/'+name))
    if before:
        target=scratch/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(old,target)
patch=d/'LONG-LOOPS.patch';patch.write_text(''.join(output))
p=subprocess.run(['patch','-p1','--dry-run','-i',str(patch)],cwd=scratch,capture_output=True,text=True)
assert p.returncode==0,p.stderr
print(p.stdout,end='')
p=subprocess.run(['patch','-p1','-i',str(patch)],cwd=scratch,capture_output=True,text=True)
assert p.returncode==0,p.stderr
print(p.stdout,end='')
for name,path in sorted(files.items()):
 assert (scratch/name).read_bytes()==path.read_bytes(),name
print('PATCH exact byte comparison PASS',len(files),'files')
print('PATCH digest',hashlib.sha256(patch.read_bytes()).hexdigest())
