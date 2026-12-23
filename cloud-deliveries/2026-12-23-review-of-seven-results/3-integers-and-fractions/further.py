"""Further inputs (PROPOSED) for guards that the delivered inputs do not notice; each with the answer it must have.
usage: further.py   runs them on the reference and on my evaluator, whole library and with the guard taken out."""
from oracle import *
h=fr(Q(1,2)); t=fr(Q(1,3)); n=lambda k:z(k); s56=fr(Q(5,6)); s16=fr(Q(1,6)); m=fr(Q(-1,2)); o=fr(Q(0)); bad=Case("zrow",1,())
FURTHER=[("q_checkadd: q_status(a)",cmd("q_checkadd",[(n(2),4),t,s56,n(-1),n(1)]),0),("q_checkadd: q_status(b)",cmd("q_checkadd",[h,(n(2),6),s56,n(-1),n(1)]),0),
 ("q_checkadd: q_rawstatus(c)",cmd("q_checkadd",[h,t,s56+(1,),n(-1),n(1)]),0),("q_checkadd: q_isint(u)",cmd("q_checkadd",[h,m,o,bad,n(1)]),0),
 ("q_checkadd: q_bezout(c)",cmd("q_checkadd",[h,t,s56,n(0),n(1)]),0),("q_checkadd: q_bezout(c)",cmd("q_checkadd",[h,t,(n(10),12),n(-1),n(1)]),0),
 ("q_checkmul: q_status(a)",cmd("q_checkmul",[(n(2),4),t,s16,n(1),n(0)]),0),("q_checkmul: q_status(b)",cmd("q_checkmul",[h,(n(2),6),s16,n(1),n(0)]),0),
 ("q_checkmul: q_rawstatus(c)",cmd("q_checkmul",[h,t,s16+(1,),n(1),n(0)]),0),("q_checkmul: q_isint(u)",cmd("q_checkmul",[h,o,o,bad,n(1)]),0),("q_checkmul: q_bezout(c)",cmd("q_checkmul",[h,t,s16,n(2),n(1)]),0)]
if __name__=="__main__":
    from without import guards,take_out
    F=load("fraction-F.json"); g={name:(dn,s,arm) for dn,s,arm,name in guards(F)}
    for name,v,e in FURTHER:
        r=reference(F,v); print(name,show(v),"expected",e,"reference",r[:3],"own",Machine(F).run(v)[:3],"without the guard:",show(Machine(take_out(F,*g[name])).run(v)[0]),"reference:",reference(take_out(F,*g[name]),v)[0][:60])
    # what the test after solving costs: its refusal can never be reached
    x=F
    for dn,s,arm,name in list(guards(F)):
        if dn=="q_solvevalid": x=take_out(x,dn,s,arm)
    v=cmd("q_solve",[fr(Q(i)) for i in(1,2,3,4,5,6)]); a,b=Machine(F).run(v),Machine(x).run(v); print("solve 1..6 with and without the final test:",a[1:],b[1:],"same answer:",a[0]==b[0])
    # guards that no input can notice by its answer: tried on a finite set of odd values
    I=load("integer-F.json"); import json as j
    atoms=[0,1,2,()]; tags=[("zrow",0),("zrow",1),("order",1),("order",2),("option",1),("truth",1)]
    l=atoms+[Case(a,b,p) for a,b in tags for p in atoms]+[(p,) for p in atoms]+[(p,q) for p in atoms for q in atoms]; l+=[Case(a,b,p) for a,b in tags for p in l[4:]]
    y=j.loads(j.dumps(I)); d=y["program"]["definitions"]["z_isint"]; d["sites"][d["rules"][2]["body"]]=["literal","one"]
    A,B=Machine(I),Machine(y); n=0; bad=0
    for op,k in INT[1:]:
        good=[z(-7),z(3),z(-3),z(2)][:len(k)]
        for i in range(len(k)):
            for w in l: v=cmd(op,good[:i]+[w]+good[i+1:]); n+=1; bad+=A.run(v)[0]!=B.run(v)[0]
    print("z_isint without its last rule: calls",n,"other answer",bad)
    for op in("q_checkadd","q_checkmul"):
        A,B=Machine(F),Machine(take_out(F,*g[op+": q_isint(v)"])); n=bad=0
        for a,b in((h,t),(h,m),(h,o),(o,o),(m,t)):
            c=val(a)+val(b) if op=="q_checkadd" else val(a)*val(b)
            for u in(0,1,-1):
                for w in l: v=cmd(op,[a,b,fr(c),z(u),w]); n+=1; bad+=A.run(v)[0]!=B.run(v)[0]
        print(op,"without the test of v: calls",n,"other answer",bad)
