"""New documents for sentences that no document of the lists tests. Uses the notation of tools/documents.py of the tests-for-the-freeze delivery.
python3 -B newdocs.py TOOLS_FOLDER OUT"""
import json,sys
from pathlib import Path
sys.path.insert(0,sys.argv[1]); import documents as D
old=set(D.DOCS); doc,put,A2=D.doc,D.put,D.A2; E="document error"
doc("white-space-after-the-document","L15.6",edit=lambda d: json.dumps(d,ensure_ascii=False,separators=(",",":")).encode()+b" \t\r\n",W=2,C=0)
doc("a-reserved-label-twice-is-two-roots","L15.20",pool={"n":1,"r":["case","a",3,0,"n"]},decl=A2,builtin=["r","r"],expect="2 grounds")
doc("an-uncalled-definition-may-have-no-parameter","L19.5",{"d(p)":"x; x=local p","f()":"z; z=lit n"},W=2,C=0)
doc("no-call-without-arguments-where-no-run-comes","L19.6",{"d(p)":"x; x=local p","f(q)":"z; z=call g","g()":"y; y=lit n"},expect=E)
doc("an-analysis-that-starts-inside-its-own-subject","L3.7",
    {"d(p)":"x; x=call f y; y=local p","f(q)":"o; o=of r a 0:m else n; r=local q; n=local q; m=of w a 1:k else j; w=call f u; u=local o.b0; k=local m.b0; j=lit five"},
    pool={"v":["case","a",2,0,"u"],"u":["case","a",2,0,"t"],"t":["case","a",2,1,"five"],"five":5},decl=A2,W=99,C=0)
doc("option-declared-twice-is-three-grounds","L110.2",decl=[("option",2),("option",2)],expect="3 grounds")
doc("an-operand-that-fails-passes-the-failure-on","L9.5",{"d(p)":"x; x=add y z; y=lit n; z=call f u; u=local p","f(q)":"a.0(v) -> w; w=local r0.v"},pool={"n":1},decl=A2,W=99,C=99)
doc("a-refused-call-with-rules-inside-two-subjects","L128.11",{"d(p)":"x; x=of y a 0:g else h; g=local x.b0; h=lit n; y=of z b 0:k else l; k=local y.b0; l=lit n; z=call f u; u=local p","f(q)":"v -> w; w=local r0.v"},pool={"n":1},decl=D.AB,W=2,C=0)
doc("a-let-of-a-bare-none","L144",{"d(p)":"x; x=let y z; z=local x; y=of u a 0:v else w; u=local p; v=local y.b0; w=lit n"},pool={"n":1},decl=A2,W=9,C=0)
doc("a-variable-inside-an-argument-that-is-a-bare-none","L150.6",{"d(p)":"x; x=call f y; y=of z truth [] else w; z=local p; w=lit n","f(q)":"option.0(v) -> s; s=local r0.v"})
doc("two-grounds-a-repeated-branch-covers-nothing-more","L112.5",{"d(p)":"x; x=of y truth 0:u 0:v; y=local p; u=local p; v=local p"},expect="2 grounds")
doc("calls-that-wait-for-each-other-until-the-work-ends","L164.1 L164.2",{"d(p)":"x; x=call f y; y=local p","f(q)":"a; a=let b c; b=call f u; u=local q; c=local a"},W=200,C=0)
doc("a-self-call-as-the-result-until-the-work-ends","L164.5",{"d(p)":"x; x=call f y; y=local p","f(q)":"b; b=call f u; u=local q"},W=200,C=0)
doc("a-failure-names-one-value-twice","L75.9",{"d(p)":"x; x=call f y z; y=local p; z=local p","f(q,r)":"a.0(u), v -> w; w=local r0.v"},decl=A2)
doc("a-case-over-the-empty-tuple-of-the-document","L63.8",{"d(p)":"x; x=case option 1 y; y=lit e"},pool={"n":1,"e":["tuple",[]]})
if __name__=="__main__":
    import model
    out=Path(sys.argv[2]); out.mkdir(exist_ok=True)
    for n,d in D.DOCS.items():
        if n in old: continue
        (out/(n+".json")).write_bytes(d["raw"]); print(n, d["expect"] or model.predict(json.loads(d["raw"])))
