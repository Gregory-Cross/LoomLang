import json
def network(n):
    c=[]
    def merge(lo,num,r):
        step=2*r
        if step<num:
            merge(lo,num,step);merge(lo+r,num,step)
            for i in range(lo+r,lo+num-r,step):c.append((i,i+r))
        else:c.append((lo,lo+r))
    def sort(lo,num):
        if num>1:
            h=num//2;sort(lo,h);sort(lo+h,h);merge(lo,num,1)
    sort(0,1<<(n-1).bit_length())
    return [list(p) for p in c if max(p)<n]
def output(n,c,x):
    a=[(x>>i)&1 for i in range(n)]
    for i,j in c:
        if a[i]>a[j]:a[i],a[j]=a[j],a[i]
    return a
def fails(n,c,x):
    a=output(n,c,x)
    return any(a[i]>a[i+1] for i in range(n-1))
def rows():
    for n in range(4,17):
        net=network(n)
        for drop in (False,True):
            c=net[1:] if drop else net
            bad=[x for x in range(1<<n) if fails(n,c,x)]
            yield dict(id=f'n{n}-'+('drop' if drop else 'full'),n=n,c=c,count=len(c),bad=len(bad),first=bad[0] if bad else None)
if __name__=='__main__':
    for r in rows():print(json.dumps(r,separators=(',',':')))
