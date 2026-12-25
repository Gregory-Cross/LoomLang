import Lean
namespace Table14

inductive Tree (α : Type u) where
  | leaf : α → Tree α
  | fork : Tree α → Tree α → Tree α → Tree α → Tree α
  deriving DecidableEq

abbrev Key := List (Fin 4)

inductive Full : Nat → Tree α → Prop where
  | leaf (v : α) : Full 0 (.leaf v)
  | fork : Full d a → Full d b → Full d c → Full d e → Full (d+1) (.fork a b c e)

def select (i : Fin 4) (a b c e : Tree α) : Tree α :=
  if i=0 then a else if i=1 then b else if i=2 then c else e

def replace (i : Fin 4) (v a b c e : Tree α) : Tree α :=
  if i=0 then .fork v b c e
  else if i=1 then .fork a v c e
  else if i=2 then .fork a b v e
  else .fork a b c v

def read : Tree α → Key → Option α
  | .leaf v, [] => some v
  | .fork a b c e, i::is => read (select i a b c e) is
  | _, _ => none
termination_by _ k => k.length

def change : Tree α → Key → α → Option (Tree α)
  | .leaf _, [], v => some (.leaf v)
  | .fork a b c e, i::is, v => (change (select i a b c e) is v).map (fun w => replace i w a b c e)
  | _, _, _ => none
termination_by _ k _ => k.length

def zeros (d : Nat) (v : α) : Tree α :=
  match d with
  | 0 => .leaf v
  | n+1 => let t:=zeros n v; .fork t t t t

theorem digits (i : Fin 4) : i=0 ∨ i=1 ∨ i=2 ∨ i=3 := by
  have hh:i.val<4:=i.isLt
  rcases i with ⟨n,hn⟩
  have h:n=0∨n=1∨n=2∨n=3:=by omega
  rcases h with rfl|rfl|rfl|rfl <;> first | exact .inl rfl | exact .inr (.inl rfl) | exact .inr (.inr (.inl rfl)) | exact .inr (.inr (.inr rfl))

theorem full_select (ha:Full d a) (hb:Full d b) (hc:Full d c) (he:Full d e) (i:Fin 4) :
    Full d (select i a b c e) := by
  unfold select; split; exact ha
  split; exact hb
  split;exact hc;exact he

theorem full_replace (hw:Full d w) (ha:Full d a) (hb:Full d b) (hc:Full d c) (he:Full d e) (i:Fin 4) :
    Full (d+1) (replace i w a b c e) := by
  unfold replace;split;exact .fork hw hb hc he
  split;exact .fork ha hw hc he
  split;exact .fork ha hb hw he
  exact .fork ha hb hc hw

theorem read_replace (i j:Fin 4) (w a b c e:Tree α) (ks:Key) :
    read (replace i w a b c e) (j::ks) =
      if j=i then read w ks else read (select j a b c e) ks := by
  rcases digits i with rfl|rfl|rfl|rfl <;>
    rcases digits j with rfl|rfl|rfl|rfl <;>
    simp [replace,select,read]

theorem zeros_full (d:Nat) (v:α) : Full d (zeros d v) := by
  induction d with
  | zero=>exact .leaf v
  | succ d ih=>exact .fork ih ih ih ih

theorem read_full (hf:Full d t) (hk:k.length=d) : ∃ x, read t k=some x := by
  induction hf generalizing k with
  | leaf v =>
    have h:k=[]:=List.length_eq_zero_iff.1 hk
    subst k
    exact ⟨v,by rw [read]⟩
  | @fork d a b c e ha hb hc he ia ib ic ie =>
    cases k with
    | nil=>simp at hk
    | cons i ks =>
      have hlen:ks.length=d:=by simp at hk;omega
      rw [read]
      rcases digits i with rfl|rfl|rfl|rfl <;> simp [select] <;>
        first | exact ia hlen | exact ib hlen | exact ic hlen | exact ie hlen

theorem change_full {t:Tree α} (hf:Full d t) (hk:k.length=d) (v:α) :
    ∃ u, change t k v=some u ∧ Full d u := by
  induction hf generalizing k with
  | leaf x =>
    have h:k=[]:=List.length_eq_zero_iff.1 hk
    subst k
    exact ⟨.leaf v,by rw [change],.leaf v⟩
  | @fork d a b c e ha hb hc he ia ib ic ie =>
    cases k with
    | nil=>simp at hk
    | cons i ks =>
      have hlen:ks.length=d:=by simp at hk;omega
      have hchild:∃ u,change (select i a b c e) ks v=some u ∧ Full d u := by
        rcases digits i with rfl|rfl|rfl|rfl <;> simp [select] <;>
          first | exact ia hlen | exact ib hlen | exact ic hlen | exact ie hlen
      obtain ⟨u,h1,h2⟩:=hchild
      exact ⟨replace i u a b c e,by rw [change,h1];rfl,full_replace h2 ha hb hc he i⟩

theorem change_read (hf:Full d t) (hk:k.length=d) (hj:j.length=d)
    (h:change t k v=some u) :
    read u j = if j=k then some v else read t j := by
  induction hf generalizing k j u with
  | leaf x =>
    have h1:k=[]:=List.length_eq_zero_iff.1 hk
    have h2:j=[]:=List.length_eq_zero_iff.1 hj
    subst k;subst j
    rw [change] at h
    cases h
    simp [read]
  | @fork d a b c e ha hb hc he ia ib ic ie =>
    cases k with
    | nil=>simp at hk
    | cons i ks =>
      cases j with
      | nil=>simp at hj
      | cons n ns =>
        have hk1:ks.length=d:=by simp at hk;omega
        have hj1:ns.length=d:=by simp at hj;omega
        rw [change] at h
        cases hchild:change (select i a b c e) ks v with
        | none=>simp [hchild] at h
        | some w=>
          simp only [hchild,Option.map_some,Option.some.injEq] at h
          subst u
          rw [read_replace,read]
          by_cases hi:n=i
          · subst n
            simp only [ite_true,List.cons.injEq,true_and]
            rcases digits i with rfl|rfl|rfl|rfl <;> simp [select] at hchild ⊢ <;>
              first | exact ia hk1 hj1 hchild | exact ib hk1 hj1 hchild | exact ic hk1 hj1 hchild | exact ie hk1 hj1 hchild
          · simp [hi]

theorem read_same (hf:Full d t) (hk:k.length=d) (h:change t k v=some u) :
    read u k=some v := by simp [change_read hf hk hk h]

theorem read_other (hf:Full d t) (hk:k.length=d) (hj:j.length=d)
    (h:change t k v=some u) (hne:j≠k) : read u j=read t j := by simp [change_read hf hk hj h,hne]

def update (f : Key → Option α) (k:Key) (v:α) : Key→Option α :=
  fun j=>if j=k then some v else f j

theorem functional_update (hf:Full d t) (hk:k.length=d) (h:change t k v=some u) :
    ∀ j, j.length=d → read u j = update (read t) k v j := fun _ hj=>change_read hf hk hj h

theorem read_zeros (d:Nat) (v:α) (k:Key) (hk:k.length=d) : read (zeros d v) k=some v := by
  induction d generalizing k with
  | zero=>have h:k=[]:=List.length_eq_zero_iff.1 hk;subst k;rw [zeros,read]
  | succ d ih=>
    cases k with
    | nil=>simp at hk
    | cons i is=>
      have h:is.length=d:=by simp at hk;omega
      rw [zeros,read]
      rcases digits i with rfl|rfl|rfl|rfl <;> simp [select,ih _ h]

end Table14
