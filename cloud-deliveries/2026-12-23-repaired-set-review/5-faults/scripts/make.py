import json,sys
from dsl import doc,dump
L=lambda r:["literal",r]; V=lambda b:["local",b]
P={"v0":0,"v1":1,"v2":2,"v3":3,"v4":4,"e":["tuple",[]],"none":["case","option",2,0,"e"],"some":["case","option",2,1,"v3"]}
def pool(*k,**x): return {**{n:P[n] for n in k},**x}
PM='a1_runtime.c'; R='compiler/m2/runtime/'; M='compiler/m2/machine/'
F=[]
def f(id,side,file,old,new,sentence,breaks,guess,w,obs="ordinary"):
    F.append(dict(id=id,side=side,file=file,old=old,new=new,sentence=sentence,breaks=breaks,guess=guess,observer=obs,witness=w))
e="evaluator"; p="program.ml"
two=[["n0",["tuple",["n1","n2"]]],["n1",["call","f",["n3"]]],["n2",["call","f",["n4"]]],["n3",V("d.p")],["n4",V("d.p")]]
S=lambda *x:dict(x)
f("F01",e,p,'        let n = Option.value (Hashtbl.find_opt counts site) ~default:0L in',
 '        let site = Printf.sprintf "%s/%d" site env.activation in\n        let n = Option.value (Hashtbl.find_opt counts site) ~default:0L in',
 "E3-c: Enter analysis once per reach with a run-wide checked visit.","an analysis reached in a second activation gets visit 1 again","seen",
 doc("w",[("d","p","n0",dict(two)),("f","p","m0",{"m0":["case_of","m1","option",[],"m2"],"m1":V("f.p"),"m2":L("v1")})],pool("v1","e","some","v3"),"some"))
f("F02",e,p,'pending_subjects := List.tl !pending_subjects;','pending_subjects := [];',
 "Contract 92: after the stop line come one analysis-subject-cut line for each open subject, innermost first.","a finished inner analysis closes the outer open subject too, so a later cut writes no line for the outer one","missed",
 doc("w",[("d","p","n0",{"n0":["case_of","n1","option",[],"n6"],"n1":["let","n2","n5"],"n2":["case_of","n3","option",[],"n4"],"n3":V("d.p"),"n4":L("v1"),"n5":L("v1"),"n6":L("v1")})],pool("v1","v3","some"),"some",W=3))
f("F03",e,p,'"pending_primitives", Json.Arr (List.rev !primitive_frames); "phase", str "HostStop";','"pending_primitives", Json.Arr !primitive_frames; "phase", str "HostStop";',
 "Contract 92: retain all pending argument, primitive and formation frames, outer to inner within each stack.","a stop before the quote inside two nested primitives lists them inner first","missed",
 doc("w",[("d","p","n0",{"n0":["prim","add",["n1","n4"]],"n1":["prim","sub",["n2","n3"]],"n2":L("v2"),"n3":L("v1"),"n4":L("v1")})],pool("v1","v2"),"v1",sched=["d","n3",1],after="before-quote"))
f("F04",e,p,'if List.exists all_variables rules then','if all_variables (List.nth rules (List.length rules - 1)) then',
 'E3-e: head_coverage maps ruled definitions to "all-variable-head" if any head consists solely of variables.',"the all-variable head is looked for only in the last rule","missed",
 doc("w",[("d","p","n0",{"n0":["call","f",["n1"]],"n1":V("d.p")}),("f","p",[([["var","x"]],"m0"),([["con","option",0,[]]],"m1")],{"m0":V("f.r0.x"),"m1":L("v1")})],pool("v1"),"v1"))
