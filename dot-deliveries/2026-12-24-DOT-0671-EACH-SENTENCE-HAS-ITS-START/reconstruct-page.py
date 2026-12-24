"""Reconstruct only the exact E4 affirmative-specification pages in fresh scratch.
No evaluator or compiler modification, no execution of patch contents as code.
"""
import hashlib,pathlib,re,sys,subprocess
Q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);D=Q/'inputs/cloud-deliveries/2026-12-24-last-form'
files=[D/'series/2-edition.patch',D/'series/5-last-place.patch',D/'page/11-page-words.patch']
T.mkdir(parents=True,exist_ok=True)
for p in files:
 data=p.read_bytes();parts=re.split(b'(?=^diff --git )',data,flags=re.M)
 subset=b''.join(x for x in parts if re.match(br'diff --git a/compiler/m2/editions/E4/(EDITION|MEMBERS|WORDS|DIVISION-PRICE)\.md ',x))
 subprocess.run(['patch','-p1','--batch'],cwd=T,input=subset,check=True)
data=files[0].read_bytes()
parts=re.split(b'(?=^diff --git )',data,flags=re.M)
desc=b''.join(x for x in parts if x.startswith(b'diff --git a/compiler/m2/editions/E4/descriptor.json '))
subprocess.run(['patch','-p1','--batch'],cwd=T,input=desc,check=True)
p=T/'compiler/m2/editions/E4'
for f in sorted(p.iterdir()):
 b=f.read_bytes();print(f.name,len(b),hashlib.sha256(b).hexdigest())
