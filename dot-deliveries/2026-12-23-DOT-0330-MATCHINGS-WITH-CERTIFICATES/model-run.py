from fixtures import *
import time
def compact(x):return json.dumps(x,ensure_ascii=False,separators=(",",":"),sort_keys=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def bound_for(m,n,e,rep):
    # static block costs: count every site in a definition once, including
    # nonchosen arms, and every helper call outside loop definitions by expansion.
    loops={"side","rows","denseRow","sparseRow","dense","sparse"}
    def block(name):
        sites=PROGRAM["definitions"][name]["sites"]
        return len(sites)+sum(block(s[1]) for s in sites.values() if s[0]=="call" and s[1] not in loops)
    B=bits(max(4,m+n+1));p=bits(4*B+4)
    maxW=max(5*B+3+4*p,4*B+4+4*p,2*B+3)
    E=1+block("check")+(m+n+2)*block("side")+(m+1)*block("rows")
    if rep==0:E+=m*block("denseRow")+(m*n+m)*block("dense")
    else:E+=m*block("sparseRow")+(e+m)*block("sparse")
    return dict(B=B,max_event_work=maxW,event_upper=E,W_upper=E*maxW,C_upper=E*max(B,3),
                blocks={k:block(k) for k in sorted(loops|{"check"})})
def main():
    p=Path("MODEL-PREDICTIONS.jsonl");g=Path("GRAPHS.jsonl")
    assert not p.exists() and not g.exists()
    root=Path("starts");root.mkdir()
    begin=time.monotonic()
    with p.open("w") as pred,g.open("w") as data:
      for r in planned():
        x=r.pop("obj");kind=r["kind"];name=r["name"];r["input_encoding"]=sha(compact(value_json(x)).encode())
        # Full small graph witnesses are reproducible from fixtures.py. Save actual exact inputs in
        # compact data ledger excluding huge scale matrix; reconstruct scale via named rule.
        if kind!="scale":data.write(compact(dict(name=name,obj=value_json(x)))+"\n")
        if kind=="scale" and time.monotonic()-begin>180:
            r["model_status"]="budget unlaunched";pred.write(compact(r)+"\n");continue
        cap=10000000 if kind=="scale" else 10**12
        doc=document(x,name,{"W":cap,"C":10**12})
        model=PaperModel(doc)
        try:
            result=model.run()
            actual=conclusion(result);assert actual==r["expected"],(name,actual,r["expected"],result)
            r.update(model_status="complete",model_result=value_json(result),W=model.w,C=model.c,E=model.count,model_rows=dict(model.rows))
            if kind in ("scale","positive"):
               m,n,rep,c=x;edges=sum(len(row) if rep.tag else sum(row) for row in rep.payload)
               r["nL"]=m;r["nR"]=n;r["edges"]=edges;r["rep"]=rep.tag
               b=bound_for(m,n,edges,rep.tag)
               assert model.w<=b["W_upper"] and model.c<=b["C_upper"] and model.count<=b["event_upper"],(name,b,r)
               r["bound"]=b
            doc["grant"]={"W":model.w,"C":model.c}
            raw=(compact(doc)+"\n").encode()
            r["start_sha256"]=sha(raw);r["start_bytes"]=len(raw)
            if kind!="scale":(root/(name+".json")).write_bytes(raw)
        except AssertionError as e:
            reason=e.args[0] if e.args else None
            if kind=="scale" and isinstance(reason,tuple) and reason[0]=="unfunded-model-outside-scope":
                r.update(model_status="W frontier",paid_W=model.w,paid_C=model.c,E=model.count,next_event=reason[4:7],W_lower=model.w+reason[5])
                # next_event = row,w,c (reason: marker,d,s,a,row,w,c,self.w,self.c)
                assert r["W_lower"]>10000000
            else:raise
        pred.write(compact(r)+"\n");pred.flush()
        print(name,r["expected"],r["model_status"],r.get("W",r.get("W_lower")),r.get("C"),r.get("E"),flush=True)
    print("model elapsed",time.monotonic()-begin)
if __name__=="__main__":main()
