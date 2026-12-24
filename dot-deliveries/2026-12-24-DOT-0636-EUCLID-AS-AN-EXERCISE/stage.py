import json,hashlib,pathlib,shutil,subprocess,sys
Q=pathlib.Path(sys.argv[1]); W=pathlib.Path(sys.argv[2])
W.mkdir(exist_ok=False)
data=json.loads((Q/'public-inputs.json').read_bytes()); pin=data['pin']
for record in data['files']:
    p=Q/'inputs'/record['path']; b=p.read_bytes()
    assert len(b)==record['bytes'] and hashlib.sha256(b).hexdigest()==record['sha256']
    if record['commit']==pin:
        dst=W/record['path']; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(b)
print('verified',len(data['files']),'base copied',sum(r['commit']==pin for r in data['files']))
root=Q/'inputs/cloud-deliveries/2026-12-24-three-proofs-read'
patches=sorted(root.glob('clean/0[1-6]-*.patch'))+sorted(root.glob('series/0[2-4]-*.patch'))+sorted(root.glob('clean/1[01]-*.patch'))
assert len(patches)==11
root2=Q/'inputs/cloud-deliveries/2026-12-24-proofs-joined/e3'
patches += sorted(root2.glob('05-*.patch'))
for p in patches:
    r=subprocess.run(['patch','--batch','--forward','--fuzz=0','-p1'],input=p.read_bytes(),cwd=W,capture_output=True)
    print(p.name,'exit',r.returncode)
    if r.returncode: print(r.stdout.decode(errors='replace')[-2000:]); print(r.stderr.decode(errors='replace')[-500:]);sys.exit(1)
