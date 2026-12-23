"""Emit exact archived file to stdout; validates compressed and raw hashes and counts."""
import pathlib,json,hashlib,base64,gzip,sys
p=pathlib.Path(__file__).resolve().parent;d=json.load((p/'ARCHIVE-INDEX.json').open())[sys.argv[1]];h=hashlib.sha256();n=0;rows=0
for x in d['chunks']:
 b=(p/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];r=gzip.decompress(base64.b64decode(b));assert len(r)==x['raw_bytes'] and hashlib.sha256(r).hexdigest()==x['raw_sha256'] and r.count(b'\n')==x['rows'];h.update(r);n+=len(r);rows+=x['rows'];sys.stdout.buffer.write(r)
assert n==d['raw_bytes'] and rows==d['rows'] and h.hexdigest()==d['raw_sha256']
