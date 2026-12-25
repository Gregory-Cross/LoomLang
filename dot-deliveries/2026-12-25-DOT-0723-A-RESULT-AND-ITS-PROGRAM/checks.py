from pathlib import Path
import hashlib,json
d=Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text())
binding=read(d/'INPUT_BINDINGS.json')
files=[]
for shard in binding['shards']:
    p=d/shard['path']
    assert sha(p)==shard['sha256'] and p.stat().st_size==shard['bytes']
    files+=read(p)
assert len(files)==binding['count']
for f in files:
    p=d.parent/'inputs'/f['path']
    assert sha(p)==f['sha256'] and p.stat().st_size==f['bytes'],f['path']
print('Input bytes and hashes:',len(files))
for h, p in (line.split() for line in (d/'TRIAL/FROZEN-SOURCES.sha256').read_text().splitlines()):
    assert sha(d/'TRIAL'/Path(p).name)==h
print('Frozen trial source hashes: 2')
assert (d/'READER-PAGE.md').read_bytes()==(d.parent/'reader/PAGE.md').read_bytes()
assert (d/'READER-QUESTION.md').read_bytes()==(d.parent/'reader/QUESTION.md').read_bytes()
for h,p in (line.split() for line in (d/'READER-PACKET.sha256').read_text().splitlines()):
    assert sha(d/('READER-PAGE.md' if Path(p).name=='PAGE.md' else 'READER-QUESTION.md'))==h
assert (d/'READER-RESPONSE.md').read_bytes()==(d.parent/'reader.md').read_bytes()
print('Reader packet hashes: 2; raw response identical')
record=read(d/'TRIAL/record.json')
assert record['source_sha256']==sha(d/'TRIAL/search.py')
assert record['results']=={'3':{'found':[0,1,0,1,2],'visited':33,'complete':False},'2':{'found':None,'visited':32,'complete':True}}
assert read(d/'TRIAL/independent.json')['valid_by_size']==[0]*6
print('Saved trial expected fields and independent counts: match (no new run)')
