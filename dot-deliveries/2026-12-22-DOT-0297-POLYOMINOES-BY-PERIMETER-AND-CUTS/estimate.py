"""Estimate only, calibrated at n=6. No enumeration beyond n=9."""
import json
from pathlib import Path
totals={7:760,8:2725,9:9910,10:36446,11:135268,12:505861,13:1903890,14:7204874}
p=json.loads(Path('PRICES.json').read_bytes())['6']
tables=json.loads(Path('TABLES.json').read_bytes())
trees=[0,1,2,6,18,55,174,570,1908,6473]
for n in range(1,10):
    assert sum(k for a,c,k in tables[str(n)] if a==2*n+2)==trees[n]
print('maximum-edge-perimeter marginal agrees with Jensen Table II lattice-tree totals n=1..9')
print('n | total (Jensen) | W est | C est | events est | hours est | hours sensitivity n^2')
for n,a in totals.items():
    def est(x,power):
        num=x*a*n**power;den=216*6**power
        return (num+den-1)//den
    w,c,e=(est(p[k],3) for k in ('W','C','paid_events'))
    print(f'{n} | {a} | {w} | {c} | {e} | {e/3600000000:.5f} | {est(p["paid_events"],2)/3600000000:.5f}')
