import pathlib,hashlib,re,subprocess,json,sys
q=pathlib.Path('q0542').resolve();src=q/'stage';src.mkdir(exist_ok=True);base='875e89adacfd5bb1d9f25c46ac66f5e5d81348d2'
fs=json.loads((q/'public-inputs.json').read_text())['files']
for f in fs:
 if f['commit']!=base:continue
 p=src/f['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((q/'inputs'/f['path']).read_bytes())
p=q/'inputs/cloud-deliveries/2026-12-23-edition-four-reader/patches';paths=[next(p.glob(f'{i}-*.patch')) for i in range(1,18)];p=q/'inputs/cloud-deliveries/2026-12-23-last-place-final/patches';paths +=[p/x for x in ['1-last-place.patch','2-room-in-driver.patch','3-named-calls.patch','4-kept-tests.patch','5-page-on-fourteen.patch','6-shelf.patch']]
log=[]
for pt in paths:
 print('PATCH',pt.parent.parent.name,pt.name,flush=True);bad=[];selected=[]
 for diff in pt.read_text().split('diff --git ')[1:]:
  a=diff.splitlines()[0].split(' ')[0][2:];m=re.search(r'^index ([a-f0-9]+)\.\.([a-f0-9]+)',diff,re.M)
  if not m: bad.append((a,'index absent'));continue
  old=m[1];f=src/a;b=f.read_bytes() if f.is_file() else None;h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() if b is not None else None
  exact=(h is None if old=='0'*len(old) else h is not None and h.startswith(old))
  if not exact:bad.append((a,old,h));continue
  selected.append(a)
 if bad:print('SKIPPED',bad,flush=True)
 if not selected:continue
 # exact selected files only; includes (not broad/fuzzy) in full bound patch
 incl=['--include='+a for a in selected]
 for flag in ['--check','']:
  r=subprocess.run(['git','apply',*incl]+([flag] if flag else [])+[str(pt)],cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);print(r.stdout.decode(),end='');
  if r.returncode:print('APPLY FAILED',flush=True);sys.exit(r.returncode)
 # Verify postimages for each applicable file including deletion.
 for diff in pt.read_text().split('diff --git ')[1:]:
  a=diff.splitlines()[0].split(' ')[0][2:];m=re.search(r'^index ([a-f0-9]+)\.\.([a-f0-9]+)',diff,re.M)
  if a not in selected:continue
  end=m[2];f=src/a;b=f.read_bytes() if f.is_file() else None;h=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest() if b is not None else None
  assert (h is None if end=='0'*len(end) else h is not None and h.startswith(end)),(a,end,h)
 log.append({'patch':pt.parent.parent.name+'/'+pt.name,'exact':selected,'skipped':bad})
 print('APPLIED EXACT',len(selected),flush=True)
(q/'delivery/PATCH-STATUS.json').write_text(json.dumps(log,indent=2)+'\n')
