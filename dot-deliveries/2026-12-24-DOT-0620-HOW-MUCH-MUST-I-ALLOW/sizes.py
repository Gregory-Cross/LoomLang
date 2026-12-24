"""Size-only calculator supplement. All routines are pure arithmetic."""
from grant import bits,nat,need
def sum_bound(n):
    nat(n);D=bits(n*(n+1)+2);p=bits(4*D+4)
    return 3+(n+1)*(14*D+15+12*p),(n+1)*(2*D+2)
def table_bound(data):
    need(type(data) is list and len(data)==3,'expected [n,changes,reads]')
    n,cs,rs=data;nat(n);need(n>=1 and type(cs) is list and type(rs) is list,'expected valid table shape')
    for r in cs:
        need(type(r) is list and len(r)==2 and nat(r[0])<n,'write position out of range');nat(r[1])
    need(all(nat(v)<n for v in rs),'read position out of range')
    d=0
    while 4**d<n:d+=1
    u,r=len(cs),len(rs);b=max([1]+[bits(v) for _,v in cs]);L=bits(d);A=b+bits(r)
    p=lambda z:bits(4*z+4)
    return 51+d*(9*L+24+8*p(L))+u*(34*d+22+b)+r*(19+8*d+5*A+4*p(A)),2+d*(7+L)+u*(5*d+2)+r*A

if __name__=='__main__':
    import argparse,json,pathlib
    p=argparse.ArgumentParser(description='Paired size-only bound for exact 03 E4 or 14 joined E3')
    p.add_argument('program',choices=['03','14']);p.add_argument('input',type=pathlib.Path)
    a=p.parse_args(); raw=json.loads(a.input.read_text())
    W,C=(sum_bound if a.program=='03' else table_bound)(raw['data'])
    print(json.dumps({'data':raw['data'],'grant':{'W':W,'C':C}},indent=2))
