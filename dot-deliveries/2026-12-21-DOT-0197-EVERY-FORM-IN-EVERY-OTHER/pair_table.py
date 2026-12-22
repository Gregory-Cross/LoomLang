"""Generate bounded 2-profile rule table; no evaluator and no search."""
import json
import sys

FORMS = ("literal","local","let","call-plain","call-ruled","tuple","case","analysis","add","sub","compare","get","length")
ADD = {"call-ruled","analysis"}
SLOTS = [
    ("let","init","E3:38"),("let","body","E3:38"),
    ("call-plain","arg-first","E3:25-26,65"),("call-plain","arg-later","E3:25-26,65"),
    ("call-plain","body","E3:43,65"),("call-ruled","arg-first","E3:25-26,65,69"),
    ("call-ruled","arg-later","E3:25-26,65,69"),("rule","body","E3:41,65,69"),
    ("tuple","field-first","E3:47,49"),("tuple","field-later","E3:47,49"),
    ("case","payload","E3:27,49,65"),
    ("analysis","subject","E3:29,67"),("analysis","arm","E3:29,67"),("analysis","else","E3:29,67"),
    *[(f,r,"E3:19-53,112") for f in ("add","sub","compare") for r in ("left","right")],
    ("get","tuple","E3:33-35,51,112"),("get","index","E3:33-35,51,112"),
    ("length","subject","E3:36-37,112"),
]
RESTRICTED = {"add","sub","compare","get","length"}

def catalogue():
    data=[]
    for prof in ("a3a-pair","a3b-pair"):
        for f,s,ref in SLOTS:
            for i in FORMS:
                if prof=="a3a-pair" and (f in ADD|{"rule"} or i in ADD):
                    status,source="forbidden-missing-row","E3:9,98,106"
                elif f in RESTRICTED and i=="analysis":
                    status,source="forbidden-live-direct-analysis","E3:112"
                elif f in RESTRICTED and i=="let":
                    status,source="allowed-with-no-peeled-analysis","E3:112"
                else:
                    status,source="allowed",ref
                data.append([prof,f,s,i,status,source])
    return data

def main():
    data=catalogue()
    o={}
    for profile in ("a3a-pair","a3b-pair"):
        yes=[z for z in data if z[0]==profile and z[4].startswith("allowed")]
        n_paid=sum(z[3] not in ("let","analysis") for z in yes)
        o[profile]={"allowed":len(yes),"reachable_price_inner":n_paid,
                    "program_lower_bound_for_funded_coverage_under_200":(n_paid+198)//199}
    assert [v["allowed"] for v in o.values()]==[187,290]
    assert [v["reachable_price_inner"] for v in o.values()]==[170,253]
    if len(sys.argv)>1 and sys.argv[1]=="--summary":
        print(json.dumps(o,indent=2,sort_keys=True))
    else:
        print("profile\touter\tslot\tinner\tstanding\tsource")
        for r in data: print("\t".join(r))
if __name__=="__main__":
    main()
