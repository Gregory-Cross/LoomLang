"""usage: search.py PROGRAM.json LABEL NMAX EMAXEXTRA
Search over ALL certificates (any number of rows, any depth) whose numbers lie in a box, for every n <= NMAX.
Box for n: g in 0..n+3 and 2n-1, 2n, 2n+1; q, t in 0..n+1; exponent e in 0..bitlen(n)+1 and n-1, n; child in a pool.
Pool: for EVERY m <= n+1 one accepted certificate of m if the box has one (also when m is composite), the leaf, two malformed ones.
Why this covers any length: `rows` calls itself with n, lim, g, fs, len unchanged; Fast(hook='rows') runs one row and returns the next
state (prev, acc). I walk every reachable state. Each acceptance found is rebuilt as a whole certificate and run through `check`.
A row is first run with stand-ins for g and the child; if neither is touched the result holds for all of them."""
import json,sys,time,collections
from interp import *; import spec
def boxes(n):
    return sorted(set(range(0,n+4))|{2*n-1,2*n,2*n+1}),range(0,n+2),sorted(set(range(0,n.bit_length()+2))|{max(n-1,0),n})
LEAF=K('pcert',0,())
JUNK=[LEAF,K('pcert',0,7),5]
class Found(Exception): pass
def search(prog,nmax,first=False,deadline=None):
    """returns stats, {n: accepted certificate}, for the first accepted g of each n; all composites hit"""
    full=Fast(prog);step=Fast(prog,hook='rows');step.ns['f_prime']=full.f['prime']   # children are checked by the whole program
    rows=step.f['rows'];certs={};st=collections.Counter();wrongs=[]
    PRIME=CONST['prime']
    for n in range(0,nmax+1):
        gs,qs,es=boxes(n);lim=n-1 if n else 0;got=None
        pool=JUNK+[c for m,c in certs.items() if m<=n+1]
        for c in JUNK:
            st['whole']+=1
            if full((n,K('claim',0,c)))==PRIME: got=c
        # the row's outcome for a state: list of (next state, row, condition on g or None)
        cache={}
        def edges(state,g):
            if state not in cache:
                all_g=[];some=[]
                for q in qs:
                    for t in qs:
                        for e in es:
                            for ch in [S('child')]:
                                st['rows']+=1
                                try: r=rows(n,lim,S('g'),((q,e,t,ch),),0,state[0],state[1],1);todo=None
                                except Touched: r=None
                                if r is not None:
                                    if type(r) is tuple: all_g.append((r[1][5:7],(q,e,t,LEAF)))
                                    elif r==T: all_g.append(('T',(q,e,t,LEAF)))
                                    continue
                                for c in pool:
                                    st['rows']+=1
                                    try: r=rows(n,lim,S('g'),((q,e,t,c),),0,state[0],state[1],1)
                                    except Touched: some.append((q,e,t,c));continue
                                    if type(r) is tuple: all_g.append((r[1][5:7],(q,e,t,c)))
                                    elif r==T: all_g.append(('T',(q,e,t,c)))
                cache[state]=(all_g,some)
            all_g,some=cache[state];out=list(all_g)
            for row in some:
                st['rows']+=1
                r=rows(n,lim,g,(row,),0,state[0],state[1],1)
                if type(r) is tuple: out.append((r[1][5:7],row))
                elif r==T: out.append(('T',row))
            return out
        for g in gs:
            seen={(1,1):()};todo=[(1,1)];acc=[]
            for path in ((),((2,1,1,LEAF),),((3,1,1,LEAF),)):          # also whole lists that `rows` should refuse
                if full((n,K('claim',0,K('pcert',1,(g,path)))))==PRIME: acc.append(path)
            while todo:
                s=todo.pop()
                if deadline and time.time()>deadline: raise TimeoutError(n)
                for nx,row in edges(s,g):
                    path=seen[s]+(row,)
                    if nx=='T' or (type(nx) is tuple and rows(n,lim,g,(),0,nx[0],nx[1],0)==T): acc.append(path)
                    if nx!='T' and nx not in seen and len(path)<12: seen[nx]=path;todo.append(nx)
            st['states']+=len(seen)
            for path in acc[:3]:
                c=K('pcert',1,(g,path));st['whole']+=1
                if full((n,K('claim',0,c)))==PRIME:
                    st['accepted']+=1
                    if spec.answer((n,K('claim',0,c)))!='prime': st['accepted, not by my spec']+=1;wrongs.append((n,c))
                    if got is None: got=c
                    if not spec.is_prime(n): break
            if got is not None and not spec.is_prime(n) and first: return st,certs|{n:got},wrongs
        if got is not None: certs[n]=got
    return st,certs,wrongs
if __name__=='__main__':
    p=json.load(open(sys.argv[1]));t=time.time();N=int(sys.argv[3])
    st,c,w=search(p,N)
    comp=[n for n in c if not spec.is_prime(n)];miss=[n for n in range(N+1) if spec.is_prime(n) and n not in c]
    print(sys.argv[2],'n <=',N,'composites (and 0, 1) accepted as prime:',comp,'| primes without an accepted certificate:',miss,'| primes with one:',len(c)-len(comp),'|',dict(st),'s',round(time.time()-t,1))
