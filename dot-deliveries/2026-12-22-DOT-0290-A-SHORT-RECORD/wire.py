"""Canonical JSON LF records for the proposed toy evidence format."""
import json,hashlib
def domain(x):
    if x is None or type(x) is bool:return
    if type(x) is int:
        assert x>=0
    elif type(x) is str:
        assert all(ord(c)>=32 and not 0xd800<=ord(c)<=0xdfff for c in x)
    elif type(x) is list:
        for e in x:domain(e)
    elif type(x) is dict:
        for k,v in x.items():
            assert type(k) is str;domain(k);domain(v)
    else:raise ValueError("noncanonical domain")
def canon(x):
    domain(x)
    return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')+b'\n'
def decode(b):
    def pairs(ps):
        d={}
        for k,v in ps:
            if k in d:raise ValueError("duplicate")
            d[k]=v
        return d
    x=json.loads(b.decode('utf-8'),object_pairs_hook=pairs)
    assert canon(x)==b
    return x
def digest(tag,b):
    return hashlib.sha256(("loom-short-v1/"+tag).encode('ascii')+b'\0'+b).hexdigest()
def start_hash(s):return digest('start',canon(s))
def state_hash(s):return digest('state',canon(s))
def piece_hash(meta,records):return digest('piece',canon(meta)+b''.join(records))
