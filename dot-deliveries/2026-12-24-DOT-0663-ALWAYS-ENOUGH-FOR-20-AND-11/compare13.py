from allow_code650 import grant
from fractions import Fraction
from itertools import product
import json
def short(n,m,d):
 B=max(1,max(6,n,m,2**m,d).bit_length());c=(4*B+4).bit_length();k=(n+3)*(2**m+3*m+4)
 return k*(25*B+20*c+62),k*(2*B+6)
# frozen full 13 x 19 x 3 grid = 741
rows=[]
for m,n,d in product(range(13),range(0,37,2),(0,1,127)):
 a,b=grant(n,m,d),short(n,m,d)
 assert all(x<=y for x,y in zip(a,b))
 rows.append(dict(m=m,n=n,d=d,refined=a,short=b))
def extrema(i):
 r=min(rows,key=lambda r: Fraction(r['short'][i],r['refined'][i]));s=max(rows,key=lambda r: Fraction(r['short'][i],r['refined'][i]))
 return dict(min=r,min_ratio=str(Fraction(r['short'][i],r['refined'][i])),max=s,max_ratio=str(Fraction(s['short'][i],s['refined'][i])))
print(json.dumps(dict(count=len(rows),work=extrema(0),construction=extrema(1),first=dict(refined=grant(3,1,3),short=short(3,1,3)),rows=rows),separators=(',',':')))
