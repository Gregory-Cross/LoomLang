"""Independent scalar Boolean census, never packed table computation."""
import json,sys
def output(n,j,gates):
    lines=[bool((j>>i)&1) for i in range(n)]
    for op,a,b in gates:
        x,y=lines[a],lines[b]
        lines.append((x and y) if op==0 else (x or y) if op==1 else (x!=y) if op==2 else not x)
    return lines[-1]
for q in json.load(open(sys.argv[1])):
    n,a,b=q['data']
    if n<1 or any(not(0<=op<4 and 0<=i<n+k and 0<=j<n+k and (op!=3 or i==j)) for g in (a,b) for k,(op,i,j) in enumerate(g)):
        print(q['name'],'invalid');continue
    mismatch=[j for j in range(2**n) if output(n,j,a)!=output(n,j,b)]
    print(q['name'],2**n,len(mismatch),mismatch[0] if mismatch else None)
