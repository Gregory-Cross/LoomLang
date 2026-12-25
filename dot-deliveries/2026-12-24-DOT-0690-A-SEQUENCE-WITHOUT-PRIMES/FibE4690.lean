import Concrete690
import Shelf4.Meaning
namespace FibE4690
open LoomE4 CoverFib690
set_option maxHeartbeats 20000000
set_option maxRecDepth 100000

def yes : Value := .case truth 1 .empty
def no : Value := .case truth 0 .empty
def limit : Nat:=109441
def at_ (s:String):Site:=⟨"main",s⟩
def nat (s:String)(n:Nat):Expr:=.lit (at_ s) (.nat n)
def read (s:String)(n:Nat):Expr:=.loc (at_ s) n
def rowRest (a b:Nat)(r:CoverFib690.Row):Nat:=
  (a*(advance 1 0 r.r).1+b*(advance 0 1 r.r).1)%r.p

def remExpr (r:CoverFib690.Row)(i:Nat)(s:String):Expr:=
  .get (at_ (s++"rem"))
    (.prim (at_ (s++"div")) .divmod
      (.prim (at_ (s++"sum")) .add
        (.prim (at_ (s++"ma")) .mul (read (s++"a") i) (nat (s++"ca") (advance 1 0 r.r).1))
        (.prim (at_ (s++"mb")) .mul (read (s++"b") (i+1)) (nat (s++"cb") (advance 0 1 r.r).1)))
      (nat (s++"p") r.p))
    (nat (s++"one") 1)

def guardRows : List CoverFib690.Row→Nat→Nat→Expr
 | [],_,n=>.lit (at_ ("yes"++toString n)) yes
 | r::rs,i,n=>
   let s:="r"++toString n++"_"
   .caseOf (at_ (s++"guard")) (.prim (at_ (s++"cmp")) .compare (remExpr r i s) (nat (s++"zero") 0))
     order [(1,guardRows rs (i+1) (n+1))] (some (.lit (at_ (s++"no")) no))

def boundExprFor (rs:List CoverFib690.Row) : Expr:=
 .caseOf (at_ "boundA") (.prim (at_ "cmpA") .compare (read "checkA" 0) (nat "limitA" limit))
   order [(2,
      .caseOf (at_ "boundB") (.prim (at_ "cmpB") .compare (read "checkB" 2) (nat "limitB" limit))
       order [(2,guardRows rs 2 0)] (some (.lit (at_ "noB") no)))]
   (some (.lit (at_ "noA") no))

def boundExpr : Expr:=boundExprFor rows

def body : Expr :=
 .letIn (at_ "b") (.get (at_ "readB") (read "inputB" 0) (nat "indexB" 1))
  (.letIn (at_ "a") (.get (at_ "readA") (read "inputA" 1) (nat "indexA" 0)) boundExpr)

def program : Program:=⟨[],[⟨"main",1,.plain body⟩],0⟩
def input (a b:Nat):Value:=.tuple [.nat a,.nat b]
def rowOK (a b:Nat)(r:CoverFib690.Row):Bool:=rowRest a b r==0

theorem rem_eval (call:Nat→List Value→Option Value)(a b:Nat)(r:CoverFib690.Row)(pad tail:List Value)(s:String):
 ev call (pad++[.nat a,.nat b]++tail) (remExpr r pad.length s)=some (.nat (rowRest a b r)):=by
 have h1:(pad++[Value.nat a,Value.nat b]++tail)[pad.length]?=some (.nat a):=by
   rw [List.append_assoc,List.getElem?_append_right (by omega)]
   simp
 have h2:(pad++[Value.nat a,Value.nat b]++tail)[pad.length+1]?=some (.nat b):=by
   rw [List.append_assoc,List.getElem?_append_right (by omega)]
   simp
 simp only [remExpr,read,nat,ev,h1,h2,Option.bind_some,primEvent,divmod_right,getEvent,rowRest]
 rfl

theorem rows_eval (call:Nat→List Value→Option Value)(a b:Nat)(rs:List CoverFib690.Row)(pad tail:List Value)(n:Nat):
 ev call (pad++[.nat a,.nat b]++tail) (guardRows rs pad.length n)=
   some (if rs.all (rowOK a b) then yes else no):=by
 induction rs generalizing pad n with
 | nil=>rfl
 | cons r rs ih=>
   rw [guardRows]
   simp only [ev,rem_eval,nat,Option.bind_some,primEvent,orderOf,order,Value.empty,evArms,evElse,rowOK,List.all_cons]
   by_cases h:rowRest a b r=0
   · have hlt:¬rowRest a b r<0:=Nat.not_lt_zero _
     simp only [h,hlt,ite_true,ite_false,Nat.lt_irrefl,beq_self_eq_true,Bool.true_and]
     simpa [Value.empty] using ih (Value.empty::pad) (n+1)
   · have hlt:¬rowRest a b r<0:=Nat.not_lt_zero _
     simp [h,hlt,yes,no]

