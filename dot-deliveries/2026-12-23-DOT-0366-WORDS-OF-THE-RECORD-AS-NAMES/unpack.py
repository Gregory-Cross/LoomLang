"""Verify/recover the archived exact inputs/receipts. No executable source."""
import argparse,base64,hashlib,io,json,lzma,pathlib,re
p=argparse.ArgumentParser();p.add_argument('archive',choices=['name_records','corpus_records','ground_records','collision_records','plan','supp_plan','case_results','corpus_results','unclassified_data_tokens']);p.add_argument('--out',type=pathlib.Path);p.add_argument('--id',action='append');a=p.parse_args()
root=pathlib.Path(__file__).resolve().parent
x=json.loads((root/'ARCHIVE-INDEX.json').read_text())[a.archive]
compressed=base64.b64decode(b''.join((root/n).read_bytes().strip()for n in x['chunks']),validate=True)
h=hashlib.sha256();count=0;size=0
def hashpart(b):
 global size
 h.update(b);size+=len(b);return b
with lzma.LZMAFile(io.BytesIO(compressed),'rb') as f:
 if a.archive.endswith('_records'):
  if a.out:a.out.mkdir()
  while True:
   line=f.readline()
   if not line:break
   z=json.loads(hashpart(line));fields=[]
   for k in ('input','stdout','stderr'):
    b=hashpart(f.read(z[k+'_bytes']));assert len(b)==z[k+'_bytes'] and hashlib.sha256(b).hexdigest()==z[k+'_sha256'];fields.append(b)
   count+=1
   if a.out and (not a.id or z['id'] in a.id):
    # Generated ids and observer strings only; no archive traversal.
    name=z['id']+'-'+z['observer'].replace(' ','_')
    if not re.fullmatch(r'[A-Za-z0-9_.-]+',name):raise ValueError('unsafe archive name')
    for suffix,b in zip(('.json','.jsonl','.stderr'),fields):(a.out/(name+suffix)).write_bytes(b)
  assert count==x['records']
 else:
  b=hashpart(f.read())
  if a.out:a.out.write_bytes(b)
assert size==x['raw_bytes'] and h.hexdigest()==x['sha256']
print(a.archive,'bytes',size,'records',count,'SHA256 verified')
