import json,sys,time
from itertools import combinations
from pathlib import Path

def color_count(rows,k,color):
    count=0;first=None;tests=0
    for vs in combinations(range(len(rows)),k):
        good=True
        for a,b in combinations(vs,2):
            tests+=1
            if ((rows[a]>>b)&1)!=color:
                good=False;break
        if good:
            count+=1
            if first is None:first=vs
    return {"count":count,"first":first,"pair_tests":tests}

def validate(rows,n):
    assert len(rows)==n and all(isinstance(r,int) and 0<=r<1<<n for r in rows)
    assert all(not (r>>i)&1 for i,r in enumerate(rows))
    assert all((rows[i]>>j)&1==(rows[j]>>i)&1 for i in range(n) for j in range(n))
def is_cyclic(rows):
    n=len(rows);mask=(1<<n)-1
    return all(row==((rows[0]<<i)|(rows[0]>>(n-i)))&mask for i,row in enumerate(rows))
def search(rows,k,color,anchored=False):
    n=len(rows);mask=(1<<n)-1
    clr=rows if color else [mask^r for r in rows]
    calls=includes=skips=zero=card=finish=0;depth=[0]*(k+1)
    def go(k0,i,c,a):
        nonlocal calls,includes,skips,zero,card,finish
        calls+=1;depth[k0]+=1
        if not k0:
            finish+=1
            return a
        if i>=n or n-i<k0:
            card+=1;return None
        if c>>i==0:
            zero+=1;return None
        if (c>>i)&1:
            includes+=1
            z=go(k0-1,i+1,c&clr[i],a|(1<<i))
            if z is not None:return z
        skips+=1
        return go(k0,i+1,c,a)
    found=go(k-1,1,clr[0],1) if anchored else go(k,0,mask,0)
    return {"calls":calls,"includes":includes,"skips":skips,"empty_suffix_prunes":zero,
            "remaining_index_prunes":card,"completed_witnesses":finish,
            "depth_by_remaining":depth,"witness":None if found is None else [i for i in range(n) if (found>>i)&1]}
def run():
    cases=json.loads((Path(__file__).parent/"GRAPHS.json").read_text())
    output=[]
    for c in cases:
        n,s,t,rows=c["input"]
        validate(rows,n)
        ts=time.monotonic()
        rec={"name":c["name"],"n":n,"s":s,"t":t,"edges":sum(r.bit_count() for r in rows)//2,
             "degrees":[min(r.bit_count() for r in rows),max(r.bit_count() for r in rows)],"circulant":is_cyclic(rows)}
        for color,k,name in [(1,s,"red"),(0,t,"blue")]:
            r=color_count(rows,k,color)
            q=color_count(rows,k-1,color)
            f=search(rows,k,color)
            assert (f["witness"] is not None)==(r["count"]>0)
            rec[name]={"target":r,"one_below":q,"full":f}
            if rec["circulant"]:
                a=search(rows,k,color,True)
                assert (a["witness"] is not None)==(r["count"]>0)
                rec[name]["anchored"]=a
        rec["seconds"]=round(time.monotonic()-ts,6)
        if "flip" not in c:
            assert rec["red"]["target"]["count"]==rec["blue"]["target"]["count"]==0
        else:
            assert rec["red"]["target"]["count"]>0
        output.append(rec)
        print(c["name"],rec["edges"],rec["red"]["target"]["count"],rec["blue"]["target"]["count"],rec["red"]["full"]["calls"],rec["blue"]["full"]["calls"],flush=True)
    (Path(__file__).parent/"RESULTS.json").write_text(json.dumps(output,indent=2)+"\n")
if __name__=="__main__":run()
