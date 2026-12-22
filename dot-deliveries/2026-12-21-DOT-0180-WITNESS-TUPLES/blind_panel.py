"""Strict source JSON ingress and v0 observer projections, no oracle reads."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
from evaluator_v0 import evaluate

if hasattr(sys,'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
MAX_SOURCE=2_000_000
MAX_EXPANDED_CATALOGUE=10000
NAMED_LEGACY={'b2-pair','b3-pair','b4-pair','b8-pair','b11-pair'}
PANEL=('E2-A2A','E2-A2B')
REL='compiler/m2/frozen/A1/addenda'

def duplicate_pairs(pairs):
    d={}
    for k,v in pairs:
        if k in d:
            raise ValueError('duplicate member')
        d[k]=v
    return d

def not_natural(x):
    raise ValueError('non-natural JSON number or constant')

def containers(data):
    dep=maximum=0
    string=escaped=False
    for i in data:
        if string:
            if escaped:
                escaped=False
            elif i==92:
                escaped=True
            elif i==34:
                string=False
        elif i==34:
            string=True
        elif i in (91,123):
            dep+=1
            maximum=max(maximum,dep)
        elif i in (93,125):
            dep-=1
    return maximum

def ingest(raw):
    if len(raw)>MAX_SOURCE:
        return None,('CAPPED','desk source bytes')
    if containers(raw)>64:
        return None,('document-error','reader opener 65 (EDITION 21,73)')
    try:
        d=json.loads(raw.decode('utf-8'),object_pairs_hook=duplicate_pairs,
                     parse_float=not_natural,parse_constant=not_natural)
    except (UnicodeError,ValueError,RecursionError):
        return None,('document-error','source JSON grammar')
    if not isinstance(d,dict):
        return None,('document-error','source root')
    p=d.get('context',{})
    if isinstance(p,dict):
        ds=p.get('descriptors',{})
        if isinstance(ds,dict) and ds.get('profile') in NAMED_LEGACY:
            return None,('NOT RUN','legacy profile outside E2 core')
    # A guard against quadratic/exponential expansion in the independent model.
    # This is not the semantic projection or image resource limit.
    pool=d.get('pool',{})
    if isinstance(pool,dict):
        if len(pool)>MAX_EXPANDED_CATALOGUE:
            return None,('CAPPED','desk independent catalogue inventory')
        memo={}
        busy=set()
        def count(ref,depth=0):
            if depth>192:
                return MAX_EXPANDED_CATALOGUE+1
            if not isinstance(ref,str) or ref in busy or ref not in pool:
                return 1  # leave actual refusal diagnosis to the model
            if ref in memo:
                return memo[ref]
            busy.add(ref)
            z=pool[ref]
            n=1
            if isinstance(z,list) and len(z)==2 and z[0]=='tuple' and isinstance(z[1],list):
                for q in z[1]:
                    n+=count(q,depth+1)
                    if n>MAX_EXPANDED_CATALOGUE:
                        break
            memo[ref]=n
            busy.remove(ref)
            return n
        for k in pool:
            if count(k)>MAX_EXPANDED_CATALOGUE:
                return None,('CAPPED','desk independent catalogue expansion')
    return d,None

def files(root):
    for panel in PANEL:
        paths=(root/REL/panel/'starts').glob('*.json')
        for p in sorted(paths):
            yield panel,p

def summary(out):
    return {k:v for k,v in out.items() if k not in ('events','reaches')}

def blind(inroot, outpath):
    rows=counts=0
    modes=Counter()
    with outpath.open('w',encoding='utf-8',newline='\n') as f:
        for panel,p in files(inroot):
            raw=p.read_bytes()
            d,err=ingest(raw)
            rows+=1
            for obs in ('ordinary','linked-exact'):
                out=evaluate(d,obs) if err is None else {'class':err[0],'cause':err[1]}
                record={'panel':panel,'file':p.name,'observer':obs,'input_sha256':
                         hashlib.sha256(raw).hexdigest(),'prediction':summary(out)}
                f.write(json.dumps(record,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
                modes[out['class']]+=1
                counts+=1
    return {'starts':rows,'observations':counts,'classes':dict(sorted(modes.items()))}

if __name__=='__main__':
    i,o=map(Path,sys.argv[1:3])
    print(json.dumps(blind(i,o),sort_keys=True))
