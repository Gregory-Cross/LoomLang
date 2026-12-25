"""Ordinary healthy funded prime examples. Exact shelf adapter, no modified limits."""
import json,runpy,sys,hashlib
from pathlib import Path
from prior_prime_panel import factor_small,small_cert,verify,dimensions,old_bound,condensed
def simple(d,l,i,r):
    h=(6*d+4).bit_length();k=1+l+i+r
    return [k*(5*d**3+90*d*d+d*(72*h+188)+76*h+166),k*(12*d*d+23*d+32)]
def make(graph_path,adapter_path,dest):
    graph=json.loads(Path(graph_path).read_text());adapter=runpy.run_path(str(Path(adapter_path)))
    rows=[];n=2
    while len(rows)<40:
        if factor_small(n)=={n:1}:
            c=small_cert(n);assert verify(n,c)
            ds=dimensions(n,c);w,C=simple(*ds)
            x={'data':{'question':{'n':n,'claim':'prime'},'evidence':{'proof':c}},'grant':{'W':w,'C':C}}
            assert max(w,C)<=adapter['MAX_GRANT']
            doc,b,claim=adapter['make_start'](graph,'prime',x,profile='a4-pair')
            assert claim=='prime.0(⟨⟩)'
            rows.append({'n':n,'input':x,'dimensions':ds,'simple':[w,C],'exact':list(old_bound(*ds)),'start_sha256':hashlib.sha256(b).hexdigest(),'start_bytes':len(b),'expected':claim})
        n+=1
    Path(dest).write_text(json.dumps(rows,separators=(',',':'))+'\n')
if __name__=='__main__':make(*sys.argv[1:])
