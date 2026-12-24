import RamseyMath
namespace Ramsey612
def Bad (n s t:Nat)(rs:List Nat):Prop :=
 (¬∃ xs,Spoil n rs 0 s xs) ∧ (¬∃ xs,Spoil n rs 1 t xs)
def RamseyProperty (s t n:Nat):Prop :=
 ∀ rs:List Nat,Graph n rs→(∃ xs,Spoil n rs 0 s xs)∨(∃ xs,Spoil n rs 1 t xs)
/-- Ordinary Ramsey number, defined by least positive order with the universal property.
We prove a lower bound for every order with that property; no existence theorem needed. -/
def IsRamseyNumber (s t r:Nat):Prop :=
 RamseyProperty s t r ∧ ∀ q,q<r→¬RamseyProperty s t q
def restrict (rs:List Nat)(r:Nat):List Nat:=(rs.take r).map fun x=>x%2^r
theorem restrict_read (rs:List Nat)(r i:Nat)(hi:i<r)(h:i<rs.length):
 read (restrict rs r) i = read rs i %2^r := by
 simp [read,restrict,List.getElem?_take_of_lt hi,h]
theorem restrict_adj (rs:List Nat)(r i j:Nat)(h:r≤rs.length)(hi:i<r)(hj:j<r):
 adj (restrict rs r) i j=adj rs i j := by
 unfold adj
 rw [restrict_read rs r i hi (by omega),Nat.testBit_mod_two_pow]
 simp [hj]
theorem restrict_graph (rs:List Nat)(n r:Nat)(h:Graph n rs)(hr:r≤n):
 Graph r (restrict rs r) := by
 have hlen:=h.1
 refine ⟨?_,?_⟩
 · simp [restrict,List.length_take,h.1,hr]
 · intro i hi
   have hiN:i<n:=by omega
   have hh:=h.2 i hiN
   refine ⟨?_,?_,?_⟩
   · rw [restrict_read rs r i hi (by omega)]
     exact Nat.mod_lt _ (Nat.two_pow_pos _)
   · rw [restrict_adj rs r i i (by omega) hi hi]
     exact hh.2.1
   · intro j hj
     rw [restrict_adj rs r i j (by omega) hi hj,restrict_adj rs r j i (by omega) hj hi]
     exact hh.2.2 j (by omega)
theorem lift_spoil (rs:List Nat)(n r mode k:Nat)(hr:r≤n)(h:n=rs.length)
 (xs:List Nat)(hs:Spoil r (restrict rs r) mode k xs):Spoil n rs mode k xs := by
 refine ⟨hs.1,fun v hv=>by have :=hs.2.1 v hv;omega,?_⟩
 have hh:=hs.2.2
 have hm:=hs.2.1
 clear hs
 induction xs with
 | nil=>exact List.Pairwise.nil
 | cons a xs ih=>
   have ha:=List.pairwise_cons.mp hh
   refine List.pairwise_cons.mpr ⟨?_,?_⟩
   · intro b hb
     have h1:=hm a (by simp)
     have h2:=hm b (by simp [hb])
     have he:=ha.1 b hb
     exact ⟨he.1,by simpa [permitted,restrict_adj rs r a b (by omega) h1 h2] using he.2⟩
   · exact ih ha.2 (fun v hv=>hm v (by simp [hv]))
theorem lower_bound (rs:List Nat)(n s t r:Nat)(hg:Graph n rs)(hb:Bad n s t rs)
 (hp:RamseyProperty s t r):n<r := by
 by_cases hr:r≤n
 · exfalso
   rcases hp (restrict rs r) (restrict_graph rs n r hg hr) with ⟨xs,hx⟩|⟨xs,hx⟩
   · exact hb.1 ⟨xs,lift_spoil rs n r 0 s hr hg.1.symm xs hx⟩
   · exact hb.2 ⟨xs,lift_spoil rs n r 1 t hr hg.1.symm xs hx⟩
 · omega
theorem ramsey_lower (rs:List Nat)(n s t r:Nat)(hg:Graph n rs)(hb:Bad n s t rs)
 (h:IsRamseyNumber s t r):n<r := lower_bound rs n s t r hg hb h.1
#print axioms ramsey_lower
end Ramsey612
