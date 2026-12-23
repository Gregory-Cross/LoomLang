"""My own maker of start documents. Same layout as the kept captures, so that input bytes can be compared."""
import json
from interp import K,CONST
N={'truth':2,'option':2,'order':3,'pcert':2,'claim':3,'prime':1,'composite':1,'unknown':1}
def start(x,name,ed,prog,grant=10**7):
    pool={};seen={}
    def put(v,label=None):
        if v in seen: return seen[v]
        if type(v) is int: r=v
        elif type(v) is tuple: r=['tuple',[put(a) for a in v]]
        else: r=['case',v.ch,N[v.ch],v.t,put(v.v)]
        l=label or 'v%d'%len(pool);seen[v]=l;pool[l]=r;return l
    for k,v in CONST.items(): put(v,k)
    root=put(x);e=prog['entry']
    ctx={'admission':'author','admission_map':'map','build':'old-wire-linux' if ed==3 else 'draft-e4-js','descriptors':{'canonical':'educational','hash':'candidate-label','profile':'a3b-pair' if ed==3 else 'a4-pair'},'export':'b','program':'pratt-checker','schedule':'no-external-interruption','scope':'serial-root'}
    d={'batch':'DOT0319','start':name,'context':ctx,'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':{'W':grant,'C':grant},'declarations':[[k,v] for k,v in N.items() if k not in('truth','option','order')],'program':prog,'selection':[e,'entry',1],'builtin_pool':['empty','none']}
    return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
