import Concrete690
namespace Cover693
open CoverFib690
set_option maxHeartbeats 10000000
set_option maxRecDepth 100000

def modRec (p:Nat):Nat→Nat→Nat→Nat
 | 0,x,_=>x%p
 | k+1,x,y=>modRec p k y ((x+y)%p)

theorem mod_second (p x y k:Nat):
 term x (y%p) k % p = term x y k % p:=by
 unfold term
 rw [(adv_linear x (y%p) k).1,(adv_linear x y k).1]
 let A:=(advance 1 0 k).1
 let B:=(advance 0 1 k).1
 change (x*A+(y%p)*B)%p=(x*A+y*B)%p
 rw [Nat.add_mod (x*A) ((y%p)*B) p,Nat.add_mod (x*A) (y*B) p]
 have h:((y%p)*B)%p=(y*B)%p:=by
   rw [Nat.mul_mod (y%p) B p,Nat.mul_mod y B p,Nat.mod_mod]
 rw [h]

theorem modRec_correct (p k x y:Nat):modRec p k x y=term x y k%p:=by
 induction k generalizing x y with
 | zero=>rfl
 | succ k ih=>
   rw [modRec,ih,mod_second]
   unfold term
   have h:=adv_add x y 1 k
   rw [show 1+k=k+1 by omega] at h
   simpa [advance] using (congrArg (fun z:Nat×Nat=>z.1%p) h).symm

def rowB (a b M:Nat)(r:CoverFib690.Row):Bool:=
  decide (1<r.p) && decide (r.p<a) && decide (r.p<b) &&
  decide (0<r.s) && decide (r.r<r.s) && (M%r.s==0) &&
  (modRec r.p r.r a b==0) && (modRec r.p r.s 0 1==0)

theorem rowB_good (a b M:Nat)(r:CoverFib690.Row):rowB a b M r=true ↔ RowGood a b M r:=by
 simp only [rowB,Bool.and_eq_true,decide_eq_true_eq,beq_iff_eq,modRec_correct,RowGood]
 rw [Nat.dvd_iff_mod_eq_zero,Nat.dvd_iff_mod_eq_zero,Nat.dvd_iff_mod_eq_zero]
 unfold term
 constructor <;> intro h
 · exact ⟨h.1.1.1.1.1.1.1,h.1.1.1.1.1.1.2,h.1.1.1.1.1.2,h.1.1.1.1.2,h.1.1.1.2,h.1.1.2,h.1.2,h.2⟩
 · exact ⟨⟨⟨⟨⟨⟨⟨h.1,h.2.1⟩,h.2.2.1⟩,h.2.2.2.1⟩,h.2.2.2.2.1⟩,h.2.2.2.2.2.1⟩,h.2.2.2.2.2.2.1⟩,h.2.2.2.2.2.2.2⟩

def encRow (r:CoverFib690.Row):List Nat:=[r.p,r.r,r.s]
def scanRows (a b M:Nat)(rs:List CoverFib690.Row):Nat→Bool
 | 0=>true
 | k+1=>match rs[k]? with
   | none=>false
   | some r=>rowB a b M r && scanRows a b M rs k

def hasRest (rs:List CoverFib690.Row)(i:Nat):Nat→Bool
 | 0=>false
 | k+1=>match rs[k]? with
   | none=>false
   | some r=>(i%r.s==r.r) || hasRest rs i k

def cover (rs:List CoverFib690.Row)(L:Nat):Nat→Bool
 | 0=>true
 | k+1=>hasRest rs k L && cover rs L k

def generalCheck (a b M:Nat)(rs:List CoverFib690.Row):Bool:=
  decide (0<M) && scanRows a b M rs rs.length && cover rs rs.length M

theorem scan_sound {a b M rs k}(h:scanRows a b M rs k=true):
 ∀ i,i<k→∀ r,rs[i]?=some r→RowGood a b M r:=by
 induction k with
 | zero=>intro i hi;omega
 | succ k ih=>
   intro i hi r hr
   simp only [scanRows] at h
   cases hk:rs[k]? with
   | none=>simp [hk] at h
   | some t=>
     simp only [hk,Bool.and_eq_true] at h
     by_cases he:i=k
     · subst i;rw [hr] at hk;cases hk;exact (rowB_good a b M r).mp h.1
     · exact ih h.2 i (by omega) r hr

theorem has_sound {rs i k}(h:hasRest rs i k=true):
 ∃ r∈rs,i%r.s=r.r:=by
 induction k with
 | zero=>simp [hasRest] at h
 | succ k ih=>
   simp only [hasRest] at h
   cases hk:rs[k]? with
   | none=>simp [hk] at h
   | some r=>
     simp only [hk,Bool.or_eq_true,beq_iff_eq] at h
     rcases h with he|hh
     · exact ⟨r,List.mem_of_getElem? hk,he⟩
     · exact ih hh

theorem cover_sound {rs L M}(h:cover rs L M=true):
 ∀ i,i<M→∃ r∈rs,i%r.s=r.r:=by
 induction M with
 | zero=>intro i hi;omega
 | succ M ih=>
   simp only [cover,Bool.and_eq_true] at h
   intro i hi
   by_cases he:i=M
   · subst i;exact has_sound h.1
   · exact ih h.2 i (by omega)

theorem generalCheck_sound {a b M rs}(h:generalCheck a b M rs=true):
 Accepted a b M rs:=by
 simp only [generalCheck,Bool.and_eq_true,decide_eq_true_eq] at h
 refine ⟨h.1.1,?_,cover_sound h.2⟩
 intro r hr
 obtain ⟨i,hi,he⟩:=List.getElem_of_mem hr
 exact scan_sound h.1.2 i hi r (List.getElem?_eq_some_iff.mpr ⟨hi,he⟩)

theorem general_no_prime {a b M rs}(h:generalCheck a b M rs=true)(n:Nat):
 ¬PrimeNat (term a b n):=accepted_no_prime (generalCheck_sound h) n
#print axioms general_no_prime
end Cover693
