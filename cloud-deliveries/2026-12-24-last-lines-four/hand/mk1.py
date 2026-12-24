import json
b=lambda x:max(1,x.bit_length())
# prices
p=b(2*(3+2+2)); cmpd=3+2+3+4*p+1
p=b(2*6); mul=4+4+(4+8*p)+(4+8)
p=b(2*10); cmps=8+3+4*p+1+8
print("cmp 5,2",cmpd,"mul 3,3",mul,"cmp 9,9",cmps,"total",1+4*(2+mul)+cmps+9+3+1,"C",4*4+2+4)
G=10**9
R="refused";V="E4-a · What the reader takes"
A=[
("refuses-a-parameter-in-a-rule",0,V+" (Trees)","'a parameter in the tree under the root'; E3-a 'Hide parameters in ruled bodies.' Site f.a reads f.q in a rule's body, so it names no binder in scope."),
("refuses-an-empty-variable",0,V+" (Names)","'The name of ... a pattern variable isn't empty'. Pattern [\"var\",\"\"]; the local f.r0. would otherwise resolve."),
("refuses-a-byte-order-mark",0,V+" (Text)","'in strict UTF-8, without a byte order mark'. File begins EF BB BF; the rest is a sound start."),
("64-open-and-a-hold-at-one-more",dict(paid=[128,0],end="interruption",value="cause timer, at f.c visit 63 (activation 64), HostStop at hold",lines=130,left=[G-128,G],req=[1,0],de=[0,0],ev="entry [1,0]; d.q local [1,0]; d.r call [1,0]; 62 times (f.a local [1,0], f.c call [1,0]); f.a visit 63 [1,0]; f.c visit 63 quoted [1,0], held, released"),"E4-e · Interruptions (row hold); also E4-e Limits of a build ('A stop ordered by the schedule ... is judged as the ordered stop') and E3-g frames","3+2*62+1=128 paid, event 129 stops; no let-extension line, since no initializer returns."),
("example-1-shifted-left-by-9",dict(paid=[3,0],end="work",value="axis work at d.r, WorkCheck, certified (2^3 > 3)",lines=5,left=[3,1],req=[None,None],de=[None,None],ev="entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r shl.natural refused, no written price"),"E4-b · The certified stop of shl","At the shift W=3, a=1, b=4 >= bits(3)+2=4. S=1+8..1+15, D={minus1,plus1,power3}..{minus2,plus1,power4}, short, both deficits null."),
("row-compare-wrong-kind-paid",dict(paid=[8,0],end="result",value='option.0(⟨⟩), name ["builtin","none"]',lines=5,left=[0,0],req=[5,0],de=[0,0],ev="entry [1,0]; d.a local [1,0]; d.t literal [1,0]; d.r compare.wrong-kind [5,0]"),"E3-b · Charges and timing (table, compare.wrong-kind)","h(5)+h(tuple)+1=3+1+1=5; 3+5=8=W; c=0 with C=0. Nothing formed."),
("refuses-a-program-as-text",0,V+" (Members)","'The program has exactly `entry` and `definitions`'; E3-a 'So is a value of another form or kind'."),
("row-compare-different-width-hold",dict(paid=[3,0],end="interruption",value="cause why, at d.r visit 1, HostStop at hold",lines=5,left=[25,2],req=[25,2],de=[0,0],ev="entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r compare.different-width quoted [25,2], held, released"),"E4-e · Interruptions (row hold)","a=3,b=2,p=bits(14)=4: 3+2+3+16+1=25, c=2; exactly funded, so FullHold is reached."),
("row-length-wrong-kind-commit",dict(paid=[6,0],end="interruption",value="cause why, at d.r visit 1, HostStop after commit",lines=4,left=[0,0],req=[4,0],de=[0,0],ev="entry [1,0]; d.a local [1,0]; d.r length.wrong-kind [4,0], commit and stop"),"E4-e · Interruptions (row commit)","h(5)+1=4; 2+4=6=W. Paid, then stopped; projection has stop, no result."),
("refuses-a-grant-in-quotes",0,V+" (Values of these members)","'`W` and `C` are numbers'. W is the string \"5\"; it is present, so not the ground missing-required-grant."),
("refuses-an-empty-definition-name",0,V+" (Names)","'The name of a definition ... isn't empty'. Definition \"\" is otherwise sound."),
("refuses-admission-mode",0,V+" (Members)","'Any other member ... is a document error'; E3-a 'Reject admission_mode', 'All the rest stays rejected'."),
("refuses-a-number-in-quotes",0,V+" (Values of these members)","'`pool` maps each label to a value: a number in decimal, ...'. y is the string \"6\"; it is unused, but the rule holds for every label."),
("equal-value-formed-twice",dict(paid=[286,22],end="result",value='⟨9,9,order.1(⟨⟩)⟩, name ["formed",6]',lines=16,left=[0,0],req=[13,4],de=[0,0],ev="entry [1,0]; a,a [1,0] each, m mul [56,4]; a2,a2, n mul [56,4]; a3,a3, m2 mul [56,4]; a4,a4, n2 mul [56,4]; c compare.same-width [40,2]; r tuple [13,4]"),"E4-c · Names / 'There is no look-up of equal contents'","mul 2+2+4+36+12=56; compare 8+3+20+1+8=40; tuple (4+4+1)+3+1=13. W 1+4*58+40+13=286, C 16+2+4=22. m,n,m2,n2,c,r are formed 1..6; slots formed 1,2,5."),
("row-add-natural-before",dict(paid=[3,0],end="interruption",value="cause why, at d.r visit 1, HostStop before-quote",lines=5,left=[G-3,G],req=None,de=None,ev="entry [1,0]; d.a local [1,0]; d.b literal [1,0]; d.r add stopped, no quote"),"E4-e · Interruptions (row before-quote)","Operands obtained, fragments [], requested and deficits null."),
("refuses-a-site-as-parameter",0,V+" (Names)","'The parameters of one definition differ from each other and from the names of its sites'. f has parameter a and site a."),
("reads-declarations-as-object",dict(paid=[2,0],end="result",value='5, name "x"',lines=3,left=[G-2,G],req=[1,0],de=[0,0],ev="entry [1,0]; d.r local [1,0]"),V+" (Values of these members)","'`declarations` is an object from choice name to count, or a list of pairs'. choices shows a:1 besides the built-ins."),
("refuses-no-admissions",0,V+" (Members)","'The top object has exactly ... `admissions` ...', 'any that is missing is a document error'. No ground unadmitted-handle: that needs the member."),
("screen-under-a-tuple-of-a-rule",0,"E4-d · Pre-entry decision (the screen of B14)","'if at a live site the operand is an analysis ... the start gets exit 2 and no line'. f reached from d.r, rule 0 live, f.m mul has operand f.c = case_of. Document and grounds are clean (option resolves, else is there)."),
("refuses-more-in-program",0,V+" (Members)","'The program has exactly `entry` and `definitions`'. The member note is more."),
]
names=[json.loads(l.decode('utf-8-sig'))["start"] for l in open("starts-1.jsonl","rb")]
assert names==[a[0] for a in A]
def nodup(p):
    assert len({k for k,_ in p})==len(p); return dict(p)