f("F05",e,p,"          List.iter (fun (_, _, body) -> mark body) (Branch_map.entries branches);\n          (match otherwise with Some body -> mark body | None -> ())","          List.iter (fun (_, _, body) -> mark body) (Branch_map.entries branches)",
 "E3-d: Within reached definitions visit all rule bodies, including alternatives regardless of predicted outcomes.","the else of an analysis in a rule body is not inspected, so an analysis under a primitive there is run","missed",
 doc("w",[("d","p","n0",{"n0":["call","f",["n1"]],"n1":V("d.p")}),("f","p",[([["var","x"]],"m0")],{"m0":["case_of","m1","option",[[0,"m2"]],"m3"],"m1":V("f.r0.x"),"m2":L("v1"),"m3":["prim","add",["m4","m5"]],"m4":["case_of","m6","option",[],"m7"],"m5":L("v1"),"m6":L("v1"),"m7":L("v1")})],pool("v1"),"v1"))
f("F06",e,p,None,None,"Contract 92: a callee inherits pending contexts.","the body of a rule doesn't show the formation that waits in the caller","seen",
 doc("w",[("d","p","n0",{"n0":["tuple",["n1"]],"n1":["call","f",["n2"]],"n2":V("d.p")}),("f","p",[([["var","x"]],"m0")],{"m0":V("f.r0.x")})],pool("v1"),"v1"))
