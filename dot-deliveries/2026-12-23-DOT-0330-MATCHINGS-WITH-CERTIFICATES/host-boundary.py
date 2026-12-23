"""Separate host-only amendment: strict exact-type check before interning.
The original frozen renderer remains unchanged; use this wrapper for externally
constructed Python values, never as a parser for untrusted bytes/objects.
"""
from checker import *
def strict_document(x,start,grant):
    # Finite acyclic constructed objects only; detect cycles at wrappers.
    active=set()
    def valid(v):
        if type(v) is int:
            if v<0:raise ValueError("negative natural")
            return
        if type(v) not in (tuple,Case):raise TypeError("not exact E3 value kind")
        k=id(v)
        if k in active:raise ValueError("cycle")
        active.add(k)
        if type(v) is tuple:
            for a in v:valid(a)
        else:
            if type(v.name) is not str or v.name not in DECL or type(v.tag) is not int or not 0<=v.tag<DECL[v.name]:
                raise ValueError("invalid declared case")
            valid(v.payload)
        active.remove(k)
    valid(x)
    return document(x,start,grant)
def checks():
    # Predicted: all 12 malformed host values rejected prior to interning.
    wrong=[True,False,1.0,0.0,-1,(True,), (1.0,),Case("truth",True,()),
           Case("truth",1,(False,)),Case("truth",2,()),
           Case("truth",1,0.0),Case("unlisted",0,())]
    for x in wrong:
        try:strict_document(x,"host",{"W":1,"C":1})
        except (TypeError,ValueError):pass
        else:raise AssertionError(x)
    # Exact host alias observation of the unamended helper, NOT E3 false accept:
    assert document(True,"host",{"W":1,"C":1})==document(1,"host",{"W":1,"C":1})
    assert document((1.0,),"host",{"W":1,"C":1})==document((1,),"host",{"W":1,"C":1})
    # All 316 frozen nonscale documents must be identical under wrapper.
    from fixtures import planned
    count=0
    for r in planned():
        if r["kind"]=="scale":continue
        x=r["obj"];a=document(x,r["name"],{"W":1,"C":1})
        b=strict_document(x,r["name"],{"W":1,"C":1})
        assert a==b;count+=1
    print("12/12 host kind controls refused; two original host alias examples confirmed; identical wrapper/unamended generated document",count,"times. Not an E3 false-positive test.")
if __name__=="__main__":checks()
