import Tariff646
import Bit646
namespace LoomE3.Code646
open Common646 ShelfCode
set_option maxRecDepth 30000
set_option maxHeartbeats 16000000
set_option linter.unusedSimpArgs false

def vecScanOwn (B:Nat):Pair:=sumB 14 u+qB B+aB B+gB B
def vecScanBill (B r:Nat):Pair:=sumB (r+1) (vecScanOwn B)+sumB r (eqBill B)
def vecBill (B n:Nat):Pair:=sumB 8 u+lB B+eqBill B+vecScanBill B n
def matrixScanOwn (B:Nat):Pair:=sumB 15 u+qB B+aB B+gB B
def matrixScanBill (B r n:Nat):Pair:=sumB (r+1) (matrixScanOwn B)+sumB r (vecBill B n)
def matrixBill (B m n:Nat):Pair:=sumB 9 u+lB B+eqBill B+matrixScanBill B m n
def rowsV (xs:List (List Nat)):Value:=.tuple (xs.map rowV)
abbrev yesV := Value.case truth 1 .empty

theorem vector_step_budget (B r:Nat):
    (u+u+qB B)+((u+u+gB B+(u+⟨0,0⟩)+u+eqBill B)+
      (u+(u+((u+u+aB B)+⟨0,0⟩))+u+vecScanBill B r))
    ≤ vecScanBill B (r+1) := by
  simp [vecScanBill,vecScanOwn,eqBill,cmpBill,sumB,u,Pair.le_def,Nat.add_mul]
  omega

theorem vector_base_budget (B:Nat):u+u+qB B+u≤vecScanBill B 0:=by
  simp [vecScanBill,vecScanOwn,eqBill,cmpBill,sumB,u,Pair.le_def]
  omega

