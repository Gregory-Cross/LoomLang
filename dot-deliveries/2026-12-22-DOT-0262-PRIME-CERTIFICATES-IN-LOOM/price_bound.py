"""Symbolic upper bound on paid work for a valid proof tree; no large prime tests."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
def bound(b, filename):
    assert b>=2
    L=2*b+2
    p=(4*L+4).bit_length()
    unit={}
    counts={}
    definitions=json.loads((P/filename).read_text())['definitions']
    def w(op):
        if op in ('local','literal','call'):return 1
        if op in ('let','case_of'):return 0
        if op=='tuple':return 2*L+3
        if op in ('length','get'):return L+3
        raise ValueError(op)
    prim={'add':5*L+3+4*p,'sub':5*L+2+4*p,'compare':4*L+4+4*p,
          'mul':8*L+8*p+2*L*L,'divmod':6*L+13+8*p+8*L*(L+1)}
    for name,d in definitions.items():
        sites=list(d['sites'].values())
        unit[name]=sum(prim[v[1]] if v[0]=='prim' else w(v[0]) for v in sites)
        counts[name]={f:sum(v[0]=='call' and v[1]==f for v in sites) for f in definitions}
    eq=unit['eq']+unit['isEq'];lt=unit['lt']+unit['isLt']
    E={f:unit[f]+counts[f]['eq']*eq+counts[f]['lt']*lt for f in definitions}
    assert counts['divN']['divN']<=1 and counts['mulN']['mulN']<=1 and counts['powN']['powN']<=1
    div=(2*b+3)*E['divN'] if counts['divN']['divN'] else E['divN']
    assert counts['mulN']['divN']<=1
    mul=(b+1)*(E['mulN']+div) if counts['mulN']['mulN'] else E['mulN']
    rem=E['remN']+div
    assert counts['powN']['divN']<=1 and counts['powN']['remN']<=2 and counts['powN']['mulN']<=2
    power=(b+1)*(E['powN']+div+2*mul+2*rem)
    assert counts['main']['cert']==counts['cert']['node']==counts['node']['powN']==counts['node']['scan']==counts['scan']['scanNode']==counts['scanNode']['cert']==counts['scanNode']['scan']==counts['scanNode']['powN']==1
    assert counts['scanNode']['divN']==2
    # Each depth has fewer than b+1 nodes, and depth <= b+1.
    N=b*(b+1)
    node=E['cert']+E['node']+E['scan']+power
    edge=E['scan']+E['scanNode']+2*div+power
    return 1+E['main']+N*(node+edge)
if __name__=='__main__':
    for arm in ('PROGRAM-E3.json','PROGRAM-FUTURE-NOT-E3.json'):
        last=max([b for b in range(2,65) if bound(b,arm)<=10**9],default=0)
        print(arm,'B(11)=',bound(11,arm),'B(12)=',bound(12,arm),
              'safe width under 1e9 bound:',last,'B(last)=',bound(last,arm) if last else None,
              'B(next)=',bound(last+1,arm) if last else None)
