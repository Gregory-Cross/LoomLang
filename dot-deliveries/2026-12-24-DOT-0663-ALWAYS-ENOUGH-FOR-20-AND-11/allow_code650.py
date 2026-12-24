"""Candidate source-bound E3 formula for canonical plain program13 only.

0650 refined split terminal/step envelope for five loop phases.
No check of actual least distance or parity is performed.
"""
GRAPH_SHA256 = '239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6'
def bits(n):
    return max(1,n.bit_length())
def add(*ps):
    return (sum(p[0] for p in ps),sum(p[1] for p in ps))
def scale(k,p):
    return k*p[0],k*p[1]
def shapes(x,k=None):
    return type(x) is tuple and (k is None or len(x)==k) and not (x and x[0]=='case')
def nat(x):
    return type(x) is int and x>=0
def binary(x,k):
    return shapes(x,k) and all(type(y) is int and 0<=y<=1 for y in x)
def valid(x):
    if not shapes(x,6): return False
    n,G,d,mode,witness,W=x
    if not (nat(n) and nat(d) and type(mode) is int and mode==0 and shapes(G) and shapes(witness,2) and shapes(W)):
        return False
    m=len(G)
    # Test the already supplied length, without forming an exponential integer for missing evidence.
    if not len(W) or len(W).bit_count()!=1 or len(W).bit_length()-1!=m: return False
    return (all(binary(row,n) for row in G) and binary(witness[0],m)
        and binary(witness[1],n) and all(binary(row,n) for row in W))
def grant(n,m,d):
    B=bits(max(6,n,m,1<<m,d))
    u=(1,0);q=(4*B+4+4*bits(4*B+4),2);a=(5*B+3+4*bits(4*B+4),B);g=(B+2,0);l=(B+1,B)
    e=add(scale(5,u),q);xor=add(scale(5,u),e)
    vs=add(scale(14,u),q,a,g)
    def vec(n): return add(scale(8,u),l,e,scale(n+1,vs),scale(n,e))
    ms=add(scale(15,u),q,a,g)
    matrix=add(scale(9,u),l,e,scale(m+1,ms),scale(m,vec(n)))
    end=add(scale(3,u),q)
    col=add(scale(m,add(scale(21,u),q,a,scale(3,g),e,xor)),end)
    word=add(scale(n,add(scale(26,u),q,scale(2,a),g,e,col)),end)
    wp=add(scale(24,u),scale(2,g),l,e,vec(m),vec(n),word)
    pw=add(scale(23,u),q,scale(2,a),scale(3,g),e,xor)
    pair=add(scale(24,u),l,scale(4,e),add(scale(n,pw),end))
    ls=add(scale(23,u),q,scale(2,a),scale(2,g),pair)
    bu=add(scale(26,u),q,scale(2,a),g,l,e)
    block_end=add(scale(5,u),q,l,e)
    blocks=add(scale(m,bu),block_end,scale((1<<m)-1,ls),scale(m,end))
    pow_=scale(m+1,add(scale(10,u),q,scale(2,a)))
    weight=scale(n+1,add(scale(12,u),q,scale(2,a),g))
    plain=add(scale(32,u),scale(2,g),l,(3,2),scale(2,e),pow_,vec(n),weight,blocks)
    return add(u,scale(104,u),scale(6,g),scale(5,l),(6,4),scale(16,e),matrix,wp,plain)
def allowance(x):
    if not valid(x): raise ValueError('outside canonical rectangular binary plain domain')
    n,G,d,*_=x
    return grant(n,len(G),d)
def entry(name,graph_sha256,x):
    if name!='13-code-distance' or graph_sha256!=GRAPH_SHA256 or not valid(x):return None
    return allowance(x)