f("F07",e,p,"  if paid.p_definition=selected_definition && paid.p_occurrence=selected_occurrence &&","  if stopped = None && paid.p_definition=selected_definition && paid.p_occurrence=selected_occurrence &&",
 "E3-e: Preserve the publication, debit and sample at a stop after the Commit; sample immediately after the selected Commit.","the event at which the schedule stops after its Commit gives no sample to linked-exact","seen",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1"),"v1",sched=["d","n0",1],after="commit",sel=["d","n0",1]),"linked-exact")
f("F08",e,p,None,None,"E3-b: Skip the index body at j=0 or bits(i)>bits(j), otherwise test it under hold.","the index is read whenever it fits a machine word","seen",
 doc("w",[("d","p","n0",{"n0":["get","n1","n2"],"n1":["tuple",["n3","n4"]],"n2":L("v4"),"n3":L("v1"),"n4":L("v1")})],pool("v1","v4"),"v1"))
f("F09",e,p,'if range then note "root-case-number-out-of-range";','if range && (match resolution with Unavailable -> false | _ -> true) then note "root-case-number-out-of-range";',
 "E3-d: Independently test the ordinal against the stored count (contract 34: in all three situations).","a root case whose choice is declared twice gives no range ground","missed",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1",x=["case","a",1,5,"v1"]),"x",decl=[("a",1),("a",1)]))
f("F10",e,p,None,None,"Contract 76: Route a position through both the subject and the chosen body of an analysis.","the else of an analysis that is a call argument is not known as a producer, so the run ends in an internal fault","seen",
 doc("w",[("d","p","n0",{"n0":["call","g",["n1"]],"n1":["case_of","n2","option",[[0,"n3"]],"n4"],"n2":V("d.p"),"n3":L("v1"),"n4":L("v2")}),("g","p","m0",{"m0":V("g.p")})],pool("v1","v2","v3","some"),"some"))
f("F11",e,p,"let forward () = k { reference = o.reference; witness = Paid paid } in","let forward () = k { reference = o.reference; witness = (match o.witness with Structural (origin, _) -> Structural (origin, Some paid) | Paid _ -> Paid paid) } in",
 "Contract 68: At an O6 return the moved result ticket takes the frame creator's caller-site Commit as its witness, even for a structurally obtained body result.","a bare none that a call returns keeps its structural origin in the caller","seen",
 doc("w",[("d","p","n0",{"n0":["tuple",["n1"]],"n1":["call","f",["n2"]],"n2":V("d.p")}),("f","p","m0",{"m0":["case_of","m1","option",[],"m2"],"m1":V("f.p"),"m2":L("v1")})],pool("v1"),"v1"))
f("F12",e,p,'| Structural (origin, Some _) -> ["argument_origin", origin]','| Structural (origin, Some _) when depth = 0 -> ["argument_origin", origin]',
 "E3-e: A variable that is bound inside an argument that is a bare none has argument_origin beside argument_paid_event.","a variable below a constructor of the head shows only the payment","missed",
 doc("w",[("d","p","n0",{"n0":["call","g",["n1"]],"n1":["case_of","n2","option",[],"n3"],"n2":V("d.p"),"n3":L("v1")}),("g","p",[([["con","option",0,[["var","x"]]]],"m0")],{"m0":V("g.r0.x")})],pool("v1"),"v1"))
f("F13",e,p,"    | label, Nat_entry _ -> ignore (install label)","    | label, Nat_entry v when not (B8.is_zero v) -> ignore (install label)",
 "E3-c: Seed every catalogue natural (contract 44: including unrooted ones); E3-e: canonical_zero only for a zero seeded from the catalogue.","a zero of the pool that no root reaches is not seeded, so canonical_zero is missing","missed",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v0","v1"),"v1"))
f("F14",e,p,"let builtin at key reserved stored = match Index.find index key with Some r -> r\n    | None when e3 s.profile ->","let builtin at key reserved_name stored = match Index.find index key with Some r when List.exists (fun l -> known l = Some r) reserved -> r\n    | _ when e3 s.profile -> let reserved = reserved_name in",
 "E3-c: Reuse equal rooted constants first.","an empty tuple that only a literal reaches is not taken as the constant","missed",
 doc("w",[("d","p","n0",{"n0":["let","n1","n2"],"n1":L("e"),"n2":["prim","compare",["n3","n4"]],"n3":L("v1"),"n4":L("v1")})],pool("v1","e"),"v1"))
f("F15",e,p,"_loom_order_37530_1 = (Nat.to_decimal alternative)","_loom_order_37530_1 = (string_of_int (Option.value (int_of_string_opt (Nat.to_decimal alternative)) ~default:max_int))",
 "E3-c: Test kind and full tag before descent.","two case numbers above 62 bits of one choice count as the same tag","missed",
 doc("w",[("d","p","n0",{"n0":["call","f",["n1"]],"n1":V("d.p")}),("f","p",[([["con","a",2**70,[["var","x"]]]],"m0"),([["var","y"]],"m1")],{"m0":L("v1"),"m1":L("v2")})],pool("v1","v2",x=["case","a",2**70+5,2**70+1,"v1"]),"x",decl=[("a",2**70+5)]))
f("F16",e,p,"arity @ List.concat positions","(if arity <> [] then arity else List.concat positions)",
 "E3-d: Count a head arity mismatch once per head independently of faults in all its written patterns.","a head of the wrong length hides its other faults","seen",
 doc("w",[("d","p","n0",{"n0":V("d.p")}),("f","p",[([["var","x"],["var","x"]],"m0")],{"m0":L("v1")})],pool("v1"),"v1"))
f("F17",e,p,"| Some n -> charge true r n","| Some _ -> ()",
 "E3-d: Count every path, including identical label paths through repeated slots.","a faulty label that a reserved root reaches twice counts once","seen",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1","e",bad=["case","zz",2,0,"e"],t=["tuple",["bad","bad"]]),"v1",bp=["t"]))
f("F18",e,"nat.ml",None,None,"E3-b: Exact arithmetic only.","a borrow is lost where two limbs are equal, so the balance of a grant from 2^60 on is wrong","missed",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1"),"v1",W=2**60))
f("F19",e,p,"  if paid.p_definition=selected_definition && paid.p_occurrence=selected_occurrence &&",'  if paid.p_occurrence <> "entry" && paid.p_definition=selected_definition && paid.p_occurrence=selected_occurrence &&',
 "E3-d: Only the top entry is priced as entry; E3-e: Linked-exact adds the selected Commit debit.","a linked-exact purchase of the entry event gets no sample","seen",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1"),"v1",sel=["d","entry",1]),"linked-exact")
pat=["var","x"]
for _ in range(28): pat=["con","option",1,[pat]]
f("F20",e,"json_in.ml","if depth >= depth_bound then","if depth + 1 >= depth_bound then",
 "PROGRAM-INPUT 18 (kept by E3-a): 64 open arrays or objects are permitted; opener 65 gives a tool error.","a document with exactly 64 open containers is refused","missed",
 doc("w",[("d","p","n0",{"n0":["call","f",["n1"]],"n1":V("d.p")}),("f","p",[([pat],"m0"),([["var","y"]],"m1")],{"m0":L("v1"),"m1":V("f.r1.y")})],pool("v1"),"v1"))
c="compiled"
f("C01",c,R+"a1_runtime.c","clamped(r->o->select_visit)==r->im->visits[e->i]","(uint32_t)clamped(r->o->select_visit)==r->im->visits[e->i]",
 "E3-a: selection [definition,occurrence,visit] with a natural; E3-e: zero debit and final availability if it never committed.","a selected visit is cut to 32 bits, so visit 2^32+1 selects visit 1","missed",
 doc("w",[("d","p","n0",{"n0":V("d.p")})],pool("v1"),"v1",sel=["d","n0",2**32+1]),"linked-exact")
f("C02",c,R+"a1_nat.c","borrow=a<limb(y,i)+borrow;","borrow=a<limb(y,i);",
 "E3-b: sub.natural emits the truncated difference. Exact arithmetic only.","a borrow is lost at a limb where both operands have the same 32 bits","missed",
 doc("w",[("d","p","n0",{"n0":["prim","sub",["n1","n2"]],"n1":V("d.p"),"n2":L("y")})],{"x":(5<<64)+(3<<32),"y":(1<<64)+(3<<32)+1},"x"))
f("C03",c,R+"a1_analysis.h","next.origin=A1_SOURCE(t); next.subject=b->id;","next.origin=(producer){t->site,t->visit,t->ordinal}; next.subject=b->id;",
 "E3-c: Accept bare none in subjects. Preserve structural origin.","where the subject of an analysis is a bare none of another, the variable names the payment and not the structural origin","missed",
 doc("w",[("d","p","n0",{"n0":["case_of","n1","option",[[0,"n4"]],"n5"],"n1":["case_of","n2","truth",[],"n3"],"n2":V("d.p"),"n3":L("v1"),"n4":V("d.n0.b0"),"n5":L("v1")})],pool("v1"),"v1"))
f("C04",c,R+"a1_analysis.h","uint64_t *v=r->im->visits+FIRST(r->im,i);","uint64_t *v=r->im->visits+i;",
 "E3-a: count each written site once and evaluate each reached position separately; E3-c: a run-wide visit.","an analysis inside an operand that stands in both positions of a primitive gets visit 1 twice","missed",
 doc("w",[("d","p","n0",{"n0":["prim","add",["n1","n1"]],"n1":["let","n2","n5"],"n2":["case_of","n3","option",[],"n4"],"n3":V("d.p"),"n4":L("v1"),"n5":L("v1")})],pool("v1"),"v1"))
f("C05",c,R+"a1_order.h","size_t p=bits(2*(a+b+2));","size_t p=bits(2*(a+b)+2);",
 "E3-b: p=bits(2(a+b+2)).","compare is priced with a smaller p at some widths","seen",
 doc("w",[("d","p","n0",{"n0":["prim","compare",["n1","n1"]],"n1":V("d.p")})],pool("v1"),"v1"))
f("C06",c,M+"choices.py",'key=lambda pair: pair[0].encode("utf-8"))','key=lambda pair: pair[0].lower())',
 "E3-a: Resolve option, order, truth, then unique declarations in UTF-8 byte order.","choices are sorted without regard to upper case, so a name of the pool may not be found","missed",
 doc("w",[("d","p","n0",{"n0":["tuple",["n1","n2"]],"n1":V("d.p"),"n2":L("y")})],pool("v1",x=["case","a",2,1,"v1"],y=["case","B",3,1,"v1"]),"x",decl=[("a",2),("B",3)]))
f("C07",c,M+"choices.py","sum(j < count for j in met) < count","len(met) < count",
 "E3-d: count one incomplete coverage ground when the distinct valid numbers do not cover the choice.","a branch number out of range helps to cover the choice","seen",
 doc("w",[("d","p","n0",{"n0":["case_of","n1","option",[[0,"n2"],[5,"n3"]],None],"n1":V("d.p"),"n2":L("v1"),"n3":L("v1")})],pool("v1"),"v1"))
f("C08",c,R+"a1_analysis.h",'P("\\"activation\\":"); N(q->number); P(",\\"available\\":");','P("\\"activation\\":"); N(f->number); P(",\\"available\\":");',
 "Contract 92: pair the open structural records by site, activation and visit.","a cut inside a callee writes the callee's activation in the cut line of the caller's analysis","seen",
 doc("w",[("d","p","n0",{"n0":["case_of","n1","option",[],"n3"],"n1":["call","f",["n2"]],"n2":V("d.p"),"n3":L("v1")}),("f","p","m0",{"m0":V("f.p")})],pool("v1"),"v1",W=3))
rec=lambda body:doc("w",[("d","p","n0",{"n0":["call","f",["n1"]],"n1":V("d.p")}),("f","p","m0",{"m0":["case_of","m1","a",[[1,"m2"]],"m9"],"m1":V("f.p"),"m9":L("v1"),**body})],pool("v1",x0=["case","a",2,0,"v1"],x1=["case","a",2,1,"x0"],x2=["case","a",2,1,"x1"]),"x2",decl=[("a",2)])
f("C09",c,R+"a1_runtime.c","t->visit=f->origin.visit;","t->visit=r->im->visits[f->origin.site];",
 "Contract 68: the moved result ticket takes the frame creator's caller-site Commit as its witness (a visit counts reaches of one site across the run).","the value of a call that called itself again carries the visit of the last inner call","seen",
 rec({"m2":["prim","add",["m3","m5"]],"m3":["call","f",["m4"]],"m4":V("f.m0.b0"),"m5":L("v1")}))
f("C10",c,R+"a1_analysis.h",'P("},\\"analysis_visit\\":"); N(t->visit);','P("},\\"analysis_visit\\":"); N(r->im->visits[site]);',
 "E3-c: Enter analysis once per reach with a run-wide checked visit; the binding keeps the visit of its own selection.","a branch variable read after a deeper activation has entered the same analysis shows the later visit","missed",
 rec({"m2":["let","m3","m5"],"m3":["call","f",["m4"]],"m4":V("f.m0.b0"),"m5":V("f.m0.b0")}))
src=open('../ref-decided-src/program.ml').read()
def between(a,b):
    i=src.index(a); assert src.count(a)==1,(a,src.count(a)); j=src.index(b,i)+len(b); return src[i:j]
def setf(id,old,new):
    x=[y for y in F if y["id"]==id][0]; x["old"]=old; x["new"]=new
o=between("bindings = List.map (fun (binder, reference, e, _) -> binder, Selected (reference, e)) bound;","pending_construction = env.pending_construction }")
setf("F06",o,o.replace("env.pending_construction }","[] }"))
i=src.index("Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0"); setf("F08","Nat.compare (Nat.of_int width) (Nat.bits (Nat.of_int arity)) > 0","width > 62")
i=src.index("(match otherwise with None -> [] | Some body -> supplying body)"); setf("F10","(match otherwise with None -> [] | Some body -> supplying body)","[]")
setf("F18","if d < 0 then begin r.(i) <- d + base; borrow := 1 end","if d < 0 then begin r.(i) <- d + base; borrow := if x.(i) < limb y i then 1 else 0 end")
import os
S=os.path.abspath('..')
for x in F:
    base=S+('/ref-decided-src/' if x["side"]==e else '/repo-decided/')+x["file"]
    t=open(base,newline='').read(); n=t.count(x["old"])
    if n!=1: print(x["id"],"count",n)
if __name__=="__main__":
    with open('faults.jsonl','w') as h:
        for x in F:
            wf='witness/%s.json'%x["id"]; x["witness"]["start"]=x["id"]; os.makedirs('witness',exist_ok=True)
            open(wf,'wb').write(dump(x["witness"])+b"\n")
            y=dict(x); y["witness"]=wf; h.write(json.dumps(y,ensure_ascii=False)+"\n")
    print(len(F))
