"""Recover the exact ordinary log bytes archived in this delivery; no native run."""
import argparse,base64,gzip,hashlib,json,pathlib
p=argparse.ArgumentParser();p.add_argument('archive',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
a.output.mkdir(parents=True,exist_ok=False)
for row in json.loads((a.archive/'INDEX.json').read_text()):
    if not row.get('parts'):continue
    seq=[]
    for part in row['parts']:
        raw=(a.archive/part['file']).read_bytes()
        assert len(raw)==part['bytes'] and hashlib.sha256(raw).hexdigest()==part['sha256']
        seq.append(raw.rstrip(b'\n'))
    b=gzip.decompress(base64.b64decode(b''.join(seq)))
    assert len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
    dest=a.output/row['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
