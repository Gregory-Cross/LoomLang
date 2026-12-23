"""A damaged program can only differ from the delivered one on an input whose healthy run comes to the damaged site.
sites(prog, inputs) -> {(definition, site): [numbers of the inputs that come there]}"""
import collections
from quick import source,K,Stop,compare,add,sub,length,get,CONST
def sites(prog,X):
    """same translation as quick.py, but each site first notes itself"""
    import quick
    D=prog['definitions'];hit=set();ns={'K':K,'Stop':Stop,'left':[10**18],'compare':compare,'add':add,'sub':sub,'length':length,'get':get,'hit':hit.add}
    ns.update({'c_'+k:v for k,v in CONST.items()})
    for d,df in D.items(): exec(mark(source(d,df),d,df),ns)
    out=collections.defaultdict(list)
    for i,x in enumerate(X):
        hit.clear();ns['f_'+prog['entry']](x)
        for k in hit: out[k].append(i)
    return out
def mark(_,d,df):
    # note whole straight-line blocks: a block starts at the root and at each arm
    S=df['sites'];import faults,quick
    blocks={}
    def block(s,acc):
        acc.append(s);n=S[s]
        if n[0]=='case_of':
            block(n[1],acc)
            for _,b in n[3]: a=[];blocks[b]=a;block(b,a)
        else:
            for c in faults.kids(n): block(c,acc)
        return acc
    root=block(df['root'],[])
    src=quick.source(d,df,lambda s:[(d,x) for x in blocks[s]],[(d,x) for x in root])
    return src