theorem vec_scan_call {B n i:Nat}(xs:List Nat)(hl:xs.length=n)
    (hb:∀ x∈xs,x<2)(hi:i≤n)(hn:bits n≤B)(hB:1≤B):
    BCall program 5 [rowV xs,.nat n,.nat i] yesV (vecScanBill B (n-i)) := by
  induction hd:n-i generalizing i with
  | zero=>
    have he:i=n:=by omega
    subst i
    refine ⟨vecScanDef,vecScanBody,[rowV xs,.nat n,.nat n],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
    unfold vecScanBody
    have l:BExpr program [rowV xs,.nat n,.nat n] (.loc ⟨"vecScan","s2"⟩ 2) (.nat n) u:=loc_bound rfl
    have r:BExpr program [rowV xs,.nat n,.nat n] (.loc ⟨"vecScan","s3"⟩ 1) (.nat n) u:=loc_bound rfl
    have h:BExpr program [rowV xs,.nat n,.nat n]
      (.prim ⟨"vecScan","s1"⟩ .compare (.loc ⟨"vecScan","s2"⟩ 2) (.loc ⟨"vecScan","s3"⟩ 1))
      (orderOf n n) (u+u+qB B):=BExpr.prim (op:=.compare) (s:=⟨"vecScan","s1"⟩) l r (cmpQ_bound hn hn)
    apply BExpr.weaken _ (vector_base_budget B)
    apply BExpr.caseOf h (env':=[.empty,rowV xs,.nat n,.nat n])
      (e':=.lit ⟨"vecScan","s17"⟩ yesV)
    · simp [orderOf,analyse,findArm,order,truth,Value.empty]
    · exact lit_bound
  | succ k ih=>
    have hil:i<n:=by omega
    have hiL:i<xs.length:=by omega
    have hki:n-(i+1)=k:=by omega
    have hin:bits i≤B:=Nat.le_trans (bits_mono hi) hn
    have hin':bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤n)) hn
    have h1:bits 1≤B:=hB
    have hbit:atN xs i<2:=by
      rw [atN,List.getElem?_eq_getElem hiL]
      exact hb _ (List.getElem_mem hiL)
    have hbitW:bits (atN xs i)≤B:=Nat.le_trans (bits_mono (by omega : atN xs i≤1)) h1
    have hle:atN xs i≤1:=by omega
    have leH:=le_call hbitW h1
    rw [ite_eq_left hle] at leH
    have recH:=ih (i:=i+1) (by omega) hki
    let e0:List Value:=[rowV xs,.nat n,.nat i]
    let e1:List Value:=.empty::e0
    let e2:List Value:=.empty::e1
    have c0:BExpr program e0 (.loc ⟨"vecScan","s2"⟩ 2) (.nat i) u:=loc_bound rfl
    have c1:BExpr program e0 (.loc ⟨"vecScan","s3"⟩ 1) (.nat n) u:=loc_bound rfl
    have hCmp:BExpr program e0
      (.prim ⟨"vecScan","s1"⟩ .compare (.loc ⟨"vecScan","s2"⟩ 2) (.loc ⟨"vecScan","s3"⟩ 1))
      (orderOf i n) (u+u+qB B):=BExpr.prim (op:=.compare) (s:=⟨"vecScan","s1"⟩) c0 c1 (cmpQ_bound hin hn)
    have l0:BExpr program e1 (.loc ⟨"vecScan","s7"⟩ 1) (rowV xs) u:=loc_bound rfl
    have l1:BExpr program e1 (.loc ⟨"vecScan","s8"⟩ 3) (.nat i) u:=loc_bound rfl
    have hg:(getEvent (rowV xs) (.nat i)).1.price≤gB B:=get_bound hin (by simp;exact hiL)
    have getH:BExpr program e1
      (.get ⟨"vecScan","s6"⟩ (.loc ⟨"vecScan","s7"⟩ 1) (.loc ⟨"vecScan","s8"⟩ 3))
      (.nat (atN xs i)) (u+u+gB B):=by
      have h:=BExpr.get (s:=⟨"vecScan","s6"⟩) l0 l1 hg
      rw [get_row xs i hiL] at h
      exact h
    have argsLe:BArgs program e1
      [(.get ⟨"vecScan","s6"⟩ (.loc ⟨"vecScan","s7"⟩ 1) (.loc ⟨"vecScan","s8"⟩ 3)),.lit ⟨"vecScan","s9"⟩ (.nat 1)]
      [.nat (atN xs i),.nat 1] (u+u+gB B+(u+⟨0,0⟩)):=
      BArgs.cons getH (BArgs.cons lit_bound (BArgs.nil _ _))
    have callLe:BExpr program e1
      (.call ⟨"vecScan","s5"⟩ 1 [(.get ⟨"vecScan","s6"⟩ (.loc ⟨"vecScan","s7"⟩ 1) (.loc ⟨"vecScan","s8"⟩ 3)),.lit ⟨"vecScan","s9"⟩ (.nat 1)])
      yesV (u+u+gB B+(u+⟨0,0⟩)+u+eqBill B):=BExpr.call argsLe (leR _) leH
    have ri:BExpr program e2 (.loc ⟨"vecScan","s15"⟩ 4) (.nat i) u:=loc_bound rfl
    have r1:BExpr program e2 (.lit ⟨"vecScan","s16"⟩ (.nat 1)) (.nat 1) u:=lit_bound
    have plusH:BExpr program e2
      (.prim ⟨"vecScan","s14"⟩ .add (.loc ⟨"vecScan","s15"⟩ 4) (.lit ⟨"vecScan","s16"⟩ (.nat 1))) (.nat (i+1)) (u+u+aB B):=
      BExpr.prim (op:=.add) (s:=⟨"vecScan","s14"⟩) ri r1 (add_bound hin h1 hin')
    have argsRec:BArgs program e2
      [.loc ⟨"vecScan","s12"⟩ 2,.loc ⟨"vecScan","s13"⟩ 3,
      .prim ⟨"vecScan","s14"⟩ .add (.loc ⟨"vecScan","s15"⟩ 4) (.lit ⟨"vecScan","s16"⟩ (.nat 1))]
      [rowV xs,.nat n,.nat (i+1)] (u+(u+((u+u+aB B)+⟨0,0⟩))):=
      BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons plusH (BArgs.nil _ _)))
    have hrec:BExpr program e2
      (.call ⟨"vecScan","s11"⟩ 5 [.loc ⟨"vecScan","s12"⟩ 2,.loc ⟨"vecScan","s13"⟩ 3,
      .prim ⟨"vecScan","s14"⟩ .add (.loc ⟨"vecScan","s15"⟩ 4) (.lit ⟨"vecScan","s16"⟩ (.nat 1))])
      yesV (u+(u+((u+u+aB B)+⟨0,0⟩))+u+vecScanBill B k):=BExpr.call argsRec (leR _) recH
    refine ⟨vecScanDef,vecScanBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
    unfold vecScanBody
    apply BExpr.weaken _ (vector_step_budget B k)
    apply BExpr.caseOf hCmp (env':=e1)
    · simp [e1,e0,orderOf,analyse,findArm,order,truth,Value.empty,hil] <;> rfl
    · apply BExpr.caseOf callLe (env':=e2)
      · simp [e2,e1,analyse,findArm,truth,Value.empty] <;> rfl
      · exact hrec

theorem wrapper_vec_budget (B n:Nat):
  ((u+lB B)+(u+⟨0,0⟩)+u+eqBill B)+(u+(u+(u+⟨0,0⟩))+u+vecScanBill B n)
  ≤vecBill B n := by
  simp [vecBill,sumB,u,Pair.le_def]
  omega

theorem vec_call {B n:Nat}(xs:List Nat)(hl:xs.length=n)(hb:∀ x∈xs,x<2)
    (hn:bits n≤B)(hB:1≤B):
    BCall program 6 [rowV xs,.nat n] yesV (vecBill B n):=by
  let e0:List Value:=[rowV xs,.nat n]
  let e1:List Value:=.empty::e0
  have hlen:(lengthEvent (rowV xs)).1.price≤lB B:=by
    simp [rowV,lengthEvent,Quote.price,Quote.known,lB,Pair.le_def,hl,hn] <;> omega
  have hLoc:BExpr program e0 (.loc ⟨"vec","s3"⟩ 0) (rowV xs) u:=loc_bound rfl
  have lenH:BExpr program e0 (.len ⟨"vec","s2"⟩ (.loc ⟨"vec","s3"⟩ 0)) (.nat n) (u+lB B):=by
    have h:=BExpr.len (s:=⟨"vec","s2"⟩) hLoc hlen
    simpa [rowV,lengthEvent,hl] using h
  have eqH:=eq_call hn hn
  rw [ite_eq_left rfl] at eqH
  have argEq:BArgs program e0 [.len ⟨"vec","s2"⟩ (.loc ⟨"vec","s3"⟩ 0),.loc ⟨"vec","s4"⟩ 1]
    [.nat n,.nat n] ((u+lB B)+(u+⟨0,0⟩)):=
    BArgs.cons lenH (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))
  have callEq:BExpr program e0
      (.call ⟨"vec","s1"⟩ 0 [.len ⟨"vec","s2"⟩ (.loc ⟨"vec","s3"⟩ 0),.loc ⟨"vec","s4"⟩ 1])
      yesV ((u+lB B)+(u+⟨0,0⟩)+u+eqBill B):=BExpr.call argEq (leR _) eqH
  have recH:=vec_scan_call (i:=0) xs hl hb (Nat.zero_le _) hn hB
  simp only [Nat.sub_zero] at recH
  have argsRec:BArgs program e1 [.loc ⟨"vec","s7"⟩ 1,.loc ⟨"vec","s8"⟩ 2,.lit ⟨"vec","s9"⟩ (.nat 0)]
      [rowV xs,.nat n,.nat 0] (u+(u+(u+⟨0,0⟩))):=
      BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons lit_bound (BArgs.nil _ _)))
  have hrec:BExpr program e1
      (.call ⟨"vec","s6"⟩ 5 [.loc ⟨"vec","s7"⟩ 1,.loc ⟨"vec","s8"⟩ 2,.lit ⟨"vec","s9"⟩ (.nat 0)])
      yesV (u+(u+(u+⟨0,0⟩))+u+vecScanBill B n):=BExpr.call argsRec (leR _) recH
  refine ⟨vecDef,vecBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold vecBody
  apply BExpr.weaken _ (wrapper_vec_budget B n)
  apply BExpr.caseOf callEq (env':=e1)
  · simp [e1,analyse,findArm,truth,Value.empty] <;> rfl
  · exact hrec

theorem matrix_step_budget (B r n:Nat):
    (u+u+qB B)+((u+u+gB B+(u+⟨0,0⟩)+u+vecBill B n)+
      (u+(u+(u+((u+u+aB B)+⟨0,0⟩)))+u+matrixScanBill B r n))
    ≤ matrixScanBill B (r+1) n := by
  simp [matrixScanBill,matrixScanOwn,sumB,u,Pair.le_def,Nat.add_mul]
  omega

theorem matrix_base_budget (B n:Nat):u+u+qB B+u≤matrixScanBill B 0 n:=by
  simp [matrixScanBill,matrixScanOwn,sumB,u,Pair.le_def]
  omega

theorem get_rowsV (xs:List (List Nat))(i:Nat)(hi:i<xs.length):
    getEvent (rowsV xs) (.nat i) =
      (.known .getInside (2+bits i) 0,rowV (xs[i]?.getD [])) := by
  simp [rowsV,getEvent,List.getElem?_eq_getElem hi,List.getElem?_eq_getElem (show i<(xs.map rowV).length by simp;exact hi)]

theorem matrix_scan_call {B m n i:Nat}(xs:List (List Nat))(hl:xs.length=m)
    (hb:∀ row∈xs,row.length=n ∧ ∀ x∈row,x<2)(hi:i≤m)
    (hm:bits m≤B)(hn:bits n≤B)(hB:1≤B):
    BCall program 7 [rowsV xs,.nat m,.nat n,.nat i] yesV (matrixScanBill B (m-i) n) := by
  induction hd:m-i generalizing i with
  | zero=>
    have he:i=m:=by omega
    subst i
    refine ⟨matrixScanDef,matrixScanBody,[rowsV xs,.nat m,.nat n,.nat m],rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
    unfold matrixScanBody
    have l:BExpr program [rowsV xs,.nat m,.nat n,.nat m] (.loc ⟨"matrixScan","s2"⟩ 3) (.nat m) u:=loc_bound rfl
    have r:BExpr program [rowsV xs,.nat m,.nat n,.nat m] (.loc ⟨"matrixScan","s3"⟩ 1) (.nat m) u:=loc_bound rfl
    have h:BExpr program [rowsV xs,.nat m,.nat n,.nat m]
      (.prim ⟨"matrixScan","s1"⟩ .compare (.loc ⟨"matrixScan","s2"⟩ 3) (.loc ⟨"matrixScan","s3"⟩ 1))
      (orderOf m m) (u+u+qB B):=BExpr.prim (op:=.compare) (s:=⟨"matrixScan","s1"⟩) l r (cmpQ_bound hm hm)
    apply BExpr.weaken _ (matrix_base_budget B n)
    apply BExpr.caseOf h (env':=[.empty,rowsV xs,.nat m,.nat n,.nat m])
      (e':=.lit ⟨"matrixScan","s18"⟩ yesV)
    · simp [orderOf,analyse,findArm,order,truth,Value.empty]
    · exact lit_bound
  | succ k ih=>
    have hil:i<m:=by omega
    have hiL:i<xs.length:=by omega
    have hki:m-(i+1)=k:=by omega
    have hin:bits i≤B:=Nat.le_trans (bits_mono hi) hm
    have hin':bits (i+1)≤B:=Nat.le_trans (bits_mono (by omega : i+1≤m)) hm
    have h1:bits 1≤B:=hB
    let row:=xs[i]?.getD []
    have hmem:row∈xs:=by
      simp [row,List.getElem?_eq_getElem hiL,List.getElem_mem hiL]
    have hrow:=hb row hmem
    have vecH:=vec_call row hrow.1 hrow.2 hn hB
    have recH:=ih (i:=i+1) (by omega) hki
    let e0:List Value:=[rowsV xs,.nat m,.nat n,.nat i]
    let e1:List Value:=.empty::e0
    let e2:List Value:=.empty::e1
    have c0:BExpr program e0 (.loc ⟨"matrixScan","s2"⟩ 3) (.nat i) u:=loc_bound rfl
    have c1:BExpr program e0 (.loc ⟨"matrixScan","s3"⟩ 1) (.nat m) u:=loc_bound rfl
    have hCmp:BExpr program e0
      (.prim ⟨"matrixScan","s1"⟩ .compare (.loc ⟨"matrixScan","s2"⟩ 3) (.loc ⟨"matrixScan","s3"⟩ 1))
      (orderOf i m) (u+u+qB B):=BExpr.prim (op:=.compare) (s:=⟨"matrixScan","s1"⟩) c0 c1 (cmpQ_bound hin hm)
    have l0:BExpr program e1 (.loc ⟨"matrixScan","s7"⟩ 1) (rowsV xs) u:=loc_bound rfl
    have l1:BExpr program e1 (.loc ⟨"matrixScan","s8"⟩ 4) (.nat i) u:=loc_bound rfl
    have hg:(getEvent (rowsV xs) (.nat i)).1.price≤gB B:=get_bound hin (by simp;exact hiL)
    have getH:BExpr program e1
      (.get ⟨"matrixScan","s6"⟩ (.loc ⟨"matrixScan","s7"⟩ 1) (.loc ⟨"matrixScan","s8"⟩ 4))
      (rowV row) (u+u+gB B):=by
      have h:=BExpr.get (s:=⟨"matrixScan","s6"⟩) l0 l1 hg
      rw [get_rowsV xs i hiL] at h
      exact h
    have argsVec:BArgs program e1
      [(.get ⟨"matrixScan","s6"⟩ (.loc ⟨"matrixScan","s7"⟩ 1) (.loc ⟨"matrixScan","s8"⟩ 4)),.loc ⟨"matrixScan","s9"⟩ 3]
      [rowV row,.nat n] (u+u+gB B+(u+⟨0,0⟩)):=
      BArgs.cons getH (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))
    have callVec:BExpr program e1
      (.call ⟨"matrixScan","s5"⟩ 6 [(.get ⟨"matrixScan","s6"⟩ (.loc ⟨"matrixScan","s7"⟩ 1) (.loc ⟨"matrixScan","s8"⟩ 4)),.loc ⟨"matrixScan","s9"⟩ 3])
      yesV (u+u+gB B+(u+⟨0,0⟩)+u+vecBill B n):=BExpr.call argsVec (leR _) vecH
    have ri:BExpr program e2 (.loc ⟨"matrixScan","s16"⟩ 5) (.nat i) u:=loc_bound rfl
    have r1:BExpr program e2 (.lit ⟨"matrixScan","s17"⟩ (.nat 1)) (.nat 1) u:=lit_bound
    have plusH:BExpr program e2
      (.prim ⟨"matrixScan","s15"⟩ .add (.loc ⟨"matrixScan","s16"⟩ 5) (.lit ⟨"matrixScan","s17"⟩ (.nat 1))) (.nat (i+1)) (u+u+aB B):=
      BExpr.prim (op:=.add) (s:=⟨"matrixScan","s15"⟩) ri r1 (add_bound hin h1 hin')
    have argsRec:BArgs program e2
      [.loc ⟨"matrixScan","s12"⟩ 2,.loc ⟨"matrixScan","s13"⟩ 3,.loc ⟨"matrixScan","s14"⟩ 4,
      .prim ⟨"matrixScan","s15"⟩ .add (.loc ⟨"matrixScan","s16"⟩ 5) (.lit ⟨"matrixScan","s17"⟩ (.nat 1))]
      [rowsV xs,.nat m,.nat n,.nat (i+1)] (u+(u+(u+((u+u+aB B)+⟨0,0⟩)))):=
      BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons plusH (BArgs.nil _ _))))
    have hrec:BExpr program e2
      (.call ⟨"matrixScan","s11"⟩ 7 [.loc ⟨"matrixScan","s12"⟩ 2,.loc ⟨"matrixScan","s13"⟩ 3,.loc ⟨"matrixScan","s14"⟩ 4,
      .prim ⟨"matrixScan","s15"⟩ .add (.loc ⟨"matrixScan","s16"⟩ 5) (.lit ⟨"matrixScan","s17"⟩ (.nat 1))])
      yesV (u+(u+(u+((u+u+aB B)+⟨0,0⟩)))+u+matrixScanBill B k n):=BExpr.call argsRec (leR _) recH
    refine ⟨matrixScanDef,matrixScanBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
    unfold matrixScanBody
    apply BExpr.weaken _ (matrix_step_budget B k n)
    apply BExpr.caseOf hCmp (env':=e1)
    · simp [e1,e0,orderOf,analyse,findArm,order,truth,Value.empty,hil] <;> rfl
    · apply BExpr.caseOf callVec (env':=e2)
      · simp [e2,e1,analyse,findArm,truth,Value.empty] <;> rfl
      · exact hrec

theorem wrapper_matrix_budget (B m n:Nat):
  ((u+lB B)+(u+⟨0,0⟩)+u+eqBill B)+(u+(u+(u+(u+⟨0,0⟩)))+u+matrixScanBill B m n)
  ≤matrixBill B m n := by
  simp [matrixBill,sumB,u,Pair.le_def]
  omega

theorem matrix_call {B m n:Nat}(xs:List (List Nat))(hl:xs.length=m)
    (hb:∀ row∈xs,row.length=n ∧ ∀ x∈row,x<2)(hm:bits m≤B)(hn:bits n≤B)(hB:1≤B):
    BCall program 8 [rowsV xs,.nat m,.nat n] yesV (matrixBill B m n):=by
  let e0:List Value:=[rowsV xs,.nat m,.nat n]
  let e1:List Value:=.empty::e0
  have hlen:(lengthEvent (rowsV xs)).1.price≤lB B:=by
    simp [rowsV,lengthEvent,Quote.price,Quote.known,lB,Pair.le_def,hl,hm] <;> omega
  have hLoc:BExpr program e0 (.loc ⟨"matrix","s3"⟩ 0) (rowsV xs) u:=loc_bound rfl
  have lenH:BExpr program e0 (.len ⟨"matrix","s2"⟩ (.loc ⟨"matrix","s3"⟩ 0)) (.nat m) (u+lB B):=by
    have h:=BExpr.len (s:=⟨"matrix","s2"⟩) hLoc hlen
    simpa [rowsV,lengthEvent,hl] using h
  have eqH:=eq_call hm hm
  rw [ite_eq_left rfl] at eqH
  have argEq:BArgs program e0 [.len ⟨"matrix","s2"⟩ (.loc ⟨"matrix","s3"⟩ 0),.loc ⟨"matrix","s4"⟩ 1]
    [.nat m,.nat m] ((u+lB B)+(u+⟨0,0⟩)):=
    BArgs.cons lenH (BArgs.cons (loc_bound rfl) (BArgs.nil _ _))
  have callEq:BExpr program e0
      (.call ⟨"matrix","s1"⟩ 0 [.len ⟨"matrix","s2"⟩ (.loc ⟨"matrix","s3"⟩ 0),.loc ⟨"matrix","s4"⟩ 1])
      yesV ((u+lB B)+(u+⟨0,0⟩)+u+eqBill B):=BExpr.call argEq (leR _) eqH
  have recH:=matrix_scan_call (i:=0) xs hl hb (Nat.zero_le _) hm hn hB
  simp only [Nat.sub_zero] at recH
  have argsRec:BArgs program e1 [.loc ⟨"matrix","s7"⟩ 1,.loc ⟨"matrix","s8"⟩ 2,.loc ⟨"matrix","s9"⟩ 3,.lit ⟨"matrix","s10"⟩ (.nat 0)]
      [rowsV xs,.nat m,.nat n,.nat 0] (u+(u+(u+(u+⟨0,0⟩)))):=
      BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons (loc_bound rfl) (BArgs.cons lit_bound (BArgs.nil _ _))))
  have hrec:BExpr program e1
      (.call ⟨"matrix","s6"⟩ 7 [.loc ⟨"matrix","s7"⟩ 1,.loc ⟨"matrix","s8"⟩ 2,.loc ⟨"matrix","s9"⟩ 3,.lit ⟨"matrix","s10"⟩ (.nat 0)])
      yesV (u+(u+(u+(u+⟨0,0⟩)))+u+matrixScanBill B m n):=BExpr.call argsRec (leR _) recH
  refine ⟨matrixDef,matrixBody,e0,rfl,Or.inl ⟨rfl,rfl⟩,?_⟩
  unfold matrixBody
  apply BExpr.weaken _ (wrapper_matrix_budget B m n)
  apply BExpr.caseOf callEq (env':=e1)
  · simp [e1,analyse,findArm,truth,Value.empty] <;> rfl
  · exact hrec

#print axioms matrix_scan_call
#print axioms matrix_call
#print axioms vec_call
#print axioms vec_scan_call
end LoomE3.Code646
