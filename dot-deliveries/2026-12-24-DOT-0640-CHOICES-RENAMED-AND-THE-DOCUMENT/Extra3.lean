import Choices3
namespace LoomE3.Choices640
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000

-- Inverse on the image, not an assumed surjection on unused names.
mutual
theorem val_inj (r:Rename)(x y:Value)(h:val r x=val r y):x=y := by
 cases x with
 | nat n=>cases y <;> simp [val] at h ⊢; exact h
 | tuple xs=>
   cases y with
   | nat n=>simp [val] at h
   | case c j w=>simp [val] at h
   | tuple ys=>
     exact congrArg Value.tuple (vals_inj r xs ys (Value.tuple.inj h))
 | case c j v=>
   cases y with
   | nat n=>simp [val] at h
   | tuple ys=>simp [val] at h
   | case d k w=>
     simp only [val_case,Value.case.injEq,choice_eq] at h
     obtain ⟨e,f,g⟩:=h
     subst d;subst k
     exact congrArg (Value.case c j) (val_inj r v w g)
termination_by structural x
theorem vals_inj (r:Rename)(xs ys:List Value)(h:vals r xs=vals r ys):xs=ys := by
 cases xs with
 | nil=>cases ys <;> simp [vals] at h ⊢
 | cons x xs=>
   cases ys with
   | nil=>simp [vals] at h
   | cons y ys=>
     change val r x::vals r xs=val r y::vals r ys at h
     obtain ⟨h1,h2⟩:=List.cons.inj h
     rw [val_inj r x y h1,vals_inj r xs ys h2]
termination_by structural xs
end

theorem answer_back (r:Rename){P σ x k o v}
    (h:Runs (program r P) σ (val r x) k o)
    (hv:o.result=.returned (val r v)):∃ p,Runs P σ x k p ∧ p.result=.returned v ∧ p.trace=o.trace := by
 obtain ⟨p,hp,eq⟩:=runs_back r h
 refine ⟨p,hp,?_,?_⟩
 · rw [eq] at hv
   cases he:p.result <;> simp [outcome,ending,he] at hv
   rename_i w
   exact congrArg End.returned (val_inj r w v hv)
 · simp [eq,outcome]

-- Distinct alternatives can swap their positions without changing the tag lookup.
theorem findArm_swap (j a b:Nat)(e f:Expr)(rest:List (Nat×Expr))(h:a≠b):
 findArm j ((a,e)::(b,f)::rest)=findArm j ((b,f)::(a,e)::rest) := by
 by_cases ha:a=j
 · subst j; simp [findArm,Ne.symm h]
 · by_cases hb:b=j
   · subst j;simp [findArm,h]
   · simp [findArm,ha,hb]
theorem analyse_swap (env:List Value)(c:Choice)(a b:Nat)(e f:Expr)(rest:List (Nat×Expr))(els:Option Expr)(v:Value)(h:a≠b):
 analyse env c ((a,e)::(b,f)::rest) els v=analyse env c ((b,f)::(a,e)::rest) els v := by
 cases v <;> simp [analyse,findArm_swap _ a b e f rest h]

-- Any permutation of distinct tags is a composition of adjacent swaps.
theorem findArm_perm (j:Nat){as bs:List (Nat×Expr)}
    (hp:List.Perm as bs)(hn:(as.map Prod.fst).Nodup):
    findArm j as=findArm j bs := by
  induction hp with
  | nil=>rfl
  | cons a p ih=>
    rcases a with ⟨i,e⟩
    simp only [List.map_cons,List.nodup_cons] at hn
    simp [findArm,ih hn.2]
  | swap a b rest=>
    rcases a with ⟨i,e⟩
    rcases b with ⟨k,f⟩
    simp only [List.map_cons,List.nodup_cons,List.mem_cons] at hn
    exact findArm_swap j k i f e rest (fun h=>hn.1 (Or.inl h))
  | trans p q ih iq=>
    exact (ih hn).trans (iq ((p.map Prod.fst).nodup_iff.mp hn))
theorem analyse_perm (env:List Value)(c:Choice){as bs:List (Nat×Expr)}
    (els:Option Expr)(v:Value)(hp:List.Perm as bs)(hn:(as.map Prod.fst).Nodup):
    analyse env c as els v=analyse env c bs els v := by
  cases v <;> simp [analyse,findArm_perm _ hp hn]
#print axioms findArm_perm
#print axioms analyse_perm

-- The same tag twice is not a harmless adjacent swap.
example (s:Site) : findArm 0 [(0,.lit s (.nat 1)),(0,.lit s (.nat 2))]=some (.lit s (.nat 1)):=rfl
example (s:Site) : findArm 0 [(0,.lit s (.nat 2)),(0,.lit s (.nat 1))]=some (.lit s (.nat 2)):=rfl

-- Definition order after resolution, when indices are NOT transported.
def d1 : Def := ⟨"a",1,.plain (.lit ⟨"a","l"⟩ (.nat 1))⟩
def d2 : Def := ⟨"b",1,.plain (.lit ⟨"b","l"⟩ (.nat 2))⟩
def p1 : Program := ⟨[],[d1,d2],0⟩
def p2 : Program := ⟨[],[d2,d1],0⟩
example : plan p1 (.transfer 0 [.nat 0]) [] = .move (.eval [.nat 0] (.lit ⟨"a","l"⟩ (.nat 1))) [] := rfl
example : plan p2 (.transfer 0 [.nat 0]) [] = .move (.eval [.nat 0] (.lit ⟨"b","l"⟩ (.nat 2))) [] := rfl

#print axioms val_inj
#print axioms answer_back
#print axioms findArm_swap
#print axioms analyse_swap
end LoomE3.Choices640
