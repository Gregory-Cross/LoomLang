import pathlib,subprocess,json,hashlib,re,shutil
q=pathlib.Path(__file__).resolve().parents[1]; rev=q/'inputs/cloud-deliveries/2026-12-23-six-results';out=q/'postimages';out.mkdir(exist_ok=True)
records=[]
h=lambda b:hashlib.sha256(b).hexdigest()
for patch in ('lean/1-whole.patch','lean/2-text.patch','colour/fix.diff','large/0423.diff','large/0426.diff','struct/fix.patch','certs/domain.patch','digits/scale-zero.patch','digits/words.patch'):
 raw=(rev/patch).read_bytes();paths=re.findall(r'^--- a/(.+)$',raw.decode(),re.M);before={}
 for name in paths:
  src=q/'inputs'/name
  if not src.exists():continue
  target=out/name;target.parent.mkdir(parents=True,exist_ok=True)
  if not target.exists():shutil.copyfile(src,target)
  before[name]=h(target.read_bytes())
 if len(before)!=len(paths):
  records.append(dict(patch=patch,patch_sha256=h(raw),status='NOT APPLIED: missing exact preimage',missing=sorted(set(paths)-set(before))));continue
 # Do not edit prior delivery; exact diff must apply with no offset/fuzz.
 r=subprocess.run(['patch','--batch','--forward','--fuzz=0','-p1','-i',str((rev/patch).resolve())],cwd=out,capture_output=True,text=True)
 log=r.stdout+r.stderr
 ok=r.returncode==0 and not re.search(r'offset|fuzz|FAILED',log,re.I)
 records.append(dict(patch=patch,patch_sha256=h(raw),status='APPLIED exact'if ok else 'FAIL',log=log,files=[dict(path=n,old_sha256=before[n],new_sha256=h((out/n).read_bytes())) for n in before]));assert ok,log
(q/'delivery/PATCH-BINDINGS.json').write_text(json.dumps(records,indent=2)+'\n')
for r in records:print(r['patch'],r['status'],r.get('missing',[]))
