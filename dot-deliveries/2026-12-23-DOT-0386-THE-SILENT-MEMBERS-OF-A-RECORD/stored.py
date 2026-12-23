"""Read hash-bound archives only. No evaluator or checker imports."""
import base64,gzip,json,hashlib
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def archive(p,k):
    m=json.loads(p.read_text())[k];bb=[]
    for c in m['chunks']:
        b=(p.parent/c['path']).read_bytes();assert sha(b)==c['sha256'] and len(b)==c['bytes'];bb.append(base64.b64decode(b))
    b=b''.join(bb);assert sha(b)==m['gzip_sha256'] and len(b)==m['gzip_bytes'];r=gzip.decompress(b)
    assert sha(r)==m['raw_sha256'] and len(r)==m['raw_bytes'] and r.count(b'\n')==m['rows']
    return [json.loads(x) for x in r.splitlines()]
def parse(raw):
    try:return [json.loads(x) for x in raw.splitlines()]
    except Exception:return None
def prof(d):return d.get('context',{}).get('descriptors',{}).get('profile')
def banks(inp):
    P=next(inp.glob('dot-deliveries/*0336*/ARCHIVE-INDEX.json'));idx={x['id']:x['expected'] for x in archive(P,'index.jsonl')}
    for k in ('positive.jsonl','positive-analysis.jsonl','supplement-native.jsonl','analysis-native.jsonl','valid-pair-results.jsonl','requests.jsonl'):
        for x in archive(P,k):
            r=x.get('request',x)
            doc=base64.b64decode(r['doc_b64']) if 'doc_b64'in r else None
            try:d=json.loads(doc) if doc else None
            except Exception:d=None
            field=next((f for f in ('record_b64','stdout_b64','old_record_b64') if f in r),None)
            if field:
                raw=base64.b64decode(r[field]);tag=idx.get(x['id'],'right') if k=='requests.jsonl' else 'right'
                # The native supplement may include aborted/no-record purchases.
                if r.get('exit',0)!=0 or r.get('capped',False):tag='incomplete'
                yield k+':'+x['id'],d,raw,tag,r.get('observer')
            if 'expected_record_b64'in r:yield k+':'+x['id']+':expected',None,base64.b64decode(r['expected_record_b64']),'right',None
    for p in inp.glob('dot-deliveries/*0302*/evaluator/G28-*.jsonl'):
        yield p.name,None,p.read_bytes(),'right',p.stem.split('-',1)[1]
    for p in inp.glob('dot-deliveries/*0302*/compiler/*jsonl'):
        if p.name in ('native.jsonl','evaluator.jsonl'):yield 'compiler/'+p.name,None,p.read_bytes(),'right',None
    # Other 0302 R1-CASES summarize records, 0290 TOY records are not E3 stream.
def e3(d,records):
    if d and prof(d):return prof(d) in ('a3a-pair','a3b-pair')
    return bool(records and any(x.get('start_context',{}).get('descriptors',{}).get('profile') in ('a3a-pair','a3b-pair') for x in records if isinstance(x,dict)))
