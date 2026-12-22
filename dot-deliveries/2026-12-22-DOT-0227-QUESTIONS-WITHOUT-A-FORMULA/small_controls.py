# Independent literal arithmetic model for PAPER_PROGRAMS.md, not execution of E3.
import itertools
import json
from census import perm_words, perm_cycles

def t(tgt):
    total=0
    for a,b,c,d,e,f in itertools.product((0,1), repeat=6):
        if a+b+c+d+e+f!=3: continue
        degrees=(a+b+c,a+d+e,b+d+f,c+e+f)
        if sum(x>0 for x in degrees)==4 and sum(x==1 for x in degrees)==tgt:
            total+=1
    return total

def diff(x,y):
    return max(0,x-y)+max(0,y-x)

def near(a,b):
    return int(diff(a[0],b[0])+diff(a[1],b[1])==1)

def shape(p,q,r):
    return int(near(p,q)+near(p,r)+near(q,r)==2)

def y():
    candidates=(((0,0),(1,0),(2,0)),((0,0),(0,1),(0,2)),
                ((0,0),(0,1),(1,0)),((0,0),(0,1),(1,1)),
                ((0,0),(1,0),(1,1)),((0,1),(1,0),(1,1)))
    return (8,1,sum(shape(*s) for s in candidates))

def main():
    a=(t(2),t(3)); b=y()
    assert a==(12,4)
    assert b==(8,1,6)
    n1,p1=perm_words(4); n2,p2=perm_cycles(4)
    assert n1==n2==24 and p1==p2
    print(json.dumps({'paper_model_T':a,'paper_model_Y':b,
                      'P_n4':{'generated':[n1,n2],
                      'kept':sum(p1.values()),'strata':len(p1),
                      'table':[{'key':k,'count':v} for k,v in sorted(p1.items())]}},
                     sort_keys=True,indent=2))

if __name__=='__main__': main()
