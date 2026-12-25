import Init
/- Source: pinned LoomLang 453d10caa73a59fa16b893730e28b30c877635e7; see extraction map.
Graph/Math.lean
Standalone mathematical port; original mathematical definitions/proofs retained. -/
namespace RamseyMath
set_option linter.unusedSimpArgs false
set_option maxRecDepth 100000
def read (rs:List Nat) (i:Nat):Nat := rs[i]?.getD 0
def adj (rs:List Nat) (i j:Nat):Bool := (read rs i).testBit j
def Graph (n:Nat) (rs:List Nat):Prop :=
 rs.length=n ∧ ∀ i,i<n→read rs i<2^n ∧ adj rs i i=false ∧ ∀ j,j<n→adj rs i j=adj rs j i
def permitted (rs:List Nat)(mode i j:Nat):Bool :=
 if mode=0 then adj rs i j else !adj rs i j
def neighbors (n:Nat)(r mode:Nat):Nat := if mode=0 then r else (2^n-1)^^^r
def maskOf : List Nat→Nat
 | []=>0
 | i::is=>(2^i)|||maskOf is
def ChoiceSet (n:Nat)(rs:List Nat)(mode k i C:Nat)(xs:List Nat):Prop :=
 xs.length=k ∧ (∀ v∈xs,i≤v∧v<n∧C.testBit v=true) ∧
 xs.Pairwise (fun a b=>a<b ∧ permitted rs mode a b=true)
def Spoil (n:Nat)(rs:List Nat)(mode k:Nat)(xs:List Nat):Prop :=
 xs.length=k ∧ (∀ v∈xs,v<n) ∧ xs.Pairwise (fun a b=>a<b ∧ permitted rs mode a b=true)
def search (rs:List Nat)(n k i C A mode:Nat):Nat :=
 if k=0 then A+1
 else if n≤i ∨ n-i<k ∨ C>>>i=0 then 0
 else if C.testBit i then
  let out:=search rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) (A|||2^i) mode
  if out=0 then search rs n k (i+1) C A mode else out
 else search rs n k (i+1) C A mode
termination_by n-i
decreasing_by all_goals omega

theorem all_mask_bit (n j:Nat)(h:j<n):(2^n-1).testBit j=true := by
 rw [Nat.testBit_two_pow_sub_one]
 simp [h]
theorem neighbor_bit (rs:List Nat)(n mode i j:Nat)(hj:j<n):
 (neighbors n (read rs i) mode).testBit j=permitted rs mode i j := by
 by_cases h:mode=0
 · simp [neighbors,permitted,h,adj]
 · simp [neighbors,permitted,h,adj,Nat.testBit_xor,all_mask_bit n j hj]
theorem maskOf_bit (xs:List Nat)(j:Nat): (maskOf xs).testBit j=true ↔ j∈xs := by
 induction xs with
 | nil=>simp [maskOf]
 | cons x xs ih=>
   simp [maskOf,Nat.testBit_or,Nat.testBit_two_pow,ih]
   exact or_congr eq_comm Iff.rfl
theorem length_interval (xs:List Nat)(i n:Nat)
 (h:∀ v∈xs,i≤v∧v<n) (hp:xs.Pairwise (·<·)):xs.length≤n-i := by
 induction xs generalizing i with
 | nil=>simp
 | cons a xs ih=>
   obtain ⟨hia,han⟩:=h a (by simp)
   have ha:=List.pairwise_cons.mp hp
   have ht:∀ v∈xs,a+1≤v∧v<n:=fun v hv=>⟨by have :=ha.1 v hv;omega,(h v (by simp [hv])).2⟩
   have hh:=ih (a+1) ht ha.2
   simp;omega
theorem choice_bound {rs:List Nat}{n mode k i C:Nat}{xs:List Nat}
 (h:ChoiceSet n rs mode k i C xs):k≤n-i := by
 have hh:=length_interval xs i n (fun v hv=>⟨(h.2.1 v hv).1,(h.2.1 v hv).2.1⟩)
   (h.2.2.imp fun hab=>hab.1)
 simpa [h.1] using hh
theorem no_choices_zero {rs:List Nat}{n mode k i C:Nat}(hk:k≠0)(hc:C>>>i=0):
 ¬∃ xs,ChoiceSet n rs mode k i C xs := by
 rintro ⟨xs,h⟩
 cases xs with
 | nil=>simp [ChoiceSet] at h;omega
 | cons a xs=>
   have ha:=h.2.1 a (by simp)
   have hx:(C>>>i).testBit (a-i)=true:=by
      rw [Nat.testBit_shiftRight,show i+(a-i)=a by omega]; exact ha.2.2
   simp [hc] at hx

