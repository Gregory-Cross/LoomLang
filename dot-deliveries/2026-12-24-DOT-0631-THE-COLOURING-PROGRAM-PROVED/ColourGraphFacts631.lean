import ColourGraph631
namespace LoomE4.Colour631Graph
set_option maxHeartbeats 30000000
set_option linter.unusedSimpArgs false
theorem row_good (G:Value)(N i:Nat):rowCode G N i=1 ↔ ∃ r:Nat,rowVal G i=.nat r ∧ r<2^N := by
 unfold rowCode
 cases he:rowVal G i with
 | nat r=>
   simp [eq626,primEvent]
   rw [Nat.shiftRight_eq_div_pow]
   have h:=Nat.two_pow_pos N
   simp [Nat.div_eq_zero_iff, show 2^N≠0 by omega]
 | tuple xs=>simp [eq626]
 | case c j p=>simp [eq626]
theorem rows_good (G:Value)(N i:Nat):rowsCode G N i=1 ↔ ∀ j<i,∃ r:Nat,rowVal G j=.nat r ∧ r<2^N := by
 induction i with
 | zero=>simp [rowsCode]
 | succ i ih=>
   simp only [rowsCode]
   by_cases h:rowCode G N i=1
   · rw [if_pos h,ih]
     constructor
     · intro h' j hj
       by_cases he:j=i
       · subst j;exact (row_good G N i).1 h
       · exact h' j (by omega)
     · intro h' j hj;exact h' j (by omega)
   · rw [if_neg h]
     constructor
     · exact fun h' => (h h').elim
     · intro h';exact (h ((row_good G N i).2 (h' i (by omega)))).elim
theorem sym_good (G:Value)(I J:Nat):symCode G I J=1 ↔ ∀ j<J,eq626 (edgeVal G I j) (edgeVal G j I)=true := by
 induction J with
 | zero=>simp [symCode]
 | succ j ih=>
   simp only [symCode]
   by_cases h:eq626 (edgeVal G I j) (edgeVal G j I)=true
   · rw [if_pos h,ih]
     constructor
     · intro hh k hk
       by_cases he:k=j
       · subst k;exact h
       · exact hh k (by omega)
     · intro hh k hk;exact hh k (by omega)
   · rw [if_neg h]
     constructor
     · simp
     · intro hh;exact (h (hh j (by omega))).elim
theorem graph_good (G:Value)(I:Nat):
 graphCode G I=1 ↔ ∀ i<I,eq626 (edgeVal G i i) (.nat 0)=true ∧ ∀ j<i,eq626 (edgeVal G i j) (edgeVal G j i)=true := by
 induction I with
 | zero=>simp [graphCode]
 | succ i ih=>
   simp only [graphCode]
   by_cases h:eq626 (edgeVal G i i) (.nat 0)=true
   · rw [if_pos h]
     by_cases hs:symCode G i i=1
     · rw [if_pos hs,ih]
       constructor
       · intro hh k hk
         by_cases he:k=i
         · subst k;exact ⟨h,(sym_good G i i).1 hs⟩
         · exact hh k (by omega)
       · intro hh k hk;exact hh k (by omega)
     · rw [if_neg hs]
       constructor
       · exact fun hh=>(hs hh).elim
       · intro hh;exact (hs ((sym_good G i i).2 ((hh i (by omega)).2))).elim
   · rw [if_neg h]
     constructor
     · simp
     · intro hh;exact (h ((hh i (by omega)).1)).elim
theorem rowCode_range (G:Value)(N i:Nat):rowCode G N i=1 ∨ rowCode G N i=2 ∨ rowCode G N i=3 := by
 unfold rowCode
 split
 · split <;> decide
 · decide
theorem rows_range (G:Value)(N I:Nat):rowsCode G N I=1 ∨ rowsCode G N I=2 ∨ rowsCode G N I=3 := by
 induction I with
 | zero=>simp [rowsCode]
 | succ i ih=>unfold rowsCode;split;exact ih;exact rowCode_range G N i
theorem sym_range (G:Value)(I J:Nat):symCode G I J=1 ∨ symCode G I J=3 := by
 induction J with
 | zero=>simp [symCode]
 | succ j ih=>unfold symCode;split;exact ih;simp
theorem graph_range (G:Value)(I:Nat):graphCode G I=1 ∨ graphCode G I=3 := by
 induction I with
 | zero=>simp [graphCode]
 | succ i ih=>unfold graphCode;split;split;exact ih;exact sym_range G i i;simp
