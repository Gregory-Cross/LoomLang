import RupSound660
import SchurMath664
namespace SchurJoin669
open LoomE4 Refutation660 Schur664
open LoomE4.Rup660
set_option maxRecDepth 100000
set_option maxHeartbeats 70000000

def BranchOriginals (n c t:Nat):Formula := originals n c ++ [[pos c 1 t]]
def PartInput (n c t:Nat)(ds hs:List (List Nat)):Value :=
 inputV (n*c) (BranchOriginals n c t).length (BranchOriginals n c t ++ ds) hs

-- The exact prior graph, fixed original formula and branch unit are in the type.
def AcceptedBranch (n c t:Nat):Prop :=
 ∃ ds hs : List (List Nat), ∃ k:Pair, ∃ o:Outcome,
 Runs LoomE4.RupGraph660.program none (PartInput n c t ds hs) k o ∧ o.result=.returned (.nat 1)

theorem accepted_no_model (n c t:Nat)(h:AcceptedBranch n c t):
 ¬∃ a:Assignment, Model a (BranchOriginals n c t) := by
 obtain ⟨ds,hs,k,o,hr,he⟩:=h
 have hn:=runs_refutation (n*c) (BranchOriginals n c t).length (BranchOriginals n c t ++ ds) hs hr he
 simpa using hn

def ColourBound (n c:Nat)(f:Nat→Nat):Prop := ∀ i,1≤i→i≤n→f i<c
def NoMono (n:Nat)(f:Nat→Nat):Prop := ¬∃ a b,1≤a∧1≤b∧a+b≤n∧f a=f b∧f a=f (a+b)

theorem branch_model (n c t:Nat)(hn:1≤n)(hc:c=2∨c=3)(ht:t<c)(f:Nat→Nat)
 (hf:ColourBound n c f)(hm:NoMono n f)(h1:f 1=t):
 Model (colourAssign f c) (BranchOriginals n c t) := by
 have hb:=colour_model n c hc f hf hm
 intro cl hcl
 rcases List.mem_append.mp hcl with ho|hu
 · exact hb cl ho
 · have he:cl=[pos c 1 t]:=by simpa using hu
   subst cl
   refine ⟨pos c 1 t,by simp,?_⟩
   exact (pos_true_iff (by omega) (by omega) ht).2 h1

theorem accepted_excludes_branch (n c t:Nat)(hn:1≤n)(hc:c=2∨c=3)(ht:t<c)
 (h:AcceptedBranch n c t):
 ¬∃ f:Nat→Nat,ColourBound n c f ∧ NoMono n f ∧ f 1=t := by
 rintro ⟨f,hf,hm,h1⟩
 exact accepted_no_model n c t h ⟨colourAssign f c,branch_model n c t hn hc ht f hf hm h1⟩

-- Exhaustive first-colour cover is a theorem, not a caller's assertion.
theorem first_colour_covers (n c:Nat)(hn:1≤n)(f:Nat→Nat)(hf:ColourBound n c f):
 ∃ t:Nat,t<c ∧ f 1=t := ⟨f 1,hf 1 (by omega) hn,rfl⟩

theorem join_all (n c:Nat)(hn:1≤n)(hc:c=2∨c=3)(h:∀t,t<c→AcceptedBranch n c t):Schur n c := by
 intro f hf
 apply Classical.byContradiction
 intro hm
 obtain ⟨t,ht,h1⟩:=first_colour_covers n c hn f hf
 exact accepted_excludes_branch n c t hn hc ht (h t ht) ⟨f,hf,hm,h1⟩

-- Exact mathematical colour permutation, not heuristic symmetry breaking.
def swapColour (k x:Nat):Nat:=if x=0 then k else if x=k then 0 else x

theorem swap_involutive (k x:Nat):swapColour k (swapColour k x)=x := by
 by_cases hk:k=0
 · subst k;by_cases hx:x=0 <;> simp [swapColour,hx]
 · by_cases hx:x=0
   · subst x;simp [swapColour,hk]
   · by_cases he:x=k
     · subst x;simp [swapColour,hk]
     · simp [swapColour,hx,he]

theorem swap_injective (k:Nat) {x y:Nat}(h:swapColour k x=swapColour k y):x=y := by
 have hh:=congrArg (swapColour k) h
 simpa only [swap_involutive] using hh

