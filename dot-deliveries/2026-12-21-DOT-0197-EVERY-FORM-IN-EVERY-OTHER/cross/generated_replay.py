"""Second semantic writer for the generated funded deck.

No import of cover/generator/coverage extractor. The earlier independent
state and data decoder comes from recheck; this extends only SOLVED deck
syntax, and checks the author answer separately. Sites and reaches are
derived from evaluation. No inferred native or stop bytes.
"""
import csv
import json
from pathlib import Path
import sys

import evaluator
from compare_author import signature_a, signature_b
from recheck import Run, bits, contribution, show, value

HERE=Path(__file__).resolve().parent
DELIVERY=HERE.parent
PUBLIC=DELIVERY/"coverage"
PRICED={"literal","local","call-plain","call-ruled","tuple","case",
        "add","sub","compare","get","length"}


class DeckRun(Run):
    def __init__(self,offer):
        super().__init__(offer)
        self.edges=set()
        self.peak_depth=0
        self.active={}
        self.begin={}
        self.finished={}

    def classify(self, node):
        if node[0]=="prim":
            return node[1]
        if node[0]=="case_of":
            return "analysis"
        if node[0]!="call":
            return node[0]
        return "call-plain" if "root" in self.defs[node[1]] else "call-ruled"

    def go(self,d,n,a,env,depth,parent=None):
        self.peak_depth=max(self.peak_depth,depth)
        site=tuple(self.stamp(d,n))+(a,)
        nd=self.defs[d]["sites"][n]
        ty=self.classify(nd)
        self.active[site]=ty
        self.begin[site]=len(self.commits)
        if parent:
            self.edges.add((*parent,ty,site))
        answered=self.decide(d,n,a,env,depth,site,nd,ty)
        self.finished[site]=len(self.commits)
        return answered

    def decide(self,d,n,a,env,depth,site,nd,ty):
        call=lambda child,role,idx=None,bs=env: self.go(
            d,child,a,bs,depth,(ty,role,idx,site))
        if ty in ("literal","local"):
            ans=self.catalogue[nd[1]] if ty=="literal" else env[nd[1]]
            return self.attempt(site[:3],a,ty+".read",1,ans)
        if ty=="let":
            x=call(nd[1],"init")
            return call(nd[2],"body",bs={**env,d+"."+n:x["content"]})
        if ty=="analysis":
            x=call(nd[1],"subject")
            y=x["content"]
            if y[0]!="C" or y[1]!=nd[2]:
                return value(self.none,self.names[self.none],x["witness"],
                             ["Q-CaseNone",site[:3],a])
            for i,(tag,body) in enumerate(nd[3]):
                if y[3]==tag:
                    return call(body,"arm",i,{**env,d+"."+n+".b"+str(i):y[4]})
            assert nd[4] is not None
            return call(nd[4],"else")
        if ty.startswith("call-"):
            retained = [call(s,"arg-first" if not i else "arg-later",i)
                        for i,s in enumerate(nd[2])]
            args = [x["content"] for x in retained]
            self.attempt(site[:3],a,"call.ordinary",1,
                         assignment=[x["witness"] for x in retained])
            supplier=self.commits[-1]["ordinal"]
            self.activations+=1
            callee_id=self.activations
            fn=nd[1]
            definition=self.defs[fn]
            if ty=="call-plain":
                body=definition["root"]
                new_env=dict(zip([fn+"."+x for x in definition["parameters"]],args))
                parent_name=ty
                idx=None
            else:
                for idx,rule in enumerate(definition["rules"]):
                    bindings={}
                    if all(self.match(pat,x,bindings) for pat,x in zip(rule["patterns"],args)):
                        body=rule["body"]
                        new_env={f"{fn}.r{idx}.{tag}":v for tag,v in bindings.items()}
                        break
                else:
                    raise AssertionError("unexpected unmatched funded deck")
                parent_name="rule"
            ans=self.go(fn,body,callee_id,new_env,depth+1,(parent_name,"body",idx,site))
            return value(ans["content"],ans["name"],supplier,ans["origin"])
        if ty=="tuple":
            xs=tuple(call(s,"field-first" if not i else "field-later",i)["content"]
                     for i,s in enumerate(nd[1]))
            c=len(xs)+1
            return self.attempt(site[:3],a,"tuple.form",sum(map(contribution,xs))+c,
                                ("T",xs),c,formed=True)
        if ty=="case":
            x=call(nd[3],"payload",0)["content"]
            return self.attempt(site[:3],a,"case.form",contribution(x)+2,
                                ("C",nd[1],self.choices[nd[1]],nd[2],x),2,formed=True)
        if ty=="length":
            x=call(nd[1],"subject",0)["content"]
            if x[0]!="T":
                return self.attempt(site[:3],a,"length.wrong-kind",contribution(x)+1,self.none)
            j=len(x[1]); width=bits(j)
            return self.attempt(site[:3],a,"length.tuple",1+width,("N",j),width,formed=True)
        if ty=="get":
            x=call(nd[1],"tuple",0)["content"]
            y=call(nd[2],"index",1)["content"]
            w=contribution(x)+contribution(y)+1
            if x[0]!="T" or y[0]!="N":
                return self.attempt(site[:3],a,"get.wrong-kind",w,self.none)
            if y[1]>=len(x[1]):
                return self.attempt(site[:3],a,"get.outside",w,self.none)
            return self.attempt(site[:3],a,"get.inside",2+bits(y[1]),x[1][y[1]])
        x=call(nd[2][0],"left",0)["content"]
        y=call(nd[2][1],"right",1)["content"]
        if x[0]!="N" or y[0]!="N":
            return self.attempt(site[:3],a,ty+".wrong-kind",
                                contribution(x)+contribution(y)+1,self.none)
        left,right=x[1],y[1]
        z,h=bits(left),bits(right)
        m=max(z,h)
        k=4*bits(2*(z+h+2))
        if ty=="compare":
            n_cmp=(left>right)-(left<right)+1
            return self.attempt(site[:3],a,"compare",
                                z+h+4+k+(2*m if z==h else 0),
                                ("C","order",3,n_cmp,self.empty),2,formed=True)
        assert ty in ("add","sub"),ty
        # This arm is only the funded deck; prior independent refusal replay
        # places the sizing after a work hold and checks the short branches.
        w=z+h+k+2*(m+1)+(m+1 if ty=="add" else z)
        n=left+right if ty=="add" else max(left-right,0)
        return self.attempt(site[:3],a,ty+".natural",w,("N",n),bits(n),formed=True)

    def funded(self):
        d=self.start
        self.attempt(self.stamp(d,"entry"),1,"top.entry",1)
        p=self.defs[d]["parameters"]
        assert len(p)==1
        ret=self.go(d,self.defs[d]["root"],1,{d+"."+p[0]:self.argument},0)
        selected=[r for r in self.commits if tuple(r["site"])==self.selected]
        assert len(selected)==1,self.selected
        assert self.avail==[0,0],self.avail
        return show(ret["content"]),[selected[0]["request"],selected[0]["after"]]