theorem choice_include (rs:List Nat)(n mode k i C:Nat)(hi:i<n)(hk:0<k)(hc:C.testBit i=true)
 (xs:List Nat):
 ChoiceSet n rs mode (k-1) (i+1) (C&&&neighbors n (read rs i) mode) xs →
 ChoiceSet n rs mode k i C (i::xs) := by
 rintro ⟨hl,hmem,hp⟩
 refine ⟨by simp;omega,?_,?_⟩
 · intro v hv
   rcases List.mem_cons.mp hv with rfl|hv
   · exact ⟨Nat.le_refl _,hi,hc⟩
   · have hh:=hmem v hv
     have hb:=hh.2.2
     rw [Nat.testBit_and,Bool.and_eq_true] at hb
     exact ⟨by omega,hh.2.1,hb.1⟩
 · refine List.pairwise_cons.mpr ⟨?_,hp⟩
   intro v hv
   have hh:=hmem v hv
   have hb:=hh.2.2
   rw [Nat.testBit_and,Bool.and_eq_true,neighbor_bit rs n mode i v hh.2.1] at hb
   exact ⟨by omega,hb.2⟩
theorem choice_skip (rs:List Nat)(n mode k i C:Nat)(xs:List Nat):
 ChoiceSet n rs mode k (i+1) C xs→ChoiceSet n rs mode k i C xs := by
 rintro ⟨hl,hm,hp⟩
 exact ⟨hl,fun v hv=>⟨by have :=(hm v hv).1;omega,(hm v hv).2⟩,hp⟩
theorem choice_split (rs:List Nat)(n mode k i C:Nat)(hk:0<k)(xs:List Nat)
 (h:ChoiceSet n rs mode k i C xs):
 (∃ ys,xs=i::ys ∧ C.testBit i=true ∧ ChoiceSet n rs mode (k-1) (i+1) (C&&&neighbors n (read rs i) mode) ys) ∨
 ChoiceSet n rs mode k (i+1) C xs := by
 rcases xs with _|⟨a,ys⟩
 · simp [ChoiceSet] at h;omega
 · have ha:=h.2.1 a (by simp)
   have hp:=List.pairwise_cons.mp h.2.2
   by_cases he:a=i
   · subst a
     refine Or.inl ⟨ys,rfl,ha.2.2,?_,?_,hp.2⟩
     · have hh:=h.1; simp at hh;omega
     · intro v hv
       have hmem:=h.2.1 v (by simp [hv])
       have hpv:=hp.1 v hv
       refine ⟨by omega,hmem.2.1,?_⟩
       rw [Nat.testBit_and,neighbor_bit rs n mode i v hmem.2.1,hmem.2.2,hpv.2]
       rfl
   · refine Or.inr ⟨h.1,?_,h.2.2⟩
     intro v hv
     have hh:=h.2.1 v hv
     rcases List.mem_cons.mp hv with rfl|hv
     · exact ⟨by omega,hh.2⟩
     · have hpv:=hp.1 v hv
       exact ⟨by omega,hh.2⟩

