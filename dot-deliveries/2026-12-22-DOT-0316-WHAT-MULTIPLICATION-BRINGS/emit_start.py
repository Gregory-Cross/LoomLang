"""Emit one frozen source document from ledger without interpreting it."""
from study import *
import argparse
p=argparse.ArgumentParser();p.add_argument('kind');p.add_argument('key');p.add_argument('arm',choices=['old','new']);a=p.parse_args()
if a.kind=='primitive':
    assert a.arm=='new';raw=(D/f'{a.key}.json').read_bytes()
else:
    if a.kind=='gcd':
        assert a.arm=='new'
        r=next(json.loads(l) for f in sorted(D.glob('gcd-[0-9]*.jsonl')) for l in f.read_text().splitlines() if json.loads(l)['key']==a.key)
        v=r;doc=load(D/'gcd-program.json');k=a.key
    else:
        r=next(json.loads(l) for f in sorted([*D.glob('panel-*.jsonl'),*D.glob('curves-*.jsonl')]) for l in f.read_text().splitlines() if json.loads(l)['key']==a.key and json.loads(l)['kind']==a.kind)
        v=r[a.arm];doc=load(D/f'{a.kind}-{a.arm}-program.json');k=a.kind+'-'+a.key
    assert 'price' in v,'incomplete model not an exact-grant predicted document'
    if r['payload'][0]=='dense-ones':
        n=r['payload'][1];payload=spay([[1]*n for _ in range(n)],[n]*n,n,['solution',1,[1]*n])
    else:payload=unpack(r['payload'])
    raw=enc(start(doc,payload,*v['price'][:2],k,'a3b-pair' if a.arm=='old' else 'a4-pair'))
    assert sha(raw)==v['sha256'] and len(raw)==v['bytes']
sys.stdout.buffer.write(raw)