def funded_deck():
    s=json.loads((PUBLIC/"COVER-SUMMARY.json").read_text())
    rows={}
    for meta in s["offers"]:
        offer=json.loads((DELIVERY/meta["offer"]).read_text())
        i=DeckRun(offer)
        result,sample=i.funded()
        assert [offer["grant"]["W"],offer["grant"]["C"]]==[
            meta["work"],meta["construction"]]
        assert len(i.commits)==meta["paid"]<200
        assert i.peak_depth<=meta["open_calls_upper_bound_excluding_entry"]<=64
        eligible={(o,role,inner) for o,role,index,_os,inner,_is in i.edges
                  if not role.endswith("-later") or index==1}
        assert len(eligible)==meta["unique_pairs"],(len(eligible),meta)
        answer=json.loads((DELIVERY/meta["answer"]).read_text())
        assert answer["ordinary"]=={"phase":"Return","value":result}
        assert answer["linked_exact"]=={"phase":"Return","value":result,"sample":sample}
        assert [[*p[:3], p[5],p[6]] for p in answer["paid"]]==[
            [".".join(e["site"][:2]),e["site"][2],e["activation"],e["request"],e["after"]]
            for e in i.commits]
        for observer in ("linked-exact","ordinary"):
            a=evaluator.evaluate(offer,observer=observer)
            assert a["phase"]=="Return" and a["value"]==result
            assert a["committed_pair"]==[meta["work"],meta["construction"]]
            assert a["available"]==[0,0]
            assert a["sample"]==(sample if observer=="linked-exact" else None)
            assert signature_a(a["paid"])==signature_b(i.commits)
        rows[meta["start"]]=i
    return rows


def main():
    decks=funded_deck()
    assert len(decks)==8
    allowed=set()
    with (HERE/"taxonomy.tsv").open() as f:
        for r in csv.DictReader(f,delimiter="\t"):
            if r["admissibility"]=="PERMITTED":
                allowed.add((r["profile"],r["outer"],r["role"],r["inner"]))
    expected=set()
    spot={}
    for phase in ("a3a","a3b"):
        for line in (PUBLIC/f"COVER-INDEX-{phase}.jsonl").read_text().splitlines():
            r=json.loads(line)
            i=decks[r["start"]]
            key=(r["profile"],r["outer"],r["slot"],r["inner"])
            assert key not in expected,key
            expected.add(key)
            os=(r["outer_definition"],r["outer_occurrence"],r["outer_visit"],r["outer_activation"])
            ins=(r["inner_definition"],r["inner_occurrence"],r["inner_visit"],r["inner_activation"])
            edge=(r["outer"],r["slot"],r["slot_index"],os,r["inner"],ins)
            assert edge in i.edges, edge
            assert (i.active[ins] in PRICED)==r["inner_is_priced"]
            commits = {tuple(e["site"])+(e["activation"],):e for e in i.commits}
            if r["outer_priced_after_inner"]:
                assert os in commits
                assert commits[os]["ordinal"]>i.finished[ins]
            if r["outer"] in ("call-plain","rule") and r["slot"]=="body":
                assert os[0]!=ins[0] and os[-1]!=ins[-1] and os in commits
                assert commits[os]["ordinal"]<=i.begin[ins]
                spot.setdefault(r["outer"]+" body",edge)
            elif r["outer"]=="let" and r["slot"]=="body":
                assert os[0]==ins[0] and os[-1]==ins[-1] and os not in commits
                spot.setdefault("let body",edge)
    assert len(expected)==477 and expected==allowed
    out={"status":"independent desk replay; no executable wire/physical assurance",
         "pairs":len(expected),"compared_observer_runs":2*len(decks),"spot":spot,
         "deck":{n:{"paid":len(x.commits),"actual_open_call_depth":x.peak_depth,
                    "root_grant":x.initial} for n,x in decks.items()}}
    json.dump(out,sys.stdout,sort_keys=True,separators=(",",":"))
    print()


if __name__=="__main__": main()
