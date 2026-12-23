import pathlib,sys,json,hashlib,lzma,base64
d=pathlib.Path(__file__).parent;out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(exist_ok=False)
for r in json.loads((d/'ARCHIVES.json').read_text()):
 b=b''.join((d/n).read_bytes()for n in r['parts']);assert len(b)==r['base64_bytes']
 x=lzma.decompress(base64.b64decode(b,validate=True));assert hashlib.sha256(x).hexdigest()==r['sha256'] and len(x)==r['bytes']
 if out:(out/(r['name']+'.jsonl')).write_bytes(x)
 print(r['name'],len(x),r['sha256'])
