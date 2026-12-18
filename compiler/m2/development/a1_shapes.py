"""Local construction tests. Each mutation enters only the indicated checker."""
import copy
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"machine"))
import a1_emit as e

def exercise(d):
    parsed=e.read(d)
    _,_,order=e.resolve(parsed)
    rows={"add","sub","literal","local"}
    profile="a1-add-pair"
    e.require(any(r[1]=="add" for r in order),"need an Add")
    e.price(order,profile,rows)
    code=e.lower(order)
    e.verify_order(order,code)
    e.form(order,code,len(order)+1)
    ops=[r[1] for r in order]
    e.print_check(order,ops)
    broken=copy.deepcopy(d)
    graph=broken["program"]["definitions"][parsed[0]]["sites"]
    graph[parsed[2]][0]="unknown"
    bad=copy.deepcopy(parsed)
    bad[3][parsed[2]][2].pop()
    cases=[
        ("Read",e.read,(broken,)),
        ("Name",e.resolve,(bad,)),
        ("Price",e.price,(order[:-1]+[(order[-1][0],"add",None,(1,1))],profile,rows)),
        ("Lower",e.verify_order,(order,[code[-1]]+code[:-1])),
        ("Form",e.form,(order,code,len(order))),
        ("Print",e.print_check,(order,ops[:-1]))]
    result={}
    for stage,check,args in cases:
        try:
            check(*args)
        except ValueError as fault:
            e.require(str(fault).startswith(stage+" "),"wrong detector")
            result[stage]=str(fault)
        else:
            raise ValueError("missed "+stage)
    return result

def grid():
    """G1 unary entry. G2 leaves. G3 ordered binary roles. G4 rooted tree.
    Each layer gets its own local representation. No previous refusal is forwarded.
    """
    clean=[("a","local",None,()),("b","local",None,()),("r","add",None,(1,2))]
    samples=[("two-reads",clean,True),
             ("wrong-arity",clean[:2]+[("r","add",None,(1,))],False),
             ("repeated-child",clean[:2]+[("r","add",None,(1,1))],False),
             ("cycle",clean[:2]+[("r","add",None,(1,3))],False)]
    results=[]
    for name,order,ok in samples:
        names=["entry","a","b","r"]
        sites={n:["prim",op,[names[i] for i in args]] if op=="add" else ["local","d0.p0"]
               for n,op,lit,args in order}
        graph=dict(entry="d0",definitions={"d0":dict(parameters=["p0"],root="r",sites=sites)})
        lines=['{"a","d0.a",NULL,LOCAL,0,0,3,1},','{"b","d0.b",NULL,LOCAL,0,0,3,2},',
               '{"r","d0.r",NULL,ADD,1,%d,0,0},'%(order[-1][3][1] if len(order[-1][3])==2 else 0)]
        code=e.lower(order)
        for stage,fn,args in [
            ("Read",e.read,({"program":graph},)),
            ("Name",e.resolve,(("d0","d0.p0","r",sites),)),
            ("Price",e.price,(order,"a1-add-pair",{"add","local"})),
            ("Lower",e.verify_order,(order,code)),
            ("Form",e.form,(order,code,4)),
            ("Print",e.printed_rows,("d0",order,lines))]:
            try:
                fn(*args)
                accepted=True
            except ValueError as ex:
                e.require(str(ex).startswith(stage+" "),"wrong checkpoint")
                accepted=False
            e.require(accepted==ok,stage+" "+name)
            results.append((stage,name,accepted))
    return results

def common(native):
    """Join independently observed native verdicts to each local checkpoint."""
    cases={name:{} for name in ("two-reads","wrong-arity","repeated-child","cycle")}
    e.require(set(native)==set(cases),"native cases")
    for stage,name,result in grid():
        cases[name][stage]=result
    for name,stages in cases.items():
        e.require(len(stages)==6 and set(native[name])=={"ordinary","linked-exact"},"coverage")
        for observer,accepted in native[name].items():
            e.require(accepted is (name=="two-reads"),"native verdict")
            stages["native/"+observer]=accepted
    return cases

if __name__=="__main__":
    print(grid())
    print(exercise(e.decode(Path(sys.argv[1]).read_bytes())))
