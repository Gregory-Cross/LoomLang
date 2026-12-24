"""The script puts each of the ten into six programs of the shelf: do the end, the price and the record stay?"""
from common import *
print("== same meaning before and after, whole records too, on the shelf")
same=diff=0
for nm in ('06','07','09','11','13','14'):
  for prof in ('a3b-pair','a4-pair'):
    d=load(nm,1,prof); a=run(d); sa=summary(a)
    for k in drawer.NAMES:
        e,n=drawer.install(d,k); b=run(e); sb=summary(b)
        ok=sa==sb; same+=ok; diff+=not ok
        if not ok and (diff<8 or (nm=='06')): print(nm,prof,k,n,'\n   before',sa,'\n   after ',sb, 'bytes equal',a[1]==b[1])
        elif k=='eq' : print(nm,prof,k,n,'same end and price; record bytes equal:',a[1]==b[1])
print(same,'same',diff,'differ')
