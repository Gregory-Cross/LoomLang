"""Emit verified raw bytes for one panel member; pass starts.jsonl, starts-meta.jsonl or reference-results.jsonl."""
import sys,pathlib,json,hashlib,gzip,base64
root=pathlib.Path(__file__).resolve().parent;d=json.load((root/'PANEL-INDEX.json').open())[sys.argv[1]];h=hashlib.sha256();n=0;rows=0
for c in d['chunks']:
 b=(root/c['path']).read_bytes();assert len(b)==c['bytes'] and hashlib.sha256(b).hexdigest()==c['sha256'];r=gzip.decompress(base64.b64decode(b));assert len(r)==c['raw_bytes'] and hashlib.sha256(r).hexdigest()==c['raw_sha256'] and r.count(b'\n')==c['rows'];h.update(r);n+=len(r);rows+=c['rows'];sys.stdout.buffer.write(r)
assert h.hexdigest()==d['raw_sha256'] and n==d['raw_bytes'] and rows==d['rows']