for l in open("starts-1.jsonl","rb"): json.loads(l.decode('utf-8-sig'),object_pairs_hook=nodup)
J=[];T=["# Answers, starts 1 (by hand from the page)","","Exits and line counts are the same for both observers. Refused: exit 2, 0 lines, nothing else found wrong.","","| # | start | exit | end | paid | left | requested / deficits (last event) | lines | section |","|---|---|---|---|---|---|---|---|---|"]
W=["","## Working",""]
s=lambda x:json.dumps(x)
for i,(n,d,sec,why) in enumerate(A,1):
    e=2 if d==0 else 0
    J.append(dict(name=n,exit={"ordinary":e,"linked-exact":e},paid=d["paid"] if d else None,end=d["end"] if d else R,value=d["value"] if d else why,lines=d["lines"] if d else 0,section=sec, left=d["left"] if d else None,requested=d["req"] if d else None,deficits=d["de"] if d else None))
    T.append(f"| {i} | {n} | {e} | "+(f"{d['end']}: {d['value']} | {d['paid']} | {d['left']} | {s(d['req'])} / {s(d['de'])} | {d['lines']}" if d else "refused | – | – | – | 0")+f" | {sec} |")
    W.append(f"{i}. **{n}**: {why}"+(f" Events: {d['ev']}." if d else ""))
W+=["","## Ambiguities","","None changes an answer. #4: the table of E3-c/E4-e gives no limit on frames for the reference (E3-g), so the frame bound of 64 plays no part; only a compiled run could stop earlier. The section of #4, #6 and #14 is a choice among several that fit."]
json.dump(J,open("answers-1.json","w"),ensure_ascii=False,indent=1)
open("answers-1.md","w").write("\n".join(T+W)+"\n")
