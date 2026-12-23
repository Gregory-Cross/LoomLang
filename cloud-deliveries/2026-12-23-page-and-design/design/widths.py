# finite check: the sets S of E3-b for Add and Sub, all numbers of up to 6 digits; planted fault must be seen
bits=lambda n:max(1,n.bit_length())
def S(op,a,b,bad=0):
    m=max(a,b)
    if op=='add': return {a+1} if a==b and a>=2 else {m,m+1}
    if a<b: return {1}
    if a==b: return set(range(1,max(1,a-1+bad)+1))
    if a==b+1: return set(range(1,a+1))
    return {a-1,a}
def run(bad):
    seen={}
    for x in range(64):
        for y in range(64):
            for op,v in(('add',x+y),('sub',max(x-y,0))): seen.setdefault((op,bits(x),bits(y)),set()).add(bits(v))
    return [(k,sorted(v)) for k,v in seen.items() if v!=S(*k,bad)],len(seen)
print('true rule: mismatches',run(0)); print('planted fault: mismatches',len(run(1)[0]))
