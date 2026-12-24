import json
B=lambda n:n.bit_length() or 1
G=10**9
names=[json.loads(l) for l in open('starts-0.jsonl',newline='\n')]
def cmp_(a,b):return a+b+3+4*B(2*(a+b+2))+1+(2*max(a,b) if a==b else 0)
def add(a,b):m=max(a,b);return a+b+m+1+4*B(2*(a+b+2))+2*(m+1)
def shrn(a,b):R=max(1,a-(0 if b==1 else 2**(b-1)));assert b<=B(a);return a+b+R+4*B(2*(a+2))+b+R
def xor(a,b):R=max(a,b);return a+b+R+4*B(2*(a+b+2))+R+1
one=(1,0);L=lambda n:(n,one)
# name -> events [(row, price, paid?)], struct lines, end, value, section, working, linked debit/available
R={}
def run(n,ev,struct,end,val,sec,work,unpaid=False):R[n]=dict(ev=ev,struct=struct,end=end,value=val,section=sec,work=work,unpaid=unpaid)
E,A=("entry","top.entry",one),lambda s:(s,"local.read",one)
Li=lambda s:(s,"literal.read",one)
run("comparison-short-of-both",[E,A("a#1"),A("a#2"),("r","compare.same-width",(cmp_(1,1),2))],0,"work","axis work at PairCheck; requested [24,2], deficits [1,1]","E4-b The phases of an event, in order. (also E3-b, compare.same-width)","1 with itself: 1+1+3+4*4+1+2=24 > W=23, c=2 > C=1: both short, so refused for work; paired row, both deficits exact. The written operand a is read twice.",True)
run("bare-none-meets-a-rule",[E,A("a"),("r","call.ordinary",one),("f.s","local.read",one)],3,"result","option.0(⟨⟩), name [\"builtin\",\"none\"]","E3-c DECIDED · Retain its field and payload sentence (bare none as a call argument; E3-c match.heads)","Lines: entry, analysis-enter, a, analysis-select (Q-CaseNone, else skipped), r, rule-selection matched rule 0, f.s, projection. e never read. In s: argument_origin and argument_paid_event (= payment of d.a).")
run("row-get-inside-before",[E,Li("t"),Li("o"),("r","(get.inside) not quoted",None)],0,"interruption","cause why, before-quote at d.r","E4-e Interruptions.","get ⟨2,6⟩ at 1 would cost 2+bits(1)=3, but nothing is quoted: requested, deficits, attempted_debit null.",True)
run("row-get-wrong-kind-commit",[E,A("a"),Li("b"),("r","get.wrong-kind",(3+2+1,0))],0,"interruption","cause why, after commit at d.r (event paid; handed-on none not shown)","E4-e Interruptions.","5 is no tuple: 3+2+1=6, exactly the 6 left.")
run("rules-that-nobody-calls",[E,A("a"),A("b"),("t","tuple.form",(3+1+1,2)),("r","mul.wrong-kind",(3+1+1,0))],0,"result","option.0(⟨⟩), name \"n\" (pool label)","E4-c Names. (use of a pool value also in a definition nobody calls; also MEMBERS meaning_manifest)","Tuple ⟨5⟩ is [\"formed\",1]. f.y is a literal of n, so n is used and names the admitted none; e names the empty tuple. head_coverage {f: all-variable-head}, possible_effects [].")
run("reads-an-empty-choice-name",[E,A("r")],0,"result","5, name \"x\"","E4-a What the reader takes. (Names)","A declared choice name may be empty and has none of the marks; count 1. choices then has the member \"\":1.")
run("ruled-call-stopped-before-quote",[E,A("a"),("r","(call.ordinary) not quoted",None)],0,"interruption","cause why, before-quote at d.r","E4-e Interruptions. (also MEMBERS, the lines of a run, in order)","A call interrupted by the schedule has no rule-selection line.",True)
run("row-add-natural-commit",[E,A("a"),Li("b"),("r","add.natural",(add(3,2),3))],0,"interruption","cause why, after commit at d.r (7 formed as [\"formed\",1], not shown)","E4-e Interruptions.","5+2: 3+2+4+16+8=33, c=bits(7)=3; the grant is met exactly.")
run("row-shr-wrong-kind-hold",[E,A("a"),Li("t"),("r","shr.wrong-kind",(3+1+1,0))],0,"interruption","cause why, at hold at d.r; requested [5,0], released","E4-e Interruptions.","3+1+1=5, exactly the 5 left, so the FullHold is reached; released, nothing paid.",True)
run("zero-computed-beside-zero-of-pool",[E,A("a"),A("b"),("s","shr.natural near",(shrn(2,2),1)),Li("z"),A("a2"),A("a3"),("s2","xor.natural",(xor(2,2),1)),Li("z2"),("c","compare.same-width",(cmp_(1,1),2)),("r","tuple.form",(3+3+1,4))],0,"result","⟨0,0,order.1(⟨⟩)⟩, name [\"formed\",4]; slots [\"formed\",1], [\"canonical\",\"natural-zero\"], [\"formed\",3]","E4-c Which events form values. (its paragraph: no look-up of equal contents)","3>>3: a=b=2, l=2, R=1, p=4: 4+1+16+3=24. 3 xor 3: 4+2+16+3=25. 0 with 0: 24, equal by contents. Tuple 1+1+1+3+1=7, c=4.")
run("row-get-wrong-kind-before",[E,A("a"),Li("b"),("r","(get.wrong-kind) not quoted",None)],0,"interruption","cause why, before-quote at d.r","E4-e Interruptions.","The index and subject are obtained, nothing is quoted.",True)
run("row-local-read-hold",[E,("r","local.read",one)],0,"interruption","cause why, at hold at d.r; requested [1,0], released","E4-e Interruptions.","The 1 left is held and released.",True)
f=lambda i:[("f.call "+i,"call.ordinary",one),("f.s"+i,"local.read",one),("f.m"+i,"local.read (let)",one),("f.n"+i,"local.read",one),("f.g"+i,"call.ordinary",one),("g.e"+i,"local.read",one),("f.t"+i,"tuple.form",(1+3+2+1,3))]
c1,c2=f("#1"),f("#2");c1[0]=("c",)+c1[0][1:];c2[0]=("e",)+c2[0][1:]
run("second-visits-in-a-callee",[E,A("a")]+c1+[Li("b")]+c2+[("r","tuple.form",(1+1+2+1,3))],8,"result","⟨⟨option.0(⟨⟩),5⟩,⟨option.0(⟨⟩),6⟩⟩, name [\"formed\",3]","E3 head: visits count across the run, analyses have a count of their own (E3-c analysis and calls)","Each f: analysis-enter, s, analysis-select, let-extension, m, n, call g, rule-selection, e, tuple [7,3]. 4 structural lines each. Activations 1 to 5. Every site of f and g has visit 2 the second time.")
run("reads-an-empty-label",[E,A("r")],0,"result","5, name \"\"","E4-a What the reader takes. (Names)","A label may be the empty text.")
rep={"report-no-W":("configuration / missing-required-grant, locus export(b), no extras","E4-a What the reader takes. (Members: grant) with E3-d table, missing-required-grant","W missing, C there: one ground. Not a document error."),
"stored-case-number-equals-its-count":("admission / root-case-number-out-of-range, locus input(handle h, reference x); alternative 2, catalogue_reference c, choice option, count 2, path [x,c]","E3-d table, root-case-number-out-of-range","Stored count 2 equals option's, so no descriptor ground; ordinal 2 is not below 2: one ground on the one root path x→c→y.")}
ref={"refuses-a-mark-in-a-listed-choice":("\"a declared choice name must contain none of the marks `.`, `(`, `)`, `,`\" (E3-a), kept by \"has none of the marks that E3-a lists\"; the name is a.b","E4-a What the reader takes. (Names); E3-a"),
"refuses-a-dot-in-site":("\"The name of a definition, a site, a parameter or a pattern variable isn't empty and has no dot\"; site a.b in f","E4-a What the reader takes. (Names)"),
"refuses-close-bracket-in-choice":("same rule, mark `)`; the name is a)","E4-a What the reader takes. (Names); E3-a"),
"refuses-a-stop-in-no-definition":("\"A definition or a site that isn't there ... are document errors\"; the schedule names e","E4-e Interruptions.")}
out=[];md=["# answers-0: 20 starts, by reasoning from the pages alone","","Exit and events are the same for both observers in all 20; linked-exact adds selected debit and available. Pairs are [work, construction].","","| # | start | exit | end | value / cause | paid | left | lines | linked: debit, available | section |","|---|---|---|---|---|---|---|---|---|---|"];wk=[]
for i,d in enumerate(names,1):
    n=d["start"];o={"name":n}
    if n in R:
        r=R[n];g=d["grant"];W,C=g["W"],g["C"];w=c=0;lk=None;rows=[]
        for k,(s,row,p) in enumerate(r["ev"]):
            last=k==len(r["ev"])-1;un=last and r["unpaid"]
            if p:
                fits=w+p[0]<=W and c+p[1]<=C
                assert fits or (last and r["end"]=="work" and w+p[0]>W),(n,s)
                assert not(last and r["end"]=="work" and fits)
            if not un:w+=p[0];c+=p[1]
            if (s==d["selection"][1] and not un):lk=(list(p),[W-w,C-c])
            rows.append(f"{s} {row} {list(p) if p else '-'}"+(" NOT PAID" if un else ""))
        lk=lk or ([0,0],[W-w,C-c]);left=[W-w,C-c];ln=len(r["ev"])+r["struct"]+1
        o.update(exit={"ordinary":0,"linked-exact":0},paid=[w,c],end=r["end"],value=5 if r["value"].startswith("5,") else r["value"],lines=ln,section=r["section"],left=left,linked={"selected_debit":lk[0],"available":lk[1]},events=rows)
        md.append(f"| {i} | {n} | 0/0 | {r['end']} | {r['value']} | {[w,c]} | {left} | {ln} | {lk[0]}, {lk[1]} | {r['section']} |")
        wk.append(f"{i}. **{n}** {'; '.join(rows)}. {r['struct']} structural lines, 1 projection. {r['work']}")
    elif n in rep:
        v,s,t=rep[n];o.update(exit={"ordinary":0,"linked-exact":0},paid=None,end="report",value=v,lines=1,section=s)
        md.append(f"| {i} | {n} | 0/0 | report | {v} | – | – | 1 | – | {s} |");wk.append(f"{i}. **{n}** {t}")
    else:
        v,s=ref[n];o.update(exit={"ordinary":2,"linked-exact":2},paid=None,end="refused",value=v,lines=0,section=s)
        md.append(f"| {i} | {n} | 2/2 | refused | {v} | – | – | 0 | – | {s} |");wk.append(f"{i}. **{n}** {v}. Nothing else in the document is wrong.")
    out.append(o)
md+=["","## Working",""]+wk+["","## Ambiguity","","No exit, price, end or line count rests on a guess. Only `section` is a judgement where several paragraphs apply (1, 2, 5, 14, 18). For 6, E3-a says \"a required grant object\", but both E3-a and E4-a say a missing W is a ground, not a document error."]
json.dump(out,open('answers-0.json','w'),ensure_ascii=False,indent=1);open('answers-0.md','w').write("\n".join(md)+"\n")
