import LoomE4.Width
namespace LoomE4.PellBound681

abbrev Row := Nat×Nat×Nat
def rowV (r:Row):Value:=.tuple [.nat r.1,.nat r.2.1,.nat r.2.2]
def rowsV (rs:List Row):List Value:=rs.map rowV
def convWidth (B i:Nat):Nat:=1+i*(B+1)
def wideH (B L:Nat):Nat:=2*(L+1)*(B+1)+4
def RowFits (B:Nat)(r:Row):Prop:=bits r.1≤B ∧ bits r.2.1≤B ∧ bits r.2.2≤B

/-- All prior convergents are bounded by the number of completed turns,
not by the claimed answer or correctness of any period row. -/
structure BoundLoop (B d a0 x y mode:Nat)(rows:List Row)
 (i mp dp ap p2 p1 q2 q1 odd:Nat):Prop where
 hB:3≤B
 hd:bits d≤B
 ha0:bits a0≤B
 hx:bits x≤B
 hy:bits y≤B
 hmode:bits mode≤B
 hL:bits rows.length≤B
 hrows:∀ r∈rows,RowFits B r
 hi:i≤rows.length
 hmp:bits mp≤B
 hdp:bits dp≤B
 hap:bits ap≤B
 hodd:odd≤1
 hp2:bits p2≤convWidth B i
 hp1:bits p1≤convWidth B i
 hq2:bits q2≤convWidth B i
 hq1:bits q1≤convWidth B i

theorem mul_width_le {B K a p:Nat}(ha:bits a≤B)(hp:bits p≤K):
 bits (a*p)≤B+K:=by
 have hp0:bits (a*p)≤bits a+bits p:=(lt_two_pow_iff_bits_le (by have:=bits_pos a;omega)).1 lt_two_pow_mul
 omega
theorem add_width_le {B K a p:Nat}(ha:bits a≤B)(hp:bits p≤K):
 bits (a+p)≤max B K+1:=by
 have h:bits (a+p)≤addHi (bits a) (bits p):=(add_range a p).2
 unfold addHi at h
 omega
theorem add_width_same {B a p:Nat}(ha:bits a≤B)(hp:bits p≤B):
 bits (a+p)≤B+1:=by simpa using add_width_le ha hp

theorem convWidth_pos (B i:Nat):1≤convWidth B i:=by simp [convWidth]
theorem convWidth_step (B i:Nat):convWidth B (i+1)=convWidth B i+B+1:=by
 simp [convWidth,Nat.add_mul];omega
theorem convWidth_mono (B:Nat){i j:Nat}(h:i≤j):convWidth B i≤convWidth B j:=by
 unfold convWidth;have:=Nat.mul_le_mul_right (B+1) h;omega
theorem recurrence_width {B i a p prev:Nat}(ha:bits a≤B)(hp:bits p≤convWidth B i)(hr:bits prev≤convWidth B i):
 bits (a*p+prev)≤convWidth B (i+1):=by
 have hm:=mul_width_le ha hp
 have hs:=add_width_le hm hr
 rw [convWidth_step]
 omega
theorem wideH_raw (B L:Nat):2*B+2≤wideH B L:=by
 simp [wideH,Nat.add_mul,Nat.mul_add];omega
theorem wideH_conv (B L i:Nat)(hi:i≤L):
 2*convWidth B i+3≤wideH B L:=by
 have hk:=convWidth_mono B hi
 simp [wideH,convWidth,Nat.mul_assoc,Nat.add_mul,Nat.mul_add] at *
 omega
theorem BoundLoop.seed {B d a0 x y mode:Nat}{rows:List Row}
 (hB:3≤B)(hd:bits d≤B)(ha0:bits a0≤B)(hx:bits x≤B)(hy:bits y≤B)(hmode:bits mode≤B)
 (hL:bits rows.length≤B)(hrows:∀ r∈rows,RowFits B r):
 BoundLoop B d a0 x y mode rows 0 0 1 a0 0 1 1 0 0:=by
 have h0:bits 0=1:=by decide
 have h1:bits 1=1:=by decide
 exact ⟨hB,hd,ha0,hx,hy,hmode,hL,hrows,by omega,by omega,by omega,ha0,by decide,by simp [convWidth,h0],by simp [convWidth,h1],by simp [convWidth,h1],by simp [convWidth,h0]⟩

/-- Exactly the source forward state update, even if the asserted row is
mathematically false. The theorem does not claim it is reached. -/
theorem BoundLoop.next {B d a0 x y mode:Nat}{rows:List Row}
 {i mp dp ap p2 p1 q2 q1 odd:Nat}(h:BoundLoop B d a0 x y mode rows i mp dp ap p2 p1 q2 q1 odd)
 {m z a:Nat}(hi:i<rows.length)(hrow:(m,z,a)∈rows):
 BoundLoop B d a0 x y mode rows (i+1) m z a p1 (ap*p1+p2) q1 (ap*q1+q2) (1-odd):=by
 obtain ⟨hm,hz,ha⟩:=h.hrows (m,z,a) hrow
 have hh:=convWidth_mono B (Nat.le_succ i)
 exact ⟨h.hB,h.hd,h.ha0,h.hx,h.hy,h.hmode,h.hL,h.hrows,by omega,hm,hz,ha,by omega,
   Nat.le_trans h.hp1 hh,recurrence_width h.hap h.hp1 h.hp2,
   Nat.le_trans h.hq1 hh,recurrence_width h.hap h.hq1 h.hq2⟩

