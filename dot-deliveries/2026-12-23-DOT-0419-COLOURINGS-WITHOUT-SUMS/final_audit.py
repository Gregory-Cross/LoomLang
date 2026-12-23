"""Read-only independent final cut and chunk ledger consistency check."""
import json,pathlib,hashlib
P=pathlib.Path('.')
def getj(n):return json.loads((P/n).read_text())
def rows(n):return [json.loads(x) for x in (P/n).read_text().splitlines()]
cut=getj('UPPER-CUT.json');front=[tuple(x['prefix']) for x in cut['frontier']]
assert len(set(front))==len(front)
assert [tuple(p) for b in cut['batches'] for p in b]==front
prefix_set=set(front); seen=[]; internal=[]
def visit(t,path):
    assert tuple(t[0])==path
    if path in prefix_set:seen.append(path);return
    assert t[1]==1 and len(t[2])==3 and len(path)<14
    internal.append(path)
    for c,node in enumerate(t[2]):visit(node,path+(c,))
visit(getj('S3-upper.tree.json'),(0,))
assert seen==front
assert len(front)==2*len(internal)+1
x=rows('UPPER-CHUNKS.jsonl'); assert len(x)<=len(cut['batches'])
for i,r in enumerate(x):
    assert r['prefixes']==cut['batches'][i] and r['key']=='S3-upper-batch'+str(i)
    if r['status']=='MATCH':
        assert r['result']=='truth.1(⟨⟩)' and r['exit']==0 and r['stderr_bytes']==0 and 0<r['record_bytes']<64*2**20
        assert r['model']['W']==r['W'] and r['model']['C']==r['C'] and r['model']['E']==r['E']<=12000
complete=len(x)==len(cut['batches']) and all(r['status']=='MATCH' for r in x)
s=[r for r in x if r['status']=='MATCH']
print('frontier',len(front),'external split nodes',len(internal),'batches planned',len(cut['batches']),'finished',len(x),'matched',len(s),'complete',complete)
print('actual sum W C E bytes',*[sum(r[k] for r in s) for k in ('W','C','E','record_bytes')])
print('max native record bytes',max(r['record_bytes'] for r in x))
# Compact raw lower sample hashes.
import gzip,base64
native={r['key']:r for r in rows('NATIVE.jsonl')}
for k in ('S2-valid','W3-valid'):
    b=gzip.decompress(base64.b64decode((P/(k+'.record.gz.b64')).read_bytes()))
    assert len(b)==native[k]['record_bytes'] and hashlib.sha256(b).hexdigest()==native[k]['record_sha256']
    print(k,'raw sample verified')