#print axioms rows_good
#print axioms graph_good
#print axioms rows_range
#print axioms graph_range
end LoomE4.Colour631Graph
namespace LoomE4.Colour631Graph
def graphVal (rs:List Nat):Value := .tuple (rs.map Value.nat)
def bit (rs:List Nat)(i j:Nat):Bool := (rs.getD i 0).testBit j
theorem row_get (rs:List Nat)(i:Nat)(hi:i<rs.length):rowVal (graphVal rs) i=.nat (rs.getD i 0) := by
 simp [rowVal,graphVal,getEvent,List.getElem?_eq_getElem hi,List.getD_eq_getElem?_getD]
theorem edge_bit (rs:List Nat)(i j:Nat)(hi:i<rs.length):
 edgeVal (graphVal rs) i j=.nat (if bit rs i j then 1 else 0) := by
 unfold edgeVal
 rw [show (getEvent (graphVal rs) (.nat i)).2=rowVal (graphVal rs) i from rfl,row_get rs i hi]
 simp [primEvent,bit,Nat.testBit, Nat.and_one_is_mod]
 split <;> omega
theorem rows_typed (rs:List Nat)(n:Nat)(h:rs.length=n):
 rowsCode (graphVal rs) n n=1 ↔ ∀ r∈rs,r<2^n := by
 rw [rows_good]
 constructor
 · intro hh r hr
   obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hr
   obtain ⟨r',hr',hb⟩:=hh i (by omega)
   rw [row_get rs i hi] at hr'
   simp [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hi] at hr'
   simpa [←he,hr'] using hb
 · intro hh j hj
   have hj':j<rs.length:=by omega
   exact ⟨rs.getD j 0,row_get rs j hj',hh _ (by simp [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hj'])⟩
theorem graph_typed (rs:List Nat)(n:Nat)(h:rs.length=n):
 graphCode (graphVal rs) n=1 ↔ (∀ i<n,bit rs i i=false) ∧ (∀ i j,i<n → j<n → bit rs i j=bit rs j i) := by
 rw [graph_good]
 constructor
 · intro hh
   constructor
   · intro i hi
     have h' := (hh i hi).1
     rw [edge_bit rs i i (by omega)] at h'
     cases he:bit rs i i <;> simp [he,eq626] at h' ⊢
   · intro i j hi hj
     by_cases hlt:j<i
     · have h':= (hh i hi).2 j hlt
       rw [edge_bit rs i j (by omega),edge_bit rs j i (by omega)] at h'
       cases he:bit rs i j <;> cases hf:bit rs j i <;> simp [eq626,he,hf] at h' ⊢
     · by_cases he:i=j
       · subst j;rfl
       · have h':= (hh j hj).2 i (by omega)
         rw [edge_bit rs i j (by omega),edge_bit rs j i (by omega)] at h'
         cases he:bit rs i j <;> cases hf:bit rs j i <;> simp [eq626,he,hf] at h' ⊢
 · rintro ⟨hd,hs⟩ i hi
   constructor
   · rw [edge_bit rs i i (by omega),hd i hi];rfl
   · intro j hj
     rw [edge_bit rs i j (by omega),edge_bit rs j i (by omega),hs i j hi (by omega)]
     cases bit rs j i <;> rfl
#print axioms edge_bit
#print axioms rows_typed
#print axioms graph_typed
end LoomE4.Colour631Graph
namespace LoomE4.Colour631Graph
theorem extract_nat_list (xs:List Value)(h:∀ v∈xs,∃ r:Nat,v=.nat r):
 ∃ rs:List Nat,xs=rs.map Value.nat := by
 induction xs with
 | nil =>exact ⟨[],rfl⟩
 | cons v vs ih=>
   obtain ⟨r,hr⟩:=h v (by simp)
   obtain ⟨rs,hs⟩:=ih (fun x hx=>h x (by simp [hx]))
   exact ⟨r::rs,by simp [hr,hs]⟩
theorem rows_extract (xs:List Value)(N:Nat)(hlen:xs.length=N)(h:rowsCode (.tuple xs) N N=1):
 ∃ rs:List Nat,.tuple xs=graphVal rs ∧ rs.length=N ∧ ∀ r∈rs,r<2^N := by
 have hh:∀ v∈xs,∃ r:Nat,v=.nat r:=by
   intro v hv
   obtain ⟨i,hi,he⟩:=List.mem_iff_getElem.mp hv
   obtain ⟨r,hr,_⟩:=(rows_good (.tuple xs) N N).mp h i (by omega)
   simp [rowVal,getEvent,List.getElem?_eq_getElem hi,he] at hr
   exact ⟨r,hr⟩
 obtain ⟨rs,hrs⟩:=extract_nat_list xs hh
 have he:rs.length=N:=by simpa [hrs] using hlen
 have hx:.tuple xs=graphVal rs:=by simp [graphVal,hrs]
 exact ⟨rs,hx,he,(rows_typed rs N he).1 (by rwa [←hx])⟩
#print axioms extract_nat_list
#print axioms rows_extract
end LoomE4.Colour631Graph
