import pathlib,hashlib,re,subprocess,sys
q=pathlib.Path('q0538').resolve();src=q/'stage';p=q/'inputs/cloud-deliveries/2026-12-23-edition-four-final/patches';patches=[next(p.glob(f'{i}-*.patch')) for i in range(1,11)]+[q/'inputs/cloud-deliveries/2026-12-23-integers/patches/11-integers.patch']
for pt in patches:
 print('PATCH',pt.name,flush=True);bad=[]
 for diff in pt.read_text().split('diff --git ')[1:]:
  a=diff.splitlines()[0].split(' ')[0][2:];m=re.search(r'^index ([a-f0-9]+)\.\.([a-f0-9]+)',diff,re.M)
  if not m or not a.startswith('reference/ocaml/'):continue
  old=m[1];f=src/a
  b=f.read_bytes() if f.is_file() else None;h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() if b is not None else None
  if old!='0'*len(old) and (not h or not h.startswith(old)):bad.append((a,old,h))
  elif old=='0'*len(old) and b is not None:bad.append((a,'absent',h))
 if bad:
  print('PREIMAGE MISMATCH:',bad);sys.exit(1)
 for flag in ['--check','']:
  cmd=['git','apply','--include=reference/ocaml/**']+([flag] if flag else [])+[str(pt)]
  r=subprocess.run(cmd,cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='');
  if r.returncode:sys.exit(r.returncode)
 print('APPLIED',flush=True)
