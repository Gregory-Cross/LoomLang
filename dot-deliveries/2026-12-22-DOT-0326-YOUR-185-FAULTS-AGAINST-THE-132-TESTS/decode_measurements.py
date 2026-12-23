"""Verify and emit the exact measurement JSONL to stdout, no filesystem writes."""
import pathlib,json,base64,gzip,hashlib,sys
root=pathlib.Path(__file__).resolve().parent;idx=json.load((root/'MEASUREMENTS-INDEX.json').open());h=hashlib.sha256();n=0;count=0
for x in idx['chunks']:
 b=(root/x['path']).read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];raw=gzip.decompress(base64.b64decode(b));assert len(raw)==x['raw_bytes'] and hashlib.sha256(raw).hexdigest()==x['raw_sha256'];assert raw.count(b'\n')==x['rows'];h.update(raw);n+=len(raw);count+=x['rows'];sys.stdout.buffer.write(raw)
assert n==idx['raw_bytes'] and count==idx['rows'] and h.hexdigest()==idx['raw_sha256']
