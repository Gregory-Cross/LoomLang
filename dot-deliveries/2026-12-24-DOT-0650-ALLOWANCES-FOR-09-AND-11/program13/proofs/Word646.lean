import Tariff646
import Bit646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

def cRowsV (G:List (List Nat)):Value:=.tuple (G.map rowV)
def atR (G:List (List Nat))(i:Nat):List Nat:=(G[i]?).getD []
def colOwn (B:Nat):Pair:=sumB 21 u+qB B+aB B+sumB 3 (gB B)+eqBill B+xorBill B
def colBill (B r:Nat):Pair:=Common650.splitBill r (colOwn B) (term13 B)
def noV := Value.case truth 0 .empty

theorem cget {env:List Value}{s l r:Site}{xs:List Nat}{i B L R:Nat}
 (hl:env[L]?=some (rowV xs))(hr:env[R]?=some (.nat i))(hi:i<xs.length)(hb:bits i≤B):
 BExpr program env (.get s (.loc l L) (.loc r R)) (.nat (atN xs i)) (u+u+gB B):=by
 have h:=BExpr.get (P:=program) (s:=s) (loc_bound (s:=l) hl) (loc_bound (s:=r) hr) (get_bound hb (by simp [rowV]; exact hi))
 rw [get_row xs i hi] at h
 exact h

theorem cgetR {env:List Value}{s l r:Site}{G:List (List Nat)}{i B L R:Nat}
 (hl:env[L]?=some (cRowsV G))(hr:env[R]?=some (.nat i))(hi:i<G.length)(hb:bits i≤B):
 BExpr program env (.get s (.loc l L) (.loc r R)) (rowV (atR G i)) (u+u+gB B):=by
 have h:=BExpr.get (P:=program) (s:=s) (loc_bound (s:=l) hl) (loc_bound (s:=r) hr) (get_bound hb (by simp [cRowsV]; exact hi))
 have he:getEvent (cRowsV G) (.nat i)=(.known .getInside (2+bits i) 0,rowV (atR G i)):=by
  simp [cRowsV,getEvent,atR,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(G.map rowV).length by simp;exact hi)]
 rw [he] at h
 exact h

theorem ccmp {env:List Value}{s l r:Site}{x y B L R:Nat}
 (hl:env[L]?=some (.nat x))(hr:env[R]?=some (.nat y))(hx:bits x≤B)(hy:bits y≤B):
 BExpr program env (.prim s .compare (.loc l L) (.loc r R)) (orderOf x y) (u+u+qB B):=
 BExpr.prim (s:=s) (op:=.compare) (loc_bound hl) (loc_bound hr) (cmpQ_bound hx hy)

theorem cplus {env:List Value}{s l r:Site}{x B L:Nat}
 (hl:env[L]?=some (.nat x))(hx:bits x≤B)(hB:1≤B)(hy:bits (x+1)≤B):
 BExpr program env (.prim s .add (.loc l L) (.lit r (.nat 1))) (.nat (x+1)) (u+u+aB B):=
 BExpr.prim (s:=s) (op:=.add) (loc_bound hl) lit_bound (add_bound hx hB hy)

