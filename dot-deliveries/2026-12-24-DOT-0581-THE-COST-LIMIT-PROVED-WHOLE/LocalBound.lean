import LocalCounts
namespace LoomE4.Cost581
set_option maxRecDepth 100000
set_option maxHeartbeats 30000000
def weights (D:Nat) (calls:Nat→Pair) : Weight
  | 0=>(tariffs D).read
  | 1=>(tariffs D).get
  | 2=>(tariffs D).length
  | 3=>(tariffs D).compare
  | 4=>(tariffs D).productCompare
  | 5=>(tariffs D).sub
  | 6=>(tariffs D).add
  | 7=>(tariffs D).mul
  | 8=>(tariffs D).divmod
  | 9=>(tariffs D).shr
  | 10=>(tariffs D).band
  | n=>calls (n-11)
def VList (xs:List Nat) : Vec:=fun i=>(xs[i]?).getD 0
theorem dot_vec_eq (w:Weight) (v u:Vec) (n:Nat) (h:∀i,i<n→v i=u i) : dot w v n=dot w u n := by
  apply Pair.ext'
  · exact Nat.le_antisymm (dot_mono w v u n (fun i hi=>by rw [h i hi]; exact Nat.le_refl _)).1 (dot_mono w u v n (fun i hi=>by rw [h i hi]; exact Nat.le_refl _)).1
  · exact Nat.le_antisymm (dot_mono w v u n (fun i hi=>by rw [h i hi]; exact Nat.le_refl _)).2 (dot_mono w u v n (fun i hi=>by rw [h i hi]; exact Nat.le_refl _)).2
theorem dot_from_list (w:Weight) (v:Vec) (ls:List Nat) (h:(List.range 20).map v=ls) :
    dot w v 20=dot w (VList ls) 20 := by
  apply dot_vec_eq
  intro i hi
  change Nat→Nat at v
  have hh:=congrArg (fun ys:List Nat=>ys[i]?) h
  change ((List.range 20).map v)[i]? = ls[i]? at hh
  rw [List.getElem?_map,List.getElem?_range,Option.map_some] at hh <;> try exact hi
  change v i=(ls[i]?).getD 0
  rw [←hh];rfl
theorem local_from_counts (D:Nat) (calls:Nat→Pair) (mask:Site→Nat→Bool) (e:Expr) (ls:List Nat)
    (h:(List.range 20).map (countV quoteCategory mask e)=ls) :
    static (limits (weights D calls) quoteCategory mask) e≤dot (weights D calls) (VList ls) 20 := by
  rw [←dot_from_list _ _ _ h]
  exact static_le_dot _ _ _ _ rfl rfl rfl
def localLimits (D:Nat) (calls:Nat→Pair) (target:Site) (j:Nat) : Limits :=
  limits (weights D calls) quoteCategory (maskAt target j)
theorem check0_static (D:Nat) (calls:Nat→Pair) :
    entryQuote.price + static (localLimits D calls ⟨"check","s27"⟩ 0) Generated.body_check≤(components D).check0+calls 5 := by
  have h:=local_from_counts D calls _ _ _ counts_check0
  apply pair_trans (pair_add_le (pair_refl _) h)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms check0_static
theorem check1_static (D:Nat) (calls:Nat→Pair) (hm:calls 0≤(components D).mul) :
    entryQuote.price + static (localLimits D calls ⟨"check","s27"⟩ 1) Generated.body_check≤(components D).check1 := by
  have h:=local_from_counts D calls _ _ _ counts_check1
  apply pair_trans (pair_add_le (pair_refl _) h)
  have hw:=hm.1;have hc:=hm.2
  simp [components,tariffs,times,Pair.add_W,Pair.add_C] at hw hc
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms check1_static
theorem check2_static (D:Nat) (calls:Nat→Pair) :
    entryQuote.price + static (localLimits D calls ⟨"check","s27"⟩ 2) Generated.body_check≤(components D).check2 := by
  have h:=local_from_counts D calls _ _ _ counts_check2
  apply pair_trans (pair_add_le (pair_refl _) h)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms check2_static
theorem prime0_static (D:Nat) (calls:Nat→Pair) :
    static (localLimits D calls ⟨"prime","s18"⟩ 0) Generated.body_prime≤(components D).leaf := by
  apply pair_trans (local_from_counts D calls _ _ _ counts_prime0)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms prime0_static
theorem prime1_static (D:Nat) (calls:Nat→Pair) :
    static (localLimits D calls ⟨"prime","s18"⟩ 1) Generated.body_prime≤(components D).prime1+calls 2+calls 4 := by
  apply pair_trans (local_from_counts D calls _ _ _ counts_prime1)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms prime1_static
theorem rowsEnd_static (D:Nat) (calls:Nat→Pair) :
    static (localLimits D calls ⟨"rows","s0"⟩ 1) Generated.body_rows≤(components D).rows_end := by
  apply pair_trans (local_from_counts D calls _ _ _ counts_rowsEnd)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms rowsEnd_static
theorem rowsBody_static (D:Nat) (calls:Nat→Pair) :
    static (localLimits D calls ⟨"rows","s0"⟩ 0) Generated.body_rows≤(components D).rows_body+calls 0+calls 2+calls 3+calls 4+calls 5 := by
  apply pair_trans (local_from_counts D calls _ _ _ counts_rowsBody)
  constructor <;> simp [dot,VList,weights,components,tariffs,times,Pair.add_W,Pair.add_C,count_check0,count_check1,count_check2,count_prime0,count_prime1,count_rowsBody,count_rowsEnd,entryQuote,Quote.price,Quote.known] <;> omega
#print axioms rowsBody_static
end LoomE4.Cost581
