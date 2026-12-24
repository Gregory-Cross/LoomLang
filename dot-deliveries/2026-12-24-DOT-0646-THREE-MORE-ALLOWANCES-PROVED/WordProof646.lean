import WordScan646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 50000000
set_option linter.unusedSimpArgs false

def wordProofBill (B m n:Nat):Pair:=sumB 24 u+sumB 2 (gB B)+lB B+eqBill B+vecBill B m+vecBill B n+wordBill B m n
theorem getConst {env:List Value}{s l r:Site}{vs:List Value}{j i B:Nat}{v:Value}
 (h:env[j]?=some (.tuple vs))(hv:vs[i]?=some v)(hi:bits i≤B):
 BExpr program env (.get s (.loc l j) (.lit r (.nat i))) v (u+u+gB B):=by
 have hidx:i<vs.length:=(List.getElem?_eq_some_iff.mp hv).1
 have hq:=get_bound hi hidx
 have hh:=BExpr.get (P:=program) (s:=s) (loc_bound (s:=l) h) (lit_bound (s:=r) (v:=.nat i)) hq
 simpa [getEvent,hv,u,unitBill] using hh

theorem wordProof_call (G:List (List Nat))(coef wd:List Nat){B m n:Nat}
 (hG:G.length=m)(hRows:∀ xs∈G,xs.length=n ∧ ∀ x∈xs,x<2)
 (hc:coef.length=m)(hBits:∀ x∈coef,x<2)(hw:wd.length=n)(hwBits:∀ x∈wd,x<2)
 (hm:bits m≤B)(hn:bits n≤B)(hB:2≤B):
 ∃ out,WordOut out n ∧ BCall program 13 [cRowsV G,.nat m,.nat n,.tuple [rowV coef,rowV wd]] out (wordProofBill B m n):=by
 have hB1:1≤B:=by omega
 have hB2:bits 2≤B:=hB
 let pair:=Value.tuple [rowV coef,rowV wd]
 let e0:List Value:=[cRowsV G,.nat m,.nat n,pair]
 let e1:List Value:=.empty::e0
 let e2:List Value:=rowV coef::e1
 let e3:List Value:=rowV wd::e2
 let e4:List Value:=.empty::e3
 let e5:List Value:=.empty::e4
 have lenH:BExpr program e0 (.len ⟨"wordProof","s2"⟩ (.loc ⟨"wordProof","s3"⟩ 3)) (.nat 2) (u+lB B):=by
   have hq:(lengthEvent pair).1.price≤lB B:=by simp [pair,lengthEvent,lB,Quote.price,Quote.known,Pair.le_def];omega
   exact BExpr.len (s:=⟨"wordProof","s2"⟩) (loc_bound rfl) hq
 have eqH:=eq_call hB2 hB2
 rw [ite_eq_left rfl] at eqH
 have hlenEq:BExpr program e0
   (.call ⟨"wordProof","s1"⟩ 0 [.len ⟨"wordProof","s2"⟩ (.loc ⟨"wordProof","s3"⟩ 3),.lit ⟨"wordProof","s4"⟩ (.nat 2)])
   (.case truth 1 .empty) (u+lB B+(u+⟨0,0⟩)+u+eqBill B):=
   BExpr.call (BArgs.cons lenH (BArgs.cons lit_bound (BArgs.nil _ _))) (leR _) eqH
 have getC:BExpr program e1 (.get ⟨"wordProof","s7"⟩ (.loc ⟨"wordProof","s8"⟩ 4) (.lit ⟨"wordProof","s9"⟩ (.nat 0))) (rowV coef) (u+u+gB B):=getConst rfl rfl hB1
 have getW:BExpr program e2 (.get ⟨"wordProof","s11"⟩ (.loc ⟨"wordProof","s12"⟩ 5) (.lit ⟨"wordProof","s13"⟩ (.nat 1))) (rowV wd) (u+u+gB B):=getConst rfl rfl hB1
 have vecC:BExpr program e3
   (.call ⟨"wordProof","s15"⟩ 6 [.loc ⟨"wordProof","s16"⟩ 1,.loc ⟨"wordProof","s17"⟩ 4])
   (.case truth 1 .empty) (u+(u+⟨0,0⟩)+u+vecBill B m):=
   BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))) (leR _) (vec_call coef hc hBits hm hB1)
 have vecW:BExpr program e4
   (.call ⟨"wordProof","s20"⟩ 6 [.loc ⟨"wordProof","s21"⟩ 1,.loc ⟨"wordProof","s22"⟩ 6])
   (.case truth 1 .empty) (u+(u+⟨0,0⟩)+u+vecBill B n):=
   BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))) (leR _) (vec_call wd hw hwBits hn hB1)
 obtain ⟨out,hout,hscan⟩:=wordScan_call G coef wd (i:=0) (a:=0) hG hRows hc hBits hw hwBits (Nat.zero_le _) (by simpa using hn) hm hn hB1
 simp only [Nat.sub_zero,Nat.zero_add] at hout hscan
 have scanH:BExpr program e5
    (.call ⟨"wordProof","s24"⟩ 12 [.loc ⟨"wordProof","s25"⟩ 5,.loc ⟨"wordProof","s26"⟩ 3,.loc ⟨"wordProof","s27"⟩ 2,.loc ⟨"wordProof","s28"⟩ 6,.loc ⟨"wordProof","s29"⟩ 7,.lit ⟨"wordProof","s30"⟩ (.nat 0),.lit ⟨"wordProof","s31"⟩ (.nat 0)])
    out (u+(u+(u+(u+(u+(u+(u+⟨0,0⟩))))))+u+wordBill B m n):=
    BExpr.call (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons lit_bound (BArgs.cons lit_bound (BArgs.nil _ _)))))))) (leR _) hscan
 refine ⟨out,hout,wordProofDef,wordProofBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
 unfold wordProofBody
 refine BExpr.weaken (b:=(u+lB B+(u+⟨0,0⟩)+u+eqBill B)+((u+u+gB B)+((u+u+gB B)+((u+(u+⟨0,0⟩)+u+vecBill B m)+((u+(u+⟨0,0⟩)+u+vecBill B n)+(u+(u+(u+(u+(u+(u+(u+⟨0,0⟩))))))+u+wordBill B m n)))))) ?_ ?_
 · apply BExpr.caseOf hlenEq (env':=e1)
   · simp [analyse,findArm,truth,Value.empty,e1] <;> rfl
   · apply BExpr.letIn getC
     apply BExpr.letIn getW
     apply BExpr.caseOf vecC (env':=e4)
     · simp [analyse,findArm,truth,Value.empty,e4] <;> rfl
     · apply BExpr.caseOf vecW (env':=e5)
       · simp [analyse,findArm,truth,Value.empty,e5] <;> rfl
       · exact scanH
 · simp [wordProofBill,sumB,u,Pair.le_def];omega
#print axioms wordProof_call
end LoomE3.Code646
