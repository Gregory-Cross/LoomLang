import pathlib,sys,json,hashlib,subprocess,xml.etree.ElementTree as ET, resource
p=pathlib.Path(sys.argv[1]);d=p/'delivery'; src=next((p/'inputs').rglob('tuple-linked-exact.jsonl'))
raw=src.read_bytes(); rows=[json.loads(x) for x in raw.splitlines()]
def pack(x):return ('\n'.join(json.dumps(q,ensure_ascii=False) for q in x)+'\n').encode()
def altered(i,k,v):
    x=[json.loads(json.dumps(q)) for q in rows]
    x[i][k]=v;return pack(x)
cases=[('no LF',raw[:-1],'E3'),('no projection',b'\n'.join(raw.splitlines()[:-1])+b'\n','E3'),('explicit E2',raw,'E2'),('tag mismatch',altered(0,'edition','E2'),'E3'),('change balance',altered(1,'settled',[9,2]),'E3'),('change prefix',altered(1,'committed_prefix_after',7),'E3'),('unexpected kind',altered(0,'kind','other'),'E3'),('bad json',b'{\n{}\n','E3'),('wrong sample',altered(3,'projection',dict(rows[3]['projection'],available=[6,2])),'E3'),('duplicate final',raw+raw.splitlines()[-1]+b'\n','E3')]
badname=[json.loads(json.dumps(q)) for q in rows]
for f in badname[2]['fragments']:
    if f['phase']=='Commit': f['publication']['reference']=['formed',2]
cases.append(('skipped formation name',pack(badname),'E3'))
for name,data,edition in cases:
    f=p/'work'/'bad.jsonl';f.write_bytes(data)
    result=subprocess.run([sys.executable,'-B',str(d/'draw.py'),str(f),'--edition',edition,'--provenance','external-unverified'],capture_output=True,timeout=10)
    print(name,result.returncode,result.stdout.decode().strip()); assert result.returncode==2 and result.stdout.startswith(b'No picture:')
for f in sorted(list((d/'pictures').glob('*.svg'))+list((d/'comparison').glob('*.svg'))):
    ET.parse(f); print(f.name,f.stat().st_size,hashlib.sha256(f.read_bytes()).hexdigest())
print('max child RSS KiB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