theorem swap_in_range (k x c:Nat)(hk:k<c)(hx:x<c):swapColour k x<c := by
 unfold swapColour
 split
 · exact hk
 · split <;> omega

theorem swap_at_k (k:Nat):swapColour k k=0 := by
 by_cases hk:k=0 <;> simp [swapColour,hk]

theorem normalize_first (n c:Nat)(hn:1≤n)(f:Nat→Nat)(hf:ColourBound n c f)(hm:NoMono n f):
 ∃ g:Nat→Nat,ColourBound n c g ∧ NoMono n g ∧ g 1=0 := by
 let g:=fun i=>swapColour (f 1) (f i)
 refine ⟨g,?_,?_,swap_at_k _⟩
 · intro i hi hn0
   exact swap_in_range _ _ _ (hf 1 (by omega) hn) (hf i hi hn0)
 · rintro ⟨a,b,ha,hb,hab,h1,h2⟩
   exact hm ⟨a,b,ha,hb,hab,swap_injective _ h1,swap_injective _ h2⟩

theorem join_normalized (n c:Nat)(hn:1≤n)(hc:c=2∨c=3)(h:AcceptedBranch n c 0):Schur n c := by
 intro f hf
 apply Classical.byContradiction
 intro hm
 obtain ⟨g,hg,hgm,hg1⟩:=normalize_first n c hn f hf hm
 exact accepted_excludes_branch n c 0 hn hc (by omega) h ⟨g,hg,hgm,hg1⟩

-- Canonical ordered inventory; the proof premise below still binds each actual
-- accepted run to its own exact formula and unit, not just this metadata.
structure BranchKey where
 n:Nat
 c:Nat
 t:Nat
 deriving DecidableEq

def fixedKeys (n c:Nat):List BranchKey := (List.range c).map (fun t=>⟨n,c,t⟩)
def inventoryOK (n c:Nat)(keys:List BranchKey):Bool := decide (keys=fixedKeys n c)

theorem inventory_cover (n c:Nat)(keys:List BranchKey)(h:inventoryOK n c keys=true):
 ∀t,t<c→(⟨n,c,t⟩:BranchKey)∈keys := by
 have he:keys=fixedKeys n c:=of_decide_eq_true h
 rw [he]
 intro t ht
 apply List.mem_map.mpr
 exact ⟨t,List.mem_range.mpr ht,rfl⟩

theorem inventory_join (n c:Nat)(hn:1≤n)(hc:c=2∨c=3)(keys:List BranchKey)
 (h:inventoryOK n c keys=true)
 (hr:∀key∈keys,AcceptedBranch key.n key.c key.t):Schur n c := by
 apply join_all n c hn hc
 intro t ht
 exact hr ⟨n,c,t⟩ (inventory_cover n c keys h t ht)

-- The requested 14/3 is a conditional theorem, not an executed family of parts.
theorem schur14_all (h:∀ t,t<3→AcceptedBranch 14 3 t):Schur 14 3 := join_all 14 3 (by decide) (Or.inr rfl) h
theorem schur14_normalized (h:AcceptedBranch 14 3 0):Schur 14 3 := join_normalized 14 3 (by decide) (Or.inr rfl) h
-- Independent tiny demonstration uses the same theorem interface.
theorem schur5_all (h0:AcceptedBranch 5 2 0)(h1:AcceptedBranch 5 2 1):Schur 5 2 := by
 apply join_all 5 2 (by decide) (Or.inl rfl)
 intro t ht
 have he:t=0∨t=1:=by omega
 rcases he with rfl|rfl
 · exact h0
 · exact h1

theorem schur5_normalized (h0:AcceptedBranch 5 2 0):Schur 5 2 := join_normalized 5 2 (by decide) (Or.inl rfl) h0

#print axioms accepted_no_model
#print axioms branch_model
#print axioms accepted_excludes_branch
#print axioms first_colour_covers
#print axioms join_all
#print axioms swap_involutive
#print axioms normalize_first
#print axioms join_normalized
#print axioms inventory_join
#print axioms schur14_all
#print axioms schur14_normalized
#print axioms schur5_all
#print axioms schur5_normalized
end SchurJoin669
