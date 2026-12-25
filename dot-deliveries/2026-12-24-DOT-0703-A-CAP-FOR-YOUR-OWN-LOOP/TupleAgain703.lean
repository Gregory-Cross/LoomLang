import LoopKit703
import LoomE3.Programs.TupleSum
namespace LoomE3.TupleAgain703
open LoopKit703 TupleSum
-- Same resolved graph and price recurrence, no original go_computes used.
theorem go_cap (vs rest done : List Value) (s : Value) (h : vs = done ++ rest) :
    Bound program [.tuple vs,.nat done.length,s] body (rest.foldl plus s)
      (goPrice vs.length rest done.length s) := by
  let I (rs : List Value) (st : List Value × Value) := vs = st.1 ++ rs
  let Q (rs : List Value) (st : List Value × Value) :=
    Bound program [.tuple vs,.nat st.1.length,st.2] body (rs.foldl plus st.2)
      (goPrice vs.length rs st.1.length st.2)
  refine list_loop I Q ?_ ?_ rest (done,s) h
  · intro ⟨ds,t⟩ hd
    have e : ds.length = vs.length := by simp [I] at hd; rw [hd]
    have ho : orderOf ds.length vs.length = .case order 1 .empty := by simp [orderOf,e]
    have ht := computes_compare (P:=program) (env:=[.tuple vs,.nat ds.length,t])
      (s:=at_ "cmp") (l:=.loc (at_ "i1") 1) (r:=.len (at_ "len") (.loc (at_ "t1") 0))
      (computes_loc rfl) (computes_len (v:=.tuple vs) (computes_loc rfl))
    rw [ho] at ht
    exact case_bound (exact_bound ht) rfl (exact_bound (computes_loc rfl))
  · intro v rs ⟨ds,t⟩ hd
    have he : vs = ds ++ v::rs := hd
    have hlt : ds.length < vs.length := by rw [he,List.length_append,List.length_cons]; omega
    have ho : orderOf ds.length vs.length = .case order 0 .empty := by simp [orderOf,hlt]
    have hv : vs[ds.length]? = some v := by rw [he]; simp
    refine ⟨(ds++[v],plus t v),by simp [I,he],?_⟩
    intro ih
    have hi : (ds++[v]).length=ds.length+1 := by simp
    simp only [Q,hi] at ih
    have ht := computes_compare (P:=program) (env:=[.tuple vs,.nat ds.length,t])
      (s:=at_ "cmp") (l:=.loc (at_ "i1") 1) (r:=.len (at_ "len") (.loc (at_ "t1") 0))
      (computes_loc rfl) (computes_len (v:=.tuple vs) (computes_loc rfl))
    rw [ho] at ht
    exact case_bound (exact_bound ht) rfl (call_bound (exact_args
      (obtains_cons (computes_loc rfl) (obtains_two (computes_add (computes_loc rfl) computes_lit)
        (computes_prim (computes_loc rfl) (computes_get_inside (computes_loc rfl) (computes_loc rfl) hv)))))
      rfl rfl ih)

theorem whole_tuple (vs : List Value) :
    ∃ p, Returns program (.tuple vs) (vs.foldl plus (.nat 0)) p ∧ p≤fullPrice vs :=
  whole rfl rfl (call_bound (exact_args (obtains_cons (computes_loc rfl)
    (obtains_two computes_lit computes_lit))) rfl rfl (go_cap vs vs [] (.nat 0) rfl))
#print axioms go_cap
#print axioms whole_tuple
end LoomE3.TupleAgain703