theorem bound_eval_nat_for (call:Nat→List Value→Option Value)(a b:Nat)(rs:List CoverFib690.Row)(tail:List Value):
 ev call (.nat a::.nat b::tail) (boundExprFor rs)=
 some (if limit<a ∧ limit<b ∧ rs.all (rowOK a b)=true then yes else no):=by
 by_cases ha:limit<a
 · have hna:¬a<limit:=by omega
   have hea:a≠limit:=by omega
   by_cases hb:limit<b
   · have hnb:¬b<limit:=by omega
     have heb:b≠limit:=by omega
     simp only [boundExprFor,read,nat,ev,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,primEvent,orderOf,order,Value.empty,evArms,evElse,hna,hea,hnb,heb,ite_false,ite_true,ha,hb,true_and]
     exact rows_eval call a b rs [Value.tuple [],Value.tuple []] tail 0
   · by_cases he:b=limit
     · subst b; simp [boundExprFor,read,nat,ev,primEvent,orderOf,order,evArms,evElse,hna,hea,ha,Value.empty]
     · have hblt:b<limit:=by omega
       simp [boundExprFor,read,nat,ev,primEvent,orderOf,order,evArms,evElse,hna,hea,ha,hb,he,hblt,Value.empty]
 · by_cases he:a=limit
   · subst a; simp [boundExprFor,read,nat,ev,primEvent,orderOf,order,evArms,evElse,Value.empty]
   · have halt:a<limit:=by omega
     simp [boundExprFor,read,nat,ev,primEvent,orderOf,order,evArms,evElse,ha,he,halt,Value.empty]

theorem bound_eval_nat (call:Nat→List Value→Option Value)(a b:Nat)(tail:List Value):
 ev call (.nat a::.nat b::tail) boundExpr=
 some (if limit<a ∧ limit<b ∧ rows.all (rowOK a b)=true then yes else no):=
 bound_eval_nat_for call a b rows tail

theorem row_dvd_of_rowOK {a b:Nat}{r:CoverFib690.Row}(h:rowOK a b r=true):r.p∣term a b r.r:=by
 apply Nat.dvd_of_mod_eq_zero
 unfold term
 rw [(adv_linear a b r.r).1]
 exact beq_iff_eq.mp h

theorem fixed_rows_accepted {a b:Nat}(ha:limit<a)(hb:limit<b)(hr:rows.all (rowOK a b)=true):
 Accepted a b M rows:=by
 obtain ⟨hM,hrows,hcov⟩:=tableCheck_sound concrete_checked
 have hm:rows.all (fun r=>decide (r.p≤limit))=true:=by decide +kernel
 refine ⟨hM,?_,hcov⟩
 intro r h
 obtain ⟨hp,_,_,hs,hrlt,hsM,_,hstep⟩:=hrows r h
 have hpmax: r.p≤limit:=of_decide_eq_true (List.all_eq_true.mp hm r h)
 exact ⟨hp,by omega,by omega,hs,hrlt,hsM,row_dvd_of_rowOK (List.all_eq_true.mp hr r h),hstep⟩

theorem good_typed_value (a b:Nat):
 program.value 0 [input a b]=some (if limit<a ∧ limit<b ∧ rows.all (rowOK a b)=true then yes else no):=by
 rw [value_plain (e:=body) rfl rfl]
 simp only [body,input,read,nat,ev,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.bind_some,getEvent]
 exact bound_eval_nat _ a b _

theorem yes_typed_no_prime {a b:Nat}
 (h:program.value 0 [input a b]=some yes)(n:Nat):¬PrimeNat (term a b n):=by
 rw [good_typed_value] at h
 by_cases hh:limit<a ∧ limit<b ∧ rows.all (rowOK a b)=true
 · exact accepted_no_prime (fixed_rows_accepted hh.1 hh.2.1 hh.2.2) n
 · rw [if_neg hh] at h
   simp [yes,no] at h

theorem right_returns:∃ p, Returns program (input CoverFib690.a CoverFib690.b) yes p:=by
 apply returns_of_value
 change program.value 0 [_]=some _
 rw [good_typed_value]
 have hc:limit<CoverFib690.a ∧ limit<CoverFib690.b ∧ rows.all (rowOK CoverFib690.a CoverFib690.b)=true:=by decide +kernel
 rw [ite_eq_left hc]

theorem wrong_returns:∃ p, Returns program (input (CoverFib690.a+1) CoverFib690.b) no p:=by
 apply returns_of_value
 change program.value 0 [_]=some _
 rw [good_typed_value]
 have hc:¬(limit<CoverFib690.a+1 ∧ limit<CoverFib690.b ∧ rows.all (rowOK (CoverFib690.a+1) CoverFib690.b)=true):=by decide +kernel
 rw [ite_eq_right hc]

#print axioms yes_typed_no_prime
#print axioms right_returns
#print axioms wrong_returns
end FibE4690
