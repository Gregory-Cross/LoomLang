import Word646
import Vec646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

def wordOwn (B m:Nat):Pair:=sumB 26 u+qB B+sumB 2 (aB B)+gB B+eqBill B+colBill B m
def wordBill (B m r:Nat):Pair:=Common650.splitBill r (wordOwn B m) (term13 B)
def WordOut (v:Value)(bound:Nat):Prop:=v=noV ∨ ∃ z:Nat,z≤bound ∧ v=.nat z

theorem wordScan_call (G:List (List Nat))(coef wd:List Nat){B m n i a:Nat}
 (hG:G.length=m)(hRows:∀ xs∈G,xs.length=n ∧ ∀ x∈xs,x<2)
 (hc:coef.length=m)(hBits:∀ x∈coef,x<2)(hw:wd.length=n)(hwBits:∀ x∈wd,x<2)
 (hi:i≤n)(ha:bits (a+(n-i))≤B)(hm:bits m≤B)(hn:bits n≤B)(hB:1≤B):
 ∃ v,WordOut v (a+(n-i)) ∧ BCall program 12 [cRowsV G,rowV coef,rowV wd,.nat m,.nat n,.nat i,.nat a] v (wordBill B m (n-i)) :=by
 induction hd:n-i generalizing i a with
 | zero=>
   have he:i=n:=by omega
   subst i
   refine ⟨.nat a,Or.inr ⟨a,by omega,rfl⟩,wordScanDef,wordScanBody,_,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   unfold wordScanBody
   have cmp:BExpr program [cRowsV G,rowV coef,rowV wd,.nat m,.nat n,.nat n,.nat a]
     (.prim ⟨"wordScan","s1"⟩ .compare (.loc ⟨"wordScan","s2"⟩ 5) (.loc ⟨"wordScan","s3"⟩ 4))
     (orderOf n n) (u+u+qB B):=ccmp rfl rfl hn hn
   refine BExpr.weaken (b:=u+u+qB B+u) ?_ ?_
   · apply BExpr.caseOf cmp (env':=[.empty,cRowsV G,rowV coef,rowV wd,.nat m,.nat n,.nat n,.nat a]) (e':=.loc ⟨"wordScan","s31"⟩ 7)
     · simp [orderOf,analyse,findArm,order,Value.empty]
     · exact loc_bound rfl
   · simp [wordBill,wordOwn,colBill,colOwn,Common650.splitBill,Common650.scale,term13,eqBill,xorBill,cmpBill,sumB,u,qB,aB,gB,Pair.le_def];omega
 | succ k ih=>
   have hil:i<n:=by omega
   have hiW:i<wd.length:=by omega
   have hk:n-(i+1)=k:=by omega
   have hwi:bits i≤B:=Nat.le_trans (bits_mono hi) hn
   have hwi':bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤n)) hn
   have hb:atN wd i<2:=by rw [atN,List.getElem?_eq_getElem hiW];exact hwBits _ (List.getElem_mem hiW)
   have hwb:bits (atN wd i)≤B:=Nat.le_trans (bits_mono (by omega : atN wd i≤1)) hB
   obtain ⟨v,hv,colH⟩:=colParity_call G coef (j:=i) (i:=0) (a:=0) hG hRows hc hBits hil (Nat.zero_le _) (by decide) hm hn hB
   simp only [Nat.sub_zero] at colH
   have hwv:bits v≤B:=Nat.le_trans (bits_mono (by omega : v≤1)) hB
   let e0:List Value:=[cRowsV G,rowV coef,rowV wd,.nat m,.nat n,.nat i,.nat a]
   let e1:List Value:=.empty::e0
   let e2:List Value:=.nat (atN wd i)::e1
   let e3:List Value:=.empty::e2
   have cmp:BExpr program e0
     (.prim ⟨"wordScan","s1"⟩ .compare (.loc ⟨"wordScan","s2"⟩ 5) (.loc ⟨"wordScan","s3"⟩ 4))
     (orderOf i n) (u+u+qB B):=ccmp rfl rfl hwi hn
   have getW:BExpr program e1 (.get ⟨"wordScan","s5"⟩ (.loc ⟨"wordScan","s6"⟩ 3) (.loc ⟨"wordScan","s7"⟩ 6))
     (.nat (atN wd i)) (u+u+gB B):=cget rfl rfl hiW hwi
   have cols:BExpr program e2
     (.call ⟨"wordScan","s11"⟩ 11 [.loc ⟨"wordScan","s12"⟩ 2,.loc ⟨"wordScan","s13"⟩ 3,.loc ⟨"wordScan","s14"⟩ 5,.loc ⟨"wordScan","s15"⟩ 7,.lit ⟨"wordScan","s16"⟩ (.nat 0),.lit ⟨"wordScan","s17"⟩ (.nat 0)])
     (.nat v) (u+(u+(u+(u+(u+(u+⟨0,0⟩)))))+u+colBill B m):=
     BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons lit_bound (BArgs.cons lit_bound (BArgs.nil _ _))))))) (leR _) colH
   have eqH:BExpr program e2
     (.call ⟨"wordScan","s9"⟩ 0 [.loc ⟨"wordScan","s10"⟩ 0,.call ⟨"wordScan","s11"⟩ 11 [.loc ⟨"wordScan","s12"⟩ 2,.loc ⟨"wordScan","s13"⟩ 3,.loc ⟨"wordScan","s14"⟩ 5,.loc ⟨"wordScan","s15"⟩ 7,.lit ⟨"wordScan","s16"⟩ (.nat 0),.lit ⟨"wordScan","s17"⟩ (.nat 0)]])
     (.case truth (if atN wd i=v then 1 else 0) .empty)
     (u+((u+(u+(u+(u+(u+(u+⟨0,0⟩)))))+u+colBill B m)+⟨0,0⟩)+u+eqBill B):=
     BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons cols (BArgs.nil _ _))) (leR _) (eq_call hwb hwv)
   have hNext:bits (a+atN wd i+(n-(i+1)))≤B:=Nat.le_trans (bits_mono (by omega)) ha
   have hwa:bits a≤B:=Nat.le_trans (bits_mono (by omega)) ha
   have hwa':bits (a+atN wd i)≤B:=Nat.le_trans (bits_mono (by omega)) ha
   have recurseOrNo:∃ out,WordOut out (a+(n-i)) ∧ BExpr program e2
     (.caseOf ⟨"wordScan","s8"⟩
       (.call ⟨"wordScan","s9"⟩ 0 [.loc ⟨"wordScan","s10"⟩ 0,.call ⟨"wordScan","s11"⟩ 11 [.loc ⟨"wordScan","s12"⟩ 2,.loc ⟨"wordScan","s13"⟩ 3,.loc ⟨"wordScan","s14"⟩ 5,.loc ⟨"wordScan","s15"⟩ 7,.lit ⟨"wordScan","s16"⟩ (.nat 0),.lit ⟨"wordScan","s17"⟩ (.nat 0)]])
       ⟨"truth",2⟩ [(0,.lit ⟨"wordScan","s18"⟩ noV),(1,.call ⟨"wordScan","s19"⟩ 12 [.loc ⟨"wordScan","s20"⟩ 3,.loc ⟨"wordScan","s21"⟩ 4,.loc ⟨"wordScan","s22"⟩ 5,.loc ⟨"wordScan","s23"⟩ 6,.loc ⟨"wordScan","s24"⟩ 7,.prim ⟨"wordScan","s25"⟩ .add (.loc ⟨"wordScan","s26"⟩ 8) (.lit ⟨"wordScan","s27"⟩ (.nat 1)),.prim ⟨"wordScan","s28"⟩ .add (.loc ⟨"wordScan","s29"⟩ 9) (.loc ⟨"wordScan","s30"⟩ 1)])] none)
       out (sumB 21 u+sumB 2 (aB B)+eqBill B+colBill B m+wordBill B m k):=by
     by_cases he:atN wd i=v
     · rw [if_pos he] at eqH
       obtain ⟨out,hout,recH⟩:=ih (i:=i+1) (a:=a+atN wd i) (by omega) hNext hk
       refine ⟨out,?_,?_⟩
       · rcases hout with hn|⟨z,hz,hval⟩
         · exact Or.inl hn
         · exact Or.inr ⟨z,by omega,hval⟩
       have addI:BExpr program e3 (.prim ⟨"wordScan","s25"⟩ .add (.loc ⟨"wordScan","s26"⟩ 8) (.lit ⟨"wordScan","s27"⟩ (.nat 1))) (.nat (i+1)) (u+u+aB B):=cplus rfl hwi hB hwi'
       have addA:BExpr program e3 (.prim ⟨"wordScan","s28"⟩ .add (.loc ⟨"wordScan","s29"⟩ 9) (.loc ⟨"wordScan","s30"⟩ 1)) (.nat (a+atN wd i)) (u+u+aB B):=
         BExpr.prim (s:=⟨"wordScan","s28"⟩) (op:=.add) (loc_bound (v:=.nat a) rfl) (loc_bound (v:=.nat (atN wd i)) rfl) (add_bound hwa hwb hwa')
       refine BExpr.weaken (b:=(u+((u+(u+(u+(u+(u+(u+⟨0,0⟩)))))+u+colBill B m)+⟨0,0⟩)+u+eqBill B)+(u+(u+(u+(u+(u+((u+u+aB B)+((u+u+aB B)+⟨0,0⟩))))))+u+wordBill B m k)) ?_ ?_
       · apply BExpr.caseOf eqH (env':=e3)
         · simp [analyse,findArm,truth,Value.empty,e3] <;> rfl
         · exact BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons addI (BArgs.cons addA (BArgs.nil _ _)))))))) (leR _) recH
       · simp [sumB,u,Pair.le_def];omega
     · rw [if_neg he] at eqH
       refine ⟨noV,Or.inl rfl,?_⟩
       refine BExpr.weaken (b:=(u+((u+(u+(u+(u+(u+(u+⟨0,0⟩)))))+u+colBill B m)+⟨0,0⟩)+u+eqBill B)+u) ?_ ?_
       · apply BExpr.caseOf eqH (env':=e3) (e':=.lit ⟨"wordScan","s18"⟩ noV)
         · simp [analyse,findArm,truth,Value.empty,e3] <;> rfl
         · exact lit_bound
       · simp [sumB,u,Pair.le_def];omega
   obtain ⟨out,hout,hbody⟩:=recurseOrNo
   refine ⟨out,by simpa [hd] using hout,wordScanDef,wordScanBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
   unfold wordScanBody
   refine BExpr.weaken (b:=(u+u+qB B)+((u+u+gB B)+(sumB 21 u+sumB 2 (aB B)+eqBill B+colBill B m+wordBill B m k))) ?_ ?_
   · apply BExpr.caseOf cmp (env':=e1)
     · simp [analyse,findArm,order,orderOf,Value.empty,hil,e1] <;> rfl
     · exact BExpr.letIn getW hbody
   · simp [wordBill,wordOwn,colBill,colOwn,Common650.splitBill,Common650.scale,term13,eqBill,xorBill,cmpBill,sumB,u,qB,aB,gB,Pair.le_def,Nat.add_mul];omega
#print axioms wordScan_call
end LoomE3.Code646