theorem colParity_call (G:List (List Nat))(coef:List Nat){B m n j i a:Nat}
 (hG:G.length=m)(hRows:∀ xs∈G,xs.length=n ∧ ∀ x∈xs,x<2)
 (hc:coef.length=m)(hBits:∀ x∈coef,x<2)(hj:j<n)(hi:i≤m)(ha:a<2)
 (hm:bits m≤B)(hn:bits n≤B)(hB:1≤B):
 ∃ v:Nat,v<2 ∧ BCall program 11 [cRowsV G,rowV coef,.nat m,.nat j,.nat i,.nat a] (.nat v) (colBill B (m-i)) := by
 induction hd:m-i generalizing i a with
 | zero=>
   have he:i=m:=by omega
   subst i
   refine ⟨a,ha,colParityDef,colParityBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   unfold colParityBody
   have cmp:BExpr program [cRowsV G,rowV coef,.nat m,.nat j,.nat m,.nat a]
     (.prim ⟨"colParity","s1"⟩ .compare (.loc ⟨"colParity","s2"⟩ 4) (.loc ⟨"colParity","s3"⟩ 2))
     (orderOf m m) (u+u+qB B):=ccmp rfl rfl hm hm
   refine BExpr.weaken (b:=u+u+qB B+u) ?_ ?_
   · apply BExpr.caseOf cmp (env':=[.empty,cRowsV G,rowV coef,.nat m,.nat j,.nat m,.nat a]) (e':=.loc ⟨"colParity","s26"⟩ 6)
     · simp [orderOf,analyse,findArm,order,Value.empty]
     · exact loc_bound rfl
   · simp [colBill,colOwn,Common650.splitBill,Common650.scale,term13,eqBill,xorBill,cmpBill,sumB,u,qB,aB,gB,Pair.le_def];omega
 | succ k ih=>
   have hil:i<m:=by omega
   have hiG:i<G.length:=by omega
   have hiC:i<coef.length:=by omega
   have hki:m-(i+1)=k:=by omega
   have hwi:bits i≤B:=Nat.le_trans (bits_mono hi) hm
   have hwi':bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤m)) hm
   have hwj:bits j≤B:=Nat.le_trans (bits_mono (by omega : j≤n)) hn
   have hb:atN coef i<2:=by rw [atN,List.getElem?_eq_getElem hiC];exact hBits _ (List.getElem_mem hiC)
   have hwc:bits (atN coef i)≤B:=Nat.le_trans (bits_mono (by omega : atN coef i≤1)) hB
   have hRow:atR G i∈G:=by rw [atR,List.getElem?_eq_getElem hiG];exact List.getElem_mem hiG
   have hRowLen:(atR G i).length=n:=(hRows _ hRow).1
   have hjR:j<(atR G i).length:=by omega
   have hbR:atN (atR G i) j<2:=by rw [atN,List.getElem?_eq_getElem hjR];exact (hRows _ hRow).2 _ (List.getElem_mem hjR)
   let a' := if atN coef i=1 then (a+atN (atR G i) j)%2 else a
   have ha':a'<2:=by dsimp [a'];split <;> omega
   obtain ⟨v,hv,recH⟩:=ih (i:=i+1) (a:=a') (by omega) ha' hki
   let e0:List Value:=[cRowsV G,rowV coef,.nat m,.nat j,.nat i,.nat a]
   let e1:List Value:=.empty::e0
   let e2:List Value:=.empty::e1
   have cmp:BExpr program e0
     (.prim ⟨"colParity","s1"⟩ .compare (.loc ⟨"colParity","s2"⟩ 4) (.loc ⟨"colParity","s3"⟩ 2))
     (orderOf i m) (u+u+qB B):=ccmp rfl rfl hwi hm
   have getC:BExpr program e1 (.get ⟨"colParity","s14"⟩ (.loc ⟨"colParity","s15"⟩ 2) (.loc ⟨"colParity","s16"⟩ 5)) (.nat (atN coef i)) (u+u+gB B):=cget rfl rfl hiC hwi
   have eqC:BExpr program e1
     (.call ⟨"colParity","s13"⟩ 0 [(.get ⟨"colParity","s14"⟩ (.loc ⟨"colParity","s15"⟩ 2) (.loc ⟨"colParity","s16"⟩ 5)),.lit ⟨"colParity","s17"⟩ (.nat 1)])
     (.case truth (if atN coef i=1 then 1 else 0) .empty) (u+u+gB B+(u+⟨0,0⟩)+u+eqBill B):=
     BExpr.call (BArgs.cons getC (BArgs.cons lit_bound (BArgs.nil _ _))) (leR _) (eq_call hwc hB)
   let avB:Pair:=sumB 10 u+sumB 3 (gB B)+eqBill B+xorBill B
   have arm:BExpr program e1
     (.caseOf ⟨"colParity","s12"⟩
       (.call ⟨"colParity","s13"⟩ 0 [(.get ⟨"colParity","s14"⟩ (.loc ⟨"colParity","s15"⟩ 2) (.loc ⟨"colParity","s16"⟩ 5)),.lit ⟨"colParity","s17"⟩ (.nat 1)])
       ⟨"truth",2⟩ [(0,.loc ⟨"colParity","s18"⟩ 7),(1,.call ⟨"colParity","s19"⟩ 3 [.loc ⟨"colParity","s20"⟩ 7,.get ⟨"colParity","s21"⟩ (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6)) (.loc ⟨"colParity","s25"⟩ 5)])] none)
     (.nat a') avB:=by
     by_cases he:atN coef i=1
     · rw [if_pos he] at eqC
       simp only [a',he,ite_true]
       have gr:BExpr program e2 (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6)) (rowV (atR G i)) (u+u+gB B):=cgetR rfl rfl hiG hwi
       have gq:(getEvent (rowV (atR G i)) (.nat j)).1.price≤gB B:=get_bound hwj (by simp [rowV];exact hjR)
       have gv:BExpr program e2
         (.get ⟨"colParity","s21"⟩ (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6)) (.loc ⟨"colParity","s25"⟩ 5))
         (.nat (atN (atR G i) j)) (u+u+gB B+u+gB B):=by
         have h:=BExpr.get (s:=⟨"colParity","s21"⟩) gr (loc_bound (s:=⟨"colParity","s25"⟩) (i:=5) rfl) gq
         rw [get_row _ _ hjR] at h
         exact h
       refine BExpr.weaken (b:=(u+u+gB B+(u+⟨0,0⟩)+u+eqBill B)+((u+((u+u+gB B+u+gB B)+⟨0,0⟩))+u+xorBill B)) ?_ ?_
       · apply BExpr.caseOf eqC (env':=e2) (e':=.call ⟨"colParity","s19"⟩ 3 [.loc ⟨"colParity","s20"⟩ 7,.get ⟨"colParity","s21"⟩ (.get ⟨"colParity","s22"⟩ (.loc ⟨"colParity","s23"⟩ 2) (.loc ⟨"colParity","s24"⟩ 6)) (.loc ⟨"colParity","s25"⟩ 5)])
         · simp [analyse,findArm,truth,Value.empty,e2]
         · exact BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons gv (BArgs.nil _ _))) (leR _) (xor_call ha hbR hB)
       · simp [avB,sumB,u,Pair.le_def];omega
     · rw [if_neg he] at eqC
       simp only [a',he,ite_false]
       refine BExpr.weaken (b:=(u+u+gB B+(u+⟨0,0⟩)+u+eqBill B)+u) ?_ ?_
       · apply BExpr.caseOf eqC (env':=e2) (e':=.loc ⟨"colParity","s18"⟩ 7)
         · simp [analyse,findArm,truth,Value.empty,e2]
         · exact loc_bound rfl
       · simp [avB,sumB,u,Pair.le_def];omega
   have stepH:BExpr program e1 (.prim ⟨"colParity","s9"⟩ .add (.loc ⟨"colParity","s10"⟩ 5) (.lit ⟨"colParity","s11"⟩ (.nat 1))) (.nat (i+1)) (u+u+aB B):=cplus rfl hwi hB hwi'
   refine ⟨v,hv,colParityDef,colParityBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   unfold colParityBody
   refine BExpr.weaken (b:=(u+u+qB B)+(u+(u+(u+(u+((u+u+aB B)+(avB+⟨0,0⟩)))))+u+colBill B k)) ?_ ?_
   · apply BExpr.caseOf cmp (env':=e1)
       (e':=.call ⟨"colParity","s4"⟩ 11 [.loc ⟨"colParity","s5"⟩ 1,.loc ⟨"colParity","s6"⟩ 2,.loc ⟨"colParity","s7"⟩ 3,.loc ⟨"colParity","s8"⟩ 4,.prim ⟨"colParity","s9"⟩ .add (.loc ⟨"colParity","s10"⟩ 5) (.lit ⟨"colParity","s11"⟩ (.nat 1)), _])
     · simp [orderOf,analyse,findArm,order,Value.empty,hil,e1] <;> rfl
     · exact BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons stepH (BArgs.cons arm (BArgs.nil _ _))))))) (leR _) recH
   · simp [avB,colBill,colOwn,Common650.splitBill,Common650.scale,term13,eqBill,xorBill,cmpBill,sumB,u,qB,aB,gB,Pair.le_def,Nat.add_mul];omega
#print axioms colParity_call
end LoomE3.Code646