theorem get_row681 {rows:List Row}{i:Nat}{r:Row}(hr:rows[i]?=some r):
 getEvent (.tuple (rowsV rows)) (.nat i)=(.known .getInside (2+bits i) 0,rowV r):=by
 simp [rowsV,getEvent,hr]
theorem row_from_index681 {rows:List Row}{i:Nat}(hi:i<rows.length):
 ∃ r, rows[i]?=some r ∧ r∈rows:=by
 exact ⟨rows[i],(List.getElem?_eq_some_getElem_iff hi).2 trivial,List.getElem_mem hi⟩

/-- Early row checks may form these products before accepting rowCheck.
No accepted-row equality, positive denominator, or least-solution premise. -/
theorem raw_row_widths {B d a0 mp dp ap m z a:Nat}
 (hB:3≤B)(hd:bits d≤B)(ha0:bits a0≤B)(hmp:bits mp≤B)
 (hdp:bits dp≤B)(hap:bits ap≤B)(hm:bits m≤B)(hz:bits z≤B)(ha:bits a≤B):
 bits (m+mp)≤2*B+2 ∧ bits (ap*dp)≤2*B+2 ∧ bits (m*m)≤2*B+2 ∧
 bits (dp*z)≤2*B+2 ∧ bits (m*m+dp*z)≤2*B+2 ∧ bits (a*z)≤2*B+2 ∧
 bits (a0+m)≤2*B+2 ∧ bits (a+1)≤2*B+2 ∧ bits ((a+1)*z)≤2*B+2 ∧
 bits (a*z+z)≤2*B+2 ∧ bits (2*a0)≤2*B+2:=by
 have h1:bits 1≤B:=by rw [show bits 1=1 by decide];omega
 have h2:bits 2≤B:=by rw [show bits 2=2 by decide];omega
 have hM:=add_width_same hm hmp
 have hAP:=mul_width_le hap hdp
 have hMM:=mul_width_le hm hm
 have hDZ:=mul_width_le hdp hz
 have hSUM:=add_width_same hMM hDZ
 have hAZ:=mul_width_le ha hz
 have hAM:=add_width_same ha0 hm
 have hA1:=add_width_same ha h1
 have hA1Z:=mul_width_le hA1 hz
 have hAZZ:=add_width_le hAZ hz
 have h2A:=mul_width_le h2 ha0
 exact ⟨by omega,by omega,by omega,by omega,by omega,by omega,by omega,by omega,by omega,by omega,by omega⟩

theorem raw_main_widths {B a0 d x y:Nat}(hB:3≤B)(ha:bits a0≤B)(hd:bits d≤B)(hx:bits x≤B)(hy:bits y≤B):
 bits (a0*a0)≤2*B+2 ∧ bits (a0+1)≤2*B+2 ∧ bits ((a0+1)*(a0+1))≤2*B+2 ∧
 bits (x*x)≤2*B+2 ∧ bits (y*y)≤2*B+2:=by
 have h1:bits 1≤B:=by rw [show bits 1=1 by decide];omega
 have hA:=add_width_same ha h1
 have hAA:=mul_width_le ha ha
 have hA1A1:=mul_width_le hA hA
 have hX:=mul_width_le hx hx
 have hY:=mul_width_le hy hy
 exact ⟨by omega,by omega,by omega,by omega,by omega⟩
theorem finish_width681 {B L i p q:Nat}(hB:3≤B)(hi:i≤L)
 (hp:bits p≤convWidth B i)(hq:bits q≤convWidth B i):
 bits (p*p)≤wideH B L ∧ bits (p*q)≤wideH B L ∧ bits (2*p*p)≤wideH B L ∧
 bits (2*p*q)≤wideH B L ∧ bits (2*p*p+1)≤wideH B L ∧
 bits (p*p+p*p+1)≤wideH B L ∧ bits (p*q+p*q)≤wideH B L:=by
 have h1:bits 1≤1:=by decide
 have h2:bits 2≤2:=by decide
 have hp2:=mul_width_le hp hp
 have hpq:=mul_width_le hp hq
 have hPP:=mul_width_le h2 hp2
 have hPQ:=mul_width_le h2 hpq
 rw [←Nat.mul_assoc] at hPP hPQ
 have hPP1:=add_width_le hPP h1
 have hPPS:=add_width_same hp2 hp2
 have hPPS1:=add_width_le hPPS h1
 have hPQS:=add_width_same hpq hpq
 have hH:=wideH_conv B L i hi
 have hc:=convWidth_pos B i
 exact ⟨by omega,by omega,by omega,by omega,by omega,by omega,by omega⟩
#print axioms recurrence_width
#print axioms BoundLoop.seed
#print axioms BoundLoop.next
#print axioms raw_row_widths
#print axioms raw_main_widths
#print axioms finish_width681
end LoomE4.PellBound681