theorem search_correct (rs:List Nat)(n k i C A mode:Nat):
 (search rs n k i C A mode=0 ↔ ¬∃ xs,ChoiceSet n rs mode k i C xs) ∧
 (search rs n k i C A mode≠0→∃ xs,ChoiceSet n rs mode k i C xs ∧
   search rs n k i C A mode=(A|||maskOf xs)+1) := by
 rw [search]
 by_cases hk:k=0
 · subst k
   simp only [ite_true]
   have hn:ChoiceSet n rs mode 0 i C []:=by simp [ChoiceSet]
   exact ⟨⟨by omega,fun h=>False.elim (h ⟨[],hn⟩)⟩,fun _=>⟨[],hn,by simp [maskOf]⟩⟩
 · simp only [hk,ite_false]
   by_cases hp:n≤i ∨ n-i<k ∨ C>>>i=0
   · simp only [hp,ite_true,ne_eq,not_true_eq_false,false_implies,and_true,true_iff]
     rintro ⟨xs,hh⟩
     rcases hp with h|h|h
     · have :=choice_bound hh;omega
     · have :=choice_bound hh;omega
     · exact no_choices_zero hk h ⟨xs,hh⟩
   · simp only [hp,ite_false]
     have hi:i<n:=by omega
     have hs:=search_correct rs n k (i+1) C A mode
     by_cases hc:C.testBit i=true
     · simp only [hc,ite_true]
       have ht:=search_correct rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) (A|||2^i) mode
       by_cases he:search rs n (k-1) (i+1) (C&&&neighbors n (read rs i) mode) (A|||2^i) mode=0
       · simp only [he,ite_true]
         constructor
         · constructor
           · intro h; rintro ⟨xs,hx⟩
             rcases choice_split rs n mode k i C (by omega) xs hx with ⟨ys,_,_,hy⟩|hy
             · exact (ht.1.1 he) ⟨ys,hy⟩
             · exact (hs.1.1 h) ⟨xs,hy⟩
           · intro h;apply hs.1.2
             rintro ⟨xs,hx⟩;exact h ⟨xs,choice_skip rs n mode k i C xs hx⟩
         · intro h
           obtain ⟨xs,hx,hmask⟩:=hs.2 h
           exact ⟨xs,choice_skip rs n mode k i C xs hx,hmask⟩
       · simp only [he,ite_false]
         obtain ⟨xs,hx,hmask⟩:=ht.2 he
         have hsel:=choice_include rs n mode k i C hi (by omega) hc xs hx
         refine ⟨⟨fun h=>False.elim h,fun h=>False.elim (h ⟨_,hsel⟩)⟩,fun _=>⟨_,hsel,?_⟩⟩
         simpa [maskOf,Nat.or_assoc] using hmask
     · simp only [hc,ite_false]
       constructor
       · constructor
         · intro h; rintro ⟨xs,hx⟩
           rcases choice_split rs n mode k i C (by omega) xs hx with ⟨_,_,hb,_⟩|hy
           · exact hc hb
           · exact (hs.1.1 h) ⟨xs,hy⟩
         · intro h;apply hs.1.2
           rintro ⟨xs,hx⟩;exact h ⟨xs,choice_skip rs n mode k i C xs hx⟩
       · intro h
         obtain ⟨xs,hx,hmask⟩:=hs.2 h
         exact ⟨xs,choice_skip rs n mode k i C xs hx,hmask⟩
termination_by n-i
decreasing_by all_goals omega

theorem spoiled_iff_choice (rs:List Nat)(n mode k:Nat)(xs:List Nat):
 ChoiceSet n rs mode k 0 (2^n-1) xs↔Spoil n rs mode k xs := by
 constructor
 · rintro ⟨hl,hm,hp⟩
   exact ⟨hl,fun v hv=>(hm v hv).2.1,hp⟩
 · rintro ⟨hl,hm,hp⟩
   exact ⟨hl,fun v hv=>⟨Nat.zero_le _,hm v hv,all_mask_bit n v (hm v hv)⟩,hp⟩
theorem no_spoiler (rs:List Nat)(n mode k:Nat) :
 search rs n k 0 (2^n-1) 0 mode=0↔¬∃ xs,Spoil n rs mode k xs := by
 rw [(search_correct rs n k 0 (2^n-1) 0 mode).1]
 simp only [spoiled_iff_choice]
theorem found_spoiler (rs:List Nat)(n mode k:Nat)
 (h:search rs n k 0 (2^n-1) 0 mode≠0):
 ∃ xs,Spoil n rs mode k xs ∧ search rs n k 0 (2^n-1) 0 mode=maskOf xs+1 := by
 obtain ⟨xs,hx,hr⟩:=(search_correct rs n k 0 (2^n-1) 0 mode).2 h
 exact ⟨xs,(spoiled_iff_choice rs n mode k xs).1 hx,by simpa using hr⟩
end RamseyMath

example : ¬ ∃ xs, RamseyMath.Spoil 3 [2,5,2] 0 3 xs :=
  (RamseyMath.no_spoiler [2,5,2] 3 0 3).1 (by simp [RamseyMath.search, RamseyMath.read, RamseyMath.neighbors])
example : RamseyMath.search [2,5,2] 3 2 0 7 0 0 = 4 := by simp [RamseyMath.search, RamseyMath.read, RamseyMath.neighbors] <;> decide
#print axioms RamseyMath.no_spoiler
#print axioms RamseyMath.found_spoiler
