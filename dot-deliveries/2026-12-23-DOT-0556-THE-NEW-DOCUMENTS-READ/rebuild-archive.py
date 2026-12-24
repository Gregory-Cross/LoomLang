"""After concatenated public text patch applies, reconstruct archive without publishing raw events.
Run the frozen capture-model.mjs in private scratch on exact new starts/set slice, then this.
"""
import pathlib,sys,json,hashlib,lzma,csv
p=pathlib.Path(sys.argv[1]);raw=pathlib.Path(sys.argv[2]);h=lambda b:hashlib.sha256(b).hexdigest()
sums=dict(reversed(l.split('  ',1)) for l in (p/'SHA256SUMS').read_text().splitlines());expected={(x['name'],x['observer']):x for x in csv.DictReader((p/'expected.tsv').open(),delimiter='\t')}
old=lzma.decompress((p/'records.jsonl.xz').read_bytes());new=[]
for line in raw.open():
 n,o,t,exit,err=json.loads(line);x=expected[n,o];assert (exit,len(t.encode()),h(t.encode()))==(int(x['exit']),int(x['bytes']),x['sha256'])
 new.append((json.dumps([n,o,t],ensure_ascii=False,separators=(',',':'))+'\n').encode())
assert len(new)==544
b=lzma.compress(old+b''.join(new),format=lzma.FORMAT_XZ,preset=6)
assert h(b)==sums['records.jsonl.xz'];(p/'records.jsonl.xz').write_bytes(b)
print('archive exact',h(b))
