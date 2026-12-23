import Prefix
/- Reviewer's own Lean proofs, card 0238, part C (PROPOSED until read by somebody else): ExactlyOne from a premise that a
   program can test. `admitted n s` is a Bool; n is only a depth bound for walking the written sites. Core's `next` is used as it is. -/
namespace LoomTrial
namespace Two
open Card0238

/-! ### The premise -/
def kidsCost (f : Site → Option Nat) : List Site → Option Nat
  | [] => some 0
  | x::xs => match f x, kidsCost f xs with | some a, some t => some (a+1+t) | _, _ => none
/-- structural cost of a site, `none` if something does not resolve or the walk is deeper than the bound -/
def cost (s : Start) (d : Definition) : Nat → List String → Site → Option Nat
  | 0, _, _ => none
  | n+1, sc, x => match find x d.sites with
    | none => none
    | some (.literal l) => if (find l s.catalogue).isSome then some 1 else none
    | some (.localRef b) => if b ∈ sc then some 1 else none
    | some (.binding b i e) => match cost s d n sc i, cost s d n (b::sc) e with | some a, some c => some (3+a+c) | _, _ => none
    | some (.call _ cs) => (kidsCost (cost s d n sc) cs).map (3 + ·)
    | some (.makeTuple cs) => (kidsCost (cost s d n sc) cs).map (2 + ·)
    | some (.getField a b) => (kidsCost (cost s d n sc) [a,b]).map (2 + ·)
    | some (.getLength a) => (kidsCost (cost s d n sc) [a]).map (2 + ·)
    | some (.add a b) => (kidsCost (cost s d n sc) [a,b]).map (2 + ·)
    | some (.sub a b) => (kidsCost (cost s d n sc) [a,b]).map (2 + ·)
def named (K : List (VName × Key)) (n : VName) : Prop := (find n K).isSome = true
instance (K n) : Decidable (named K n) := inferInstanceAs (Decidable (_ = true))
def keyOK (K : List (VName × Key)) : Key → Prop | .tuple fs => ∀ f ∈ fs, named K f | _ => True
instance (K k) : Decidable (keyOK K k) := by cases k <;> unfold keyOK <;> infer_instance
def Admitted (n : Nat) (s : Start) : Prop :=
  s.grounds = [] ∧ arities s = true ∧ named s.seeds s.offered ∧ named s.seeds s.noneName ∧
  (∀ p ∈ s.catalogue, named s.seeds p.2) ∧ (∀ p ∈ s.seeds, keyOK s.seeds p.2) ∧
  (∀ p ∈ s.defs, (cost s p.2 n p.2.parameters p.2.root).isSome = true)
instance (n s) : Decidable (Admitted n s) := by unfold Admitted; infer_instance

/-! ### Lookups -/
theorem find_mem {α β} [DecidableEq α] {k : α} {v : β} : ∀ {l : List (α × β)}, find k l = some v → (k,v) ∈ l
  | (x,w)::l, h => by
    unfold find at h; split at h
    · next e => cases h; subst e; exact .head _
    · exact .tail _ (find_mem h)
theorem named_cons {K : List (VName × Key)} {n m : VName} {k : Key} (h : named K n) : named ((m,k)::K) n := by
  unfold named find; split
  · rfl
  · exact h
theorem findKey_named {k : Key} {n : VName} : ∀ {K : List (VName × Key)}, findKey k K = some n → named K n
  | (m,x)::K, h => by
    unfold findKey at h; split at h
    · cases h; simp [named, find]
    · exact named_cons (findKey_named h)
def KeysOK (K : List (VName × Key)) : Prop := ∀ p ∈ K, keyOK K p.2
theorem keyOK_mono {K K' : List (VName × Key)} (h : ∀ n, named K n → named K' n) {k : Key} (o : keyOK K k) : keyOK K' k := by
  cases k <;> first | trivial | exact fun f hf => h f (o f hf)

/-! ### What a paid quote leaves behind -/
def EffOK (K K' : List (VName × Key)) : Effect → Option VName → Prop
  | .select x, v => v = some x ∧ K' = K
  | .bind _, _ => K' = K
  | .form k, v => ∃ y, v = some y ∧ ((K' = K ∧ named K y) ∨ K' = (y,k)::K)
def PaidOK (S : State) (ns : List Nat) (e : Effect) (r : QResult) : Prop :=
  (∃ t, r.ending = .stopped t) ∨ ∃ v, r.ending = .paid (S.paid+1) v ∧ r.state.paid = S.paid+1 ∧ r.state.assigned = S.assigned ++ ns ∧
    r.state.remaining.w < S.remaining.w ∧ EffOK S.keys r.state.keys e v
theorem settled_paid {start : Start} {S s : State} {ns : List Nat} {q : Pair} {row : Row} {l : Locus} {v : Option VName} {e : Effect}
    (h1 : s.paid = S.paid) (h2 : s.assigned = S.assigned ++ ns) (h3 : s.remaining = S.remaining) (h4 : EffOK S.keys s.keys e v)
    (hw : 0 < q.w) (hq : q.w ≤ S.remaining.w) :
    let t := settle q s
    let t' := if isSelected start l then {t with sample := some ⟨q,t.remaining⟩} else t
    PaidOK S ns e (match hook start l .commit with
      | some cause => publishStop t' row (.host .commit cause)
      | none => (⟨{t' with log := t'.log ++ [LogLine.event row]},.paid t'.paid v⟩ : QResult)) := by
  intro t t'
  have a1 : t'.paid = S.paid+1 := by simp only [t', t]; split <;> simp [settle, h1]
  have a2 : t'.assigned = S.assigned ++ ns := by simp only [t', t]; split <;> simp [settle, h2]
  have a3 : t'.remaining.w = S.remaining.w - q.w := by simp only [t', t]; split <;> simp [settle, minus, h3]
  have a4 : t'.keys = s.keys := by simp only [t', t]; split <;> simp [settle]
  split
  · exact .inl ⟨_, rfl⟩
  · exact .inr ⟨v, by rw [← a1], a1, a2, by dsimp only; omega, by dsimp only; rw [a4]; exact h4⟩
theorem settleStage_paid {start : Start} {S s : State} {ns : List Nat} {r : Row} {q : Pair} {e : Effect}
    (h1 : s.paid = S.paid) (h2 : s.assigned = S.assigned ++ ns) (h3 : s.remaining = S.remaining) (h4 : s.keys = S.keys)
    (hw : 0 < q.w) (hq : q.w ≤ S.remaining.w) : PaidOK S ns e (settleStage s r q e start) := by
  cases e with
  | select n => exact settled_paid h1 h2 h3 ⟨rfl, h4⟩ hw hq
  | bind n => exact settled_paid h1 h2 h3 h4 hw hq
  | form k =>
    have : ∀ y : VName × Bool × State, y = intern k s → y.2.2.paid = S.paid ∧ y.2.2.assigned = S.assigned ++ ns ∧ y.2.2.remaining = S.remaining ∧
        EffOK S.keys y.2.2.keys (.form k) (some y.1) := by
      intro y e; subst e; unfold intern; split
      · next e => exact ⟨h1, h2, h3, _, rfl, .inl ⟨h4, by rw [← h4]; exact findKey_named e⟩⟩
      · exact ⟨h1, h2, h3, _, rfl, .inr (by dsimp only; rw [h4])⟩
    obtain ⟨b1, b2, b3, b4⟩ := this _ rfl
    exact settled_paid b1 b2 b3 b4 hw hq
theorem fullHold_paid {start : Start} {S s : State} {ns : List Nat} {r : Row} {q : Pair} {e : Effect} {f g} (hf : f () = some e)
    (h1 : s.paid = S.paid) (h2 : s.assigned = S.assigned ++ ns) (h3 : s.remaining = S.remaining) (h4 : s.keys = S.keys)
    (hw : 0 < q.w) (hq : q.w ≤ S.remaining.w) : PaidOK S ns e (fullHold start s r q f g) := by
  unfold fullHold; dsimp only; split
  · exact .inl ⟨_, rfl⟩
  · rw [hf]; exact settleStage_paid h1 h2 h3 h4 hw hq
/-- the tariff asks for work, and a sized one forms a natural -/
def TarOK (p : Spec) (e : Effect) : Prop := p.stage () = some e ∧ match p.tariff with
  | .known q _ => 0 < q.w | .sized w .. => 0 < w ∧ ∃ n, e = .form (.natural n)
theorem priceEvent_paid {start : Start} {S s : State} {ns : List Nat} {r : Row} {p : Spec} {e : Effect} (ht : TarOK p e)
    (h1 : s.paid = S.paid) (h2 : s.assigned = S.assigned ++ ns) (h3 : s.remaining = S.remaining) (h4 : s.keys = S.keys) :
    PaidOK S ns e (priceEvent start s r p) := by
  obtain ⟨hs, ht⟩ := ht
  unfold priceEvent; dsimp only
  cases e0 : p.tariff with
  | known q pc =>
    rw [e0] at ht; dsimp only at ht ⊢
    split
    · exact .inl ⟨_, rfl⟩
    · split
      · exact .inl ⟨_, rfl⟩
      · next c _ => exact fullHold_paid hs h1 h2 h3 h4 ht (by simp only [minus, h3] at c; omega)
  | sized w lo hi sh te =>
    rw [e0] at ht; dsimp only at ht ⊢
    obtain ⟨hw, n, rfl⟩ := ht
    split
    · exact .inl ⟨_, rfl⟩
    · next c =>
      rw [hs]; dsimp only; split
      · exact .inl ⟨_, rfl⟩
      · exact fullHold_paid rfl h1 h2 h3 h4 hw (by rw [h3] at c; dsimp only; omega)

theorem distinct_iff : ∀ {l : List Nat}, l.Nodup → distinct l = true
  | [], _ => rfl
  | x::l, h => by
    rw [List.nodup_cons] at h
    simp only [distinct, distinct_iff h.2, Bool.and_true, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not]; exact h.1
theorem ready_ok {s : State} {xs : List Nat} (h : xs.Nodup) (h2 : ∀ o ∈ xs, 0 < o ∧ o ≤ s.paid ∧ o ∉ s.assigned) : readyOrigins s xs = true := by
  simp only [readyOrigins, distinct_iff h, Bool.true_and, List.all_eq_true, Bool.and_eq_true, decide_eq_true_eq, Bool.not_eq_true', List.contains_eq_mem, decide_eq_false_iff_not]
  exact fun o ho => ⟨⟨(h2 o ho).1, (h2 o ho).2.1⟩, (h2 o ho).2.2⟩
theorem origins_of (xs : List Obtained) : (xs.map operand).filterMap (fun x => x.origin) = xs.map (·.origin) := by
  induction xs with
  | nil => rfl
  | cons x xs ih => simp only [List.map_cons, List.filterMap_cons, operand] at *; rw [ih]
theorem Q_paid {start : Start} {m : Machine} {c site} {p : Spec} {e : Effect} (ht : TarOK p e) (ha : p.assign = false) :
    PaidOK m.st [] e (Q start m c site p) := by
  unfold Q; dsimp only; split
  · exact .inl ⟨_, rfl⟩
  · rw [ha]; exact priceEvent_paid ht rfl (by simp [siteVisit]) rfl rfl
theorem Q_paid_assign {start : Start} {m : Machine} {c site} {p : Spec} {e : Effect} {xs : List Obtained} (ht : TarOK p e) (ha : p.assign = true)
    (ho : p.operands = xs.map operand) (hn : (xs.map (·.origin)).Nodup) (h2 : ∀ o ∈ xs.map (·.origin), 0 < o ∧ o ≤ m.st.paid ∧ o ∉ m.st.assigned) :
    PaidOK m.st (xs.map (·.origin)) e (Q start m c site p) := by
  unfold Q; dsimp only; split
  · exact .inl ⟨_, rfl⟩
  · rw [ha, ho, origins_of]
    have : readyOrigins (siteVisit ⟨c.defId,site⟩ m.st).2 (xs.map (·.origin)) = true := ready_ok hn h2
    rw [this]
    simp only [List.length_map, bne_self_eq_false, Bool.not_true, Bool.or_self, Bool.false_eq_true, if_false, if_true]
    exact priceEvent_paid ht rfl rfl rfl rfl

/-! ### The invariant -/
section
variable (s : Start)
def Ok (d : Definition) (sc : List String) (x : Site) (e : Nat) : Prop := ∃ n, cost s d n sc x = some e
def AllOk (d : Definition) (sc : List String) (xs : List Site) (t : Nat) : Prop := ∃ n, kidsCost (cost s d n sc) xs = some t
def rd : CollectOp → Nat | .call _ => 2 | _ => 1
def arOK : CollectOp → Nat → Prop
  | .call t, n => ∃ g, find t s.defs = some g ∧ g.parameters.length = n ∧ 0 < n
  | .tuple, _ => True | .get, n => n = 2 | .length, n => n = 1 | .add, n => n = 2 | .sub, n => n = 2
def CtxOK (K : List (VName × Key)) (c : Context) (d : Definition) : Prop := find c.defId s.defs = some d ∧ ∀ p ∈ c.env, named K p.2
def scope (c : Context) : List String := c.env.map (·.1)
def Vals (K : List (VName × Key)) (xs : List Obtained) : Prop := ∀ v ∈ xs, named K v.name
def CtlOK (K : List (VName × Key)) : Control → Nat → Prop
  | .entry, a => a = 1
  | .eval c x, a => ∃ d, CtxOK s K c d ∧ Ok s d (scope c) x a
  | .ready _ _ k xs, a => Vals K xs ∧ arOK s k xs.length ∧ a = rd k
  | .ret v, a => named K v.name ∧ a = 0
  | _, _ => False
def FrOK (K : List (VName × Key)) : Frame → Nat → Prop
  | .collect c _ k done rest, a => ∃ d t, CtxOK s K c d ∧ Vals K done ∧ arOK s k (done.length+1+rest.length) ∧ AllOk s d (scope c) rest t ∧ a = 1+t+rd k
  | .initLet c _ b body, a => ∃ d e, CtxOK s K c d ∧ Ok s d (b::scope c) body e ∧ a = 2+e
  | .bodyLet .., a => a = 1
  | .callee .., a => a = 1
def StOK (K : List (VName × Key)) : List Frame → Nat → Prop
  | [], b => b = 0
  | f::fs, b => ∃ x y, FrOK s K f x ∧ StOK K fs y ∧ b = x+y
def EffIn (K : List (VName × Key)) : Effect → Prop | .select x => named K x | .bind _ => False | .form k => keyOK K k
def ctlO : Control → List Nat | .ready _ _ _ xs => xs.map (·.origin) | .ret v => [v.origin] | _ => []
def frO : Frame → List Nat | .collect _ _ _ done _ => done.map (·.origin) | .callee _ _ o _ => [o] | _ => []
def live (m : Machine) : List Nat := ctlO m.ctrl ++ m.stack.flatMap frO
def OrOK (S : State) (l : List Nat) : Prop := l.Nodup ∧ (∀ o ∈ l, 0 < o ∧ o ≤ S.paid ∧ o ∉ S.assigned) ∧ ∀ a ∈ S.assigned, a ≤ S.paid
structure Good (m : Machine) (a b : Nat) : Prop where
  ks : KeysOK m.st.keys
  off : named m.st.keys s.offered
  non : named m.st.keys s.noneName
  cat : ∀ p ∈ s.catalogue, named m.st.keys p.2
  ctl : CtlOK s m.st.keys m.ctrl a
  stk : StOK s m.st.keys m.stack b
  ori : OrOK m.st (live m)
variable {s}
theorem CtxOK.mono {K K'} (h : ∀ n, named K n → named K' n) {c d} (x : CtxOK s K c d) : CtxOK s K' c d := ⟨x.1, fun p hp => h _ (x.2 p hp)⟩
theorem StOK.mono {K K'} (h : ∀ n, named K n → named K' n) : ∀ {fs b}, StOK s K fs b → StOK s K' fs b
  | [], _, x => x
  | f::_, _, ⟨x, y, hf, hs, e⟩ => ⟨x, y, (by
      cases f with
      | collect => obtain ⟨d, t, h1, h2, h3⟩ := hf; exact ⟨d, t, h1.mono h, fun v hv => h _ (h2 v hv), h3⟩
      | initLet => obtain ⟨d, e, h1, h3⟩ := hf; exact ⟨d, e, h1.mono h, h3⟩
      | bodyLet => exact hf
      | callee => exact hf), StOK.mono h hs, e⟩

/-- one step: a semantic end, or a silent step that lowers the debt, or a paid step that adds at most B to it -/
def StepOK (s : Start) (B : Nat) (m m' : Machine) (a b : Nat) : Prop :=
  semanticFinal m'.ctrl = true ∨ ∃ a' b', Good s m' a' b' ∧
    ((m'.st.remaining.w = m.st.remaining.w ∧ a'+b' < a+b) ∨ (m'.st.remaining.w < m.st.remaining.w ∧ a'+b' ≤ a+b+B))

theorem semantic_final {c : Control} (h : semanticFinal c = true) : final c = true := by cases c <;> simp_all [semanticFinal, final]

/-- a paid read, formation or selection hands its value on -/
theorem selected_step {B a b : Nat} {m : Machine} {q : QResult} {xs : List Nat} {e : Effect} (hg : Good s m a b)
    (hl : live m = xs ++ m.stack.flatMap frO) (hq : PaidOK m.st [] e q)
    (he : EffIn m.st.keys e) :
    StepOK s B m (selectedResult m q) a b := by
  rcases hq with ⟨t, ht⟩ | ⟨v, h1, h2, h3, h4, h5⟩
  · left; unfold selectedResult afterQ; rw [ht]; rfl
  · right
    have ho := hg.ori; rw [hl] at ho
    have key : ∃ y, v = some y ∧ named q.state.keys y ∧ KeysOK q.state.keys ∧ ∀ n, named m.st.keys n → named q.state.keys n := by
      cases e with
      | select x => obtain ⟨e1, e2⟩ := h5; exact ⟨x, e1, by rw [e2]; exact he, by rw [e2]; exact hg.ks, by rw [e2]; exact fun _ => id⟩
      | bind _ => exact he.elim
      | form k =>
        obtain ⟨y, e1, ⟨e2, e3⟩ | e2⟩ := h5
        · exact ⟨y, e1, by rw [e2]; exact e3, by rw [e2]; exact hg.ks, by rw [e2]; exact fun _ => id⟩
        · refine ⟨y, e1, by rw [e2]; simp [named, find], ?_, by rw [e2]; exact fun _ => named_cons⟩
          rw [e2]; intro p hp
          have : keyOK m.st.keys p.2 := by cases hp with | head => exact he | tail _ hp => exact hg.ks p hp
          exact keyOK_mono (fun _ => named_cons) this
    obtain ⟨y, rfl, k1, k2, k3⟩ := key
    refine ⟨0, b, ?_, .inr ⟨?_, by omega⟩⟩
    · unfold selectedResult afterQ; rw [h1]
      refine ⟨k2, k3 _ hg.off, k3 _ hg.non, fun p hp => k3 _ (hg.cat p hp), ⟨k1, rfl⟩, hg.stk.mono k3, ?_⟩
      obtain ⟨o1, o2, o3⟩ := ho
      have o1' := (List.nodup_append.1 o1).2.1
      refine ⟨?_, ?_, ?_⟩
      · show ((m.st.paid+1) :: m.stack.flatMap frO).Nodup
        rw [List.nodup_cons]; refine ⟨fun h => ?_, o1'⟩
        have := (o2 _ (List.mem_append_right _ h)).2.1; omega
      · intro o ho
        have ho : o ∈ ((m.st.paid+1) :: m.stack.flatMap frO) := ho
        show 0 < o ∧ o ≤ q.state.paid ∧ o ∉ q.state.assigned
        rw [h2, h3, List.append_nil]
        cases ho with
        | head => exact ⟨by omega, by omega, fun h => by have := o3 _ h; omega⟩
        | tail _ ho => have := o2 o (List.mem_append_right _ ho); exact ⟨this.1, by omega, this.2.2⟩
      · show ∀ a ∈ q.state.assigned, a ≤ q.state.paid
        rw [h2, h3, List.append_nil]; exact fun a ha => Nat.le_succ_of_le (o3 a ha)
    · unfold selectedResult afterQ; rw [h1]; exact h4

theorem mapM_len {K : List (VName × Key)} : ∀ {xs : List Obtained}, Vals K xs → ∃ ks, xs.mapM (fun x => find x.name K) = some ks ∧ ks.length = xs.length ∧
    ∀ k ∈ ks, ∃ n, (n,k) ∈ K
  | [], _ => ⟨[], rfl, rfl, by simp⟩
  | x::xs, h => by
    obtain ⟨ks, h1, h2, h3⟩ := mapM_len (xs := xs) fun v hv => h v (.tail _ hv)
    obtain ⟨k, hk⟩ := Option.isSome_iff_exists.1 (h x (.head _))
    refine ⟨k::ks, by simp [List.mapM_cons, hk, h1], by simp [h2], ?_⟩
    intro j hj; cases hj with
    | head => exact ⟨_, find_mem hk⟩
    | tail _ hj => exact h3 j hj
theorem atName_mem : ∀ {l : List VName} {n : Nat} {x : VName}, atName l n = some x → x ∈ l
  | _::_, 0, _, h => by cases h; exact .head _
  | _::_, _+1, _, h => .tail _ (atName_mem h)

/-- what the arity check gives for a written call -/
theorem arity_call (ha : arities s = true) {f x : String} {d : Definition} {t : String} {cs : List Site} (hd : find f s.defs = some d)
    (hx : find x d.sites = some (.call t cs)) : arOK s (.call t) cs.length := by
  unfold arities at ha; split at ha
  · cases ha
  · simp only [Bool.and_eq_true, List.all_eq_true] at ha
    have h2 := (ha.2 _ (find_mem hd)).2 _ (find_mem hx)
    dsimp only at h2; split at h2
    · cases h2
    · next g hg => exact ⟨g, hg, by simpa using (of_decide_eq_true h2).symm, by
        have := of_decide_eq_true (ha.2 _ (find_mem hg)).1
        have e : cs.length = g.parameters.length := of_decide_eq_true h2
        rw [e]; exact this⟩
end

set_option maxHeartbeats 4000000 in
theorem next_good {s : Start} {B : Nat} (ha : arities s = true)
    (hB : ∀ f d, find f s.defs = some d → ∃ e, Ok s d d.parameters d.root e ∧ e ≤ B)
    {m : Machine} {a b : Nat} (hg : Good s m a b) : StepOK s B m (next s m) a b := by
  obtain ⟨S, ct, fs⟩ := m
  have hgg := hg
  obtain ⟨ks, off, non, cat, ctl, stk, o1, o2, o3⟩ := hg
  dsimp only at ks off non cat ctl stk o2 o3
  -- silent steps: same keys, paid, assigned; only the live list has to be a sub-list up to order
  have silent : ∀ {S' c' fs' a' b'}, S'.keys = S.keys → S'.paid = S.paid → S'.assigned = S.assigned → S'.remaining = S.remaining →
      CtlOK s S.keys c' a' → StOK s S.keys fs' b' → a'+b' < a+b → (live ⟨S',c',fs'⟩).Nodup → (∀ o ∈ live ⟨S',c',fs'⟩, o ∈ live ⟨S,ct,fs⟩) →
      StepOK s B ⟨S,ct,fs⟩ ⟨S',c',fs'⟩ a b := by
    intro S' c' fs' a' b' e1 e2 e3 e4 h1 h2 h3 h4 h5
    refine .inr ⟨a', b', ⟨?_, ?_, ?_, ?_, ?_, ?_, h4, ?_, ?_⟩, .inl ⟨by dsimp only; rw [e4], h3⟩⟩ <;> dsimp only <;> try rw [e1]
    · exact ks
    · exact off
    · exact non
    · exact cat
    · exact h1
    · exact h2
    · rw [e2, e3]; exact fun o ho => o2 o (h5 o ho)
    · rw [e2, e3]; exact o3
  cases ct with
  | cut => exact ctl.elim
  | returned => exact ctl.elim
  | preEntry => exact ctl.elim
  | outside => exact ctl.elim
  | entry =>
    have ha' := ha
    unfold arities at ha'
    unfold next entry; dsimp only
    split at ha'
    · cases ha'
    · next d hd =>
      rw [hd]; dsimp only
      have hp : d.parameters.length = 1 := by
        simp only [Bool.and_eq_true] at ha'; exact of_decide_eq_true ha'.1
      match hps : d.parameters, hp with
      | [p], _ =>
        dsimp only
        have hq := Q_paid (start := s) (m := ⟨S,.entry,fs⟩) (c := ⟨s.top,1,[(p,s.offered)]⟩) (site := "entry") (e := .bind [(p,s.offered)])
          (p := {op := "entry", operands := [⟨s.offered,none⟩], tariff := .known ⟨1,0⟩ false, stage := fun _ => some (.bind [(p,s.offered)])}) ⟨rfl, Nat.one_pos⟩ rfl
        rcases hq with ⟨t, ht⟩ | ⟨v, h1, h2, h3, h4, h5⟩
        · left; unfold afterQ; rw [ht]; rfl
        · right
          have h5 : _ = S.keys := h5
          have h2 : _ = S.paid+1 := h2
          obtain ⟨e, he, hle⟩ := hB _ _ hd
          unfold afterQ; rw [h1]; dsimp only
          refine ⟨e, b, ⟨?_, ?_, ?_, ?_, ?_, ?_, o1, ?_, ?_⟩, .inr ⟨h4, by omega⟩⟩ <;> dsimp only <;> try rw [h5]
          · exact ks
          · exact off
          · exact non
          · exact cat
          · exact ⟨d, ⟨hd, by intro x hx; cases hx with | head => exact off | tail _ h => cases h⟩, by rw [hps] at he; exact he⟩
          · exact stk
          · rw [h2, h3, List.append_nil]; exact fun o ho => ⟨(o2 o ho).1, Nat.le_succ_of_le (o2 o ho).2.1, (o2 o ho).2.2⟩
          · rw [h2, h3, List.append_nil]; exact fun o ho => Nat.le_succ_of_le (o3 o ho)
  | ret v =>
    obtain ⟨hv, rfl⟩ := ctl
    have o1 : (v.origin :: fs.flatMap frO).Nodup := o1
    cases fs with
    | nil => exact .inl rfl
    | cons f fs =>
      obtain ⟨x, y, hf, hs, rfl⟩ := stk
      cases f with
      | collect c site k done rest =>
        obtain ⟨d, t, hc, hd, har, hr, rfl⟩ := hf
        have vals : Vals S.keys (done ++ [v]) := by
          intro w hw; rcases List.mem_append.1 hw with h | h
          · exact hd w h
          · cases h with | head => exact hv | tail _ h => cases h
        have perm : ((done ++ [v]).map (·.origin) ++ fs.flatMap frO).Perm (v.origin :: (done.map (·.origin) ++ fs.flatMap frO)) := by
          simp only [List.map_append, List.map_cons, List.map_nil, List.append_assoc, List.singleton_append]; exact List.perm_middle
        cases rest with
        | nil =>
          obtain ⟨n, hn⟩ := hr; cases hn
          refine silent (a' := rd k) (b' := y) rfl rfl rfl rfl ⟨vals, by simpa using har, rfl⟩ hs (by omega) (perm.nodup_iff.2 (by simpa [frO] using o1)) ?_
          intro o ho; have := perm.mem_iff.1 ho; simpa [live, ctlO, frO] using this
        | cons r rest =>
          obtain ⟨n, hn⟩ := hr
          unfold kidsCost at hn; split at hn
          · next e u he hu =>
            cases hn
            refine silent (a' := e) (b' := (1+u+rd k)+y) rfl rfl rfl rfl ⟨d, hc, n, he⟩
              ⟨_, _, ⟨d, u, hc, vals, by simpa [Nat.add_assoc, Nat.add_comm, Nat.add_left_comm] using har, ⟨n, hu⟩, rfl⟩, hs, rfl⟩ (by omega) (perm.nodup_iff.2 (by simpa [frO] using o1)) ?_
            intro o ho; have := perm.mem_iff.1 ho; simpa [live, ctlO, frO] using this
          · cases hn
      | initLet c site bd body =>
        obtain ⟨d, e, hc, he, rfl⟩ := hf
        refine silent (S' := {S with log := _}) (a' := e) (b' := 1+y) rfl rfl rfl rfl ⟨d, ⟨hc.1, ?_⟩, he⟩ ⟨1, y, rfl, hs, rfl⟩ (by omega) ?_ ?_
        · intro p hp; cases hp with | head => exact hv | tail _ h => exact hc.2 p h
        · simpa [live, ctlO, frO] using (List.nodup_cons.1 o1).2
        · intro o ho; simp [live, ctlO, frO] at ho ⊢; exact .inr ho
      | bodyLet c site w =>
        have hf : x = 1 := hf
        exact silent (a' := 0) (b' := y) rfl rfl rfl rfl ⟨hv, rfl⟩ hs (by omega) (by simpa [live, ctlO, frO] using o1) (by intro o ho; simpa [live, ctlO, frO] using ho)
      | callee c site o ac =>
        have hf : x = 1 := hf
        refine silent (a' := 0) (b' := y) rfl rfl rfl rfl ⟨hv, rfl⟩ hs (by omega) ?_ ?_
        · exact (List.nodup_cons.1 o1).2
        · intro p hp; exact List.mem_cons_of_mem _ hp
  | ready c site k xs =>
    obtain ⟨hv, har, rfl⟩ := ctl
    have ho := List.nodup_append.1 (show (xs.map (·.origin) ++ fs.flatMap frO).Nodup from o1)
    unfold next applyOp; dsimp only
    split
    · next t =>
      obtain ⟨g, hd, hl, hpos⟩ := har
      unfold call; rw [hd]; dsimp only; rw [if_pos ⟨hl, hpos⟩]
      have hq := Q_paid_assign (start := s) (m := ⟨S,.ready c site (.call t) xs,fs⟩) (c := c) (site := site) (xs := xs) (e := .bind (g.parameters.zip (xs.map Obtained.name)))
        (p := {op := "call", operands := xs.map operand, source := some t, assign := true, tariff := .known ⟨1,0⟩ false,
               stage := fun _ => some (.bind (g.parameters.zip (xs.map Obtained.name)))}) ⟨rfl, Nat.one_pos⟩ rfl rfl ho.1
        (fun o h => o2 o (List.mem_append_left _ h))
      rcases hq with ⟨q, ht⟩ | ⟨v, h1, h2, h3, h4, h5⟩
      · left; unfold afterQ; rw [ht]; rfl
      · right
        have h5 : _ = S.keys := h5
        have h2 : _ = S.paid+1 := h2
        obtain ⟨e, he, hle⟩ := hB _ _ hd
        unfold afterQ; rw [h1]; dsimp only
        refine ⟨e, 1+b, ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩, .inr ⟨h4, by simp only [rd]; omega⟩⟩ <;> dsimp only <;> try rw [h5]
        · exact ks
        · exact off
        · exact non
        · exact cat
        · refine ⟨g, ⟨hd, ?_⟩, ?_⟩
          · intro p hp
            obtain ⟨w, hw, e⟩ := List.mem_map.1 (List.of_mem_zip hp).2
            rw [← e]; exact hv w hw
          · have : ∀ ac, scope ⟨t, ac, g.parameters.zip (xs.map Obtained.name)⟩ = g.parameters := fun _ => List.map_fst_zip (by simp; omega)
            rw [this]; exact he
        · exact ⟨1, b, rfl, stk, rfl⟩
        · show ((S.paid+1) :: fs.flatMap frO).Nodup
          rw [List.nodup_cons]; refine ⟨fun h => ?_, ho.2.1⟩
          have := (o2 _ (List.mem_append_right _ h)).2.1; omega
        · intro o hm
          have hm : o ∈ ((S.paid+1) :: fs.flatMap frO) := hm
          rw [h2, h3, List.mem_append]
          cases hm with
          | head =>
            refine ⟨by omega, by omega, fun h => ?_⟩
            rcases h with h | h
            · have := o3 _ h; omega
            · have := (o2 _ (List.mem_append_left _ h)).2.1; omega
          | tail _ hm =>
            have h7 := o2 o (List.mem_append_right _ hm)
            refine ⟨h7.1, by omega, fun h => ?_⟩
            rcases h with h | h
            · exact h7.2.2 h
            · exact ho.2.2 o h o hm rfl
        · rw [h2, h3]; intro o hm
          rcases List.mem_append.1 hm with h | h
          · exact Nat.le_succ_of_le (o3 _ h)
          · exact Nat.le_succ_of_le (o2 _ (List.mem_append_left _ h)).2.1
    · next hk =>
      obtain ⟨ky, e1, e2, e3⟩ := mapM_len hv
      have kk : ∀ k ∈ ky, keyOK S.keys k := fun k h => by obtain ⟨n, hn⟩ := e3 k h; exact ks _ hn
      have go : ∀ (p : Spec) (e : Effect), TarOK p e → p.assign = false →
          EffIn S.keys e →
          StepOK s B ⟨S,.ready c site k xs,fs⟩ (selectedResult ⟨S,.ready c site k xs,fs⟩ (Q s ⟨S,.ready c site k xs,fs⟩ c site p)) (rd k) b :=
        fun p e h1 h2 h3 => selected_step (xs := xs.map (·.origin)) hgg rfl (Q_paid h1 h2) h3
      have hvk : valueKeys S xs = some ky := e1
      rw [hvk]; dsimp only
      have wrong : ∀ nm x y, StepOK s B ⟨S,.ready c site k xs,fs⟩ (selectedResult ⟨S,.ready c site k xs,fs⟩ (Q s ⟨S,.ready c site k xs,fs⟩ c site (wrongKind s nm xs x y))) (rd k) b :=
        fun nm x y => go _ (.select s.noneName) ⟨rfl, Nat.succ_pos _⟩ rfl non
      cases k with
      | call t => exact (hk t rfl).elim
      | tuple =>
        refine go (tupleRule xs ky) (.form (.tuple (xs.map Obtained.name))) ⟨rfl, Nat.succ_pos _⟩ rfl ?_
        intro f hf; obtain ⟨w, hw, e⟩ := List.mem_map.1 hf; rw [← e]; exact hv w hw
      | get =>
        have har : xs.length = 2 := har
        match ky, e2, kk with
        | [t, i], _, kk =>
          refine go (getRule s xs t i) _ ⟨rfl, Nat.succ_pos _⟩ rfl ?_
          cases t with
          | natural => exact non
          | choice => exact non
          | tuple fields => cases i with
            | tuple => exact non
            | choice => exact non
            | natural n =>
              show named S.keys (if _ then _ else if _ then _ else _)
              split
              · exact non
              · split
                · cases e : atName fields n with
                  | none => exact non
                  | some x => exact kk _ (.head _) x (atName_mem e)
                · exact non
        | [], e2, _ => simp at e2; omega
        | [_], e2, _ => simp at e2; omega
        | _::_::_::_, e2, _ => simp at e2; omega
      | length =>
        have har : xs.length = 1 := har
        match ky, e2 with
        | [t], _ =>
          cases t with
          | tuple fields => exact go (lengthRule s xs (.tuple fields)) (.form (.natural fields.length)) ⟨rfl, by simp [lengthRule]; omega⟩ rfl trivial
          | natural n => exact go (lengthRule s xs (.natural n)) (.select s.noneName) ⟨rfl, Nat.succ_pos _⟩ rfl non
          | choice d j x => exact go (lengthRule s xs (.choice d j x)) (.select s.noneName) ⟨rfl, Nat.succ_pos _⟩ rfl non
        | [], e2 => simp at e2; omega
        | _::_::_, e2 => simp at e2; omega
      | add =>
        have har : xs.length = 2 := har
        match ky, e2 with
        | [x, y], _ =>
          cases x <;> cases y <;> first
            | exact wrong _ _ _
            | exact go (naturalAdd xs _ _) (.form (.natural _)) ⟨rfl, by simp only [naturalAdd]; exact ⟨by omega, _, rfl⟩⟩ rfl trivial
        | [], e2 => simp at e2; omega
        | [_], e2 => simp at e2; omega
        | _::_::_::_, e2 => simp at e2; omega
      | sub =>
        have har : xs.length = 2 := har
        match ky, e2 with
        | [x, y], _ =>
          cases x <;> cases y <;> first
            | exact wrong _ _ _
            | exact go (naturalSub xs _ _) (.form (.natural _)) ⟨rfl, by simp only [naturalSub]; exact ⟨by omega, _, rfl⟩⟩ rfl trivial
        | [], e2 => simp at e2; omega
        | [_], e2 => simp at e2; omega
        | _::_::_::_, e2 => simp at e2; omega
  | eval c x =>
    obtain ⟨d, hc, n, hn⟩ := ctl
    have o1 : (fs.flatMap frO).Nodup := o1
    have args_ok : ∀ (k : CollectOp) (cs : List Site) (n t : Nat), kidsCost (cost s d n (scope c)) cs = some t → arOK s k cs.length → rd k + t < a →
        StepOK s B ⟨S,.eval c x,fs⟩ (args ⟨S,.eval c x,fs⟩ c x k cs) a b := by
      intro k cs n t h1 h2 h3
      cases cs with
      | nil =>
        cases h1
        exact silent (a' := rd k) (b' := b) rfl rfl rfl rfl ⟨(by intro v hv; cases hv), h2, rfl⟩ stk (by omega) o1 (fun _ h => h)
      | cons y ys =>
        unfold kidsCost at h1; split at h1
        · next e u he hu =>
          cases h1
          exact silent (a' := e) (b' := (1+u+rd k)+b) rfl rfl rfl rfl ⟨d, hc, n, he⟩
            ⟨_, _, ⟨d, u, hc, (by intro v hv; cases hv), by simpa [Nat.add_comm] using h2, ⟨n, hu⟩, rfl⟩, stk, rfl⟩ (by omega) o1 (fun _ h => h)
        · cases h1
    have read_ok : ∀ kind src nm, (∃ v, nm = some v ∧ named S.keys v) →
        StepOK s B ⟨S,.eval c x,fs⟩ (readRule s ⟨S,.eval c x,fs⟩ c x kind src nm) a b := by
      rintro kind src _ ⟨v, rfl, hv⟩
      exact selected_step (xs := []) (e := .select v) hgg rfl (Q_paid ⟨rfl, Nat.one_pos⟩ rfl) hv
    cases n with
    | zero => cases hn
    | succ n =>
      unfold next; dsimp only
      rw [show (find c.defId s.defs).bind (fun d => find x d.sites) = find x d.sites by rw [hc.1]; rfl]
      unfold cost at hn
      cases hx : find x d.sites with
      | none => rw [hx] at hn; cases hn
      | some op =>
        rw [hx] at hn
        have mp : ∀ {k : CollectOp} {cs : List Site} {w : Nat}, (kidsCost (cost s d n (scope c)) cs).map (w + ·) = some a → rd k < w → arOK s k cs.length →
            StepOK s B ⟨S,.eval c x,fs⟩ (args ⟨S,.eval c x,fs⟩ c x k cs) a b := by
          intro k cs w h h2 h3
          cases e : kidsCost (cost s d n (scope c)) cs with
          | none => rw [e] at h; cases h
          | some t => rw [e] at h; cases h; exact args_ok k cs n t e h3 (by dsimp only; omega)
        cases op with
        | literal l =>
          dsimp only at hn ⊢; split at hn
          · next h => obtain ⟨v, hv⟩ := Option.isSome_iff_exists.1 h; exact read_ok _ _ _ ⟨v, hv, cat _ (find_mem hv)⟩
          · cases hn
        | localRef l =>
          dsimp only at hn ⊢; split at hn
          · next h =>
            have : ∀ env : Env, l ∈ env.map (·.1) → ∃ v, find l env = some v := by
              intro env; induction env with
              | nil => intro h; cases h
              | cons p env ih =>
                intro h; unfold find; split
                · exact ⟨_, rfl⟩
                · next ne => cases h with
                  | head => exact (ne rfl).elim
                  | tail _ h => exact ih h
            obtain ⟨v, hv⟩ := this c.env h
            exact read_ok _ _ _ ⟨v, hv, hc.2 _ (find_mem hv)⟩
          · cases hn
        | binding bd i e =>
          dsimp only at hn ⊢; split at hn
          · next p q h1 h2 =>
            cases hn
            exact silent (a' := p) (b' := (2+q)+b) rfl rfl rfl rfl ⟨d, hc, n, h1⟩ ⟨_, _, ⟨d, q, hc, ⟨n, h2⟩, rfl⟩, stk, rfl⟩ (by omega) o1 (fun _ h => h)
          · cases hn
        | call t cs => exact mp hn (Nat.lt_succ_self 2) (arity_call ha hc.1 hx)
        | makeTuple cs => exact mp (k := .tuple) hn (by decide) trivial
        | getField t i => exact mp (k := .get) hn (by decide) rfl
        | getLength t => exact mp (k := .length) hn (by decide) rfl
        | add t i => exact mp (k := .add) hn (by decide) rfl
        | sub t i => exact mp (k := .sub) hn (by decide) rfl

/-- (B+1) * work + debt bounds the number of steps -/
theorem good_ends {s : Start} {B : Nat} (ha : arities s = true) (hB : ∀ f d, find f s.defs = some d → ∃ e, Ok s d d.parameters d.root e ∧ e ≤ B) :
    ∀ (fuel : Nat) (m : Machine) (a b : Nat), Good s m a b → (B+1)*m.st.remaining.w + (a+b) ≤ fuel → ∃ z, Runs s m z ∧ semanticFinal z.ctrl = true := by
  intro fuel
  induction fuel with
  | zero =>
    intro m a b hg h
    have nf : final m.ctrl = false := by have := hg.ctl; cases e : m.ctrl <;> rw [e] at this <;> first | rfl | exact this.elim
    rcases next_good ha hB hg with h1 | ⟨a', b', _, h2 | h2⟩
    · exact ⟨_, .advance _ _ nf (.halt _ (semantic_final h1)), h1⟩
    · omega
    · have := Nat.mul_le_mul_left (B+1) (Nat.succ_le_of_lt h2.1); rw [Nat.mul_succ] at this; omega
  | succ fuel ih =>
    intro m a b hg h
    have nf : final m.ctrl = false := by have := hg.ctl; cases e : m.ctrl <;> rw [e] at this <;> first | rfl | exact this.elim
    rcases next_good ha hB hg with h1 | ⟨a', b', g, h2⟩
    · exact ⟨_, .advance _ _ nf (.halt _ (semantic_final h1)), h1⟩
    · obtain ⟨z, r, hz⟩ := ih _ a' b' g (by
        rcases h2 with h2 | h2
        · rw [h2.1]; omega
        · have := Nat.mul_le_mul_left (B+1) (Nat.succ_le_of_lt h2.1); rw [Nat.mul_succ] at this; omega)
      exact ⟨z, .advance _ _ nf r, hz⟩

theorem bound_exists (s : Start) (n : Nat) : ∀ (l : List (String × Definition)), (∀ p ∈ l, (cost s p.2 n p.2.parameters p.2.root).isSome = true) →
    ∃ B, ∀ p ∈ l, ∃ e, Ok s p.2 p.2.parameters p.2.root e ∧ e ≤ B
  | [], _ => ⟨0, fun _ h => by cases h⟩
  | p::l, h => by
    obtain ⟨B, hB⟩ := bound_exists s n l fun q hq => h q (.tail _ hq)
    obtain ⟨e, he⟩ := Option.isSome_iff_exists.1 (h p (.head _))
    refine ⟨max e B, fun q hq => ?_⟩
    cases hq with
    | head => exact ⟨e, ⟨n, he⟩, Nat.le_max_left _ _⟩
    | tail _ hq => obtain ⟨e', h1, h2⟩ := hB q hq; exact ⟨e', h1, Nat.le_trans h2 (Nat.le_max_right _ _)⟩

/-- Core 707-709, from a premise that can be tested. The grant is free; recursion is allowed. -/
theorem exactlyOne {n : Nat} {s : Start} (h : Admitted n s) : ExactlyOne s := by
  obtain ⟨h1, h2, h3, h4, h5, h6, h7⟩ := h
  obtain ⟨B, hB⟩ := bound_exists s n s.defs h7
  have hg : Good s (initialMachine s) 1 0 := by
    have : (initialMachine s) = ⟨initialState s, .entry, []⟩ := by simp [initialMachine, h1, h2]
    rw [this]
    exact ⟨h6, h3, h4, h5, rfl, rfl, by simp [live, ctlO], by intro o ho; simp [live, ctlO] at ho, by intro o ho; simp [initialState] at ho⟩
  obtain ⟨z, r, hz⟩ := good_ends h2 (fun f d hd => hB _ (find_mem hd)) _ _ _ _ hg (Nat.le_refl _)
  exact ⟨z, r, hz, fun z' r' => runs_unique s r' r⟩

theorem admitted_grant {n : Nat} {s : Start} (k : Pair) (h : Admitted n s) : Admitted n {s with grant := k} := by
  have : ∀ d m sc x, cost {s with grant := k} d m sc x = cost s d m sc x := by
    intro d m; induction m with
    | zero => intro _ _; rfl
    | succ m ih =>
      intro sc x
      have : ∀ sc, cost {s with grant := k} d m sc = cost s d m sc := fun sc => funext (ih sc)
      unfold cost; simp only [this]
  obtain ⟨h1, h2, h3, h4, h5, h6, h7⟩ := h
  exact ⟨h1, h2, h3, h4, h5, h6, fun p hp => by rw [this]; exact h7 p hp⟩
/-- The larger-grant theorem of Lifting.lean for every admitted start. -/
theorem higherGrantPrefix_admitted {n : Nat} {s : Start} (h : Admitted n s) : HigherGrantPrefix s :=
  higherGrantPrefix s fun k _ => by obtain ⟨z, r, hz, _⟩ := exactlyOne (admitted_grant k h); exact ⟨z, r, hz⟩

/-! ### The premise is met by the ten examples and by an endless recursion, and refuses the two known bad starts -/
theorem ten_admitted : ∀ p ∈ examples, Admitted 9 p.2 := by decide
def endless : Start := makeStart "c" [("c",.call "d" ["a"]),("a",.localRef "d.p")] ⟨1000000,0⟩
theorem endless_admitted : Admitted 9 endless := by decide
theorem bad_refused : ¬ Admitted 9 noSite ∧ ¬ Admitted 9 loop := by decide
/-- Without admission the larger-grant statement is false: at (0,0) the entry is refused, at (9,9) the missing site is reached. -/
theorem higherGrant_needs_admission : ¬ HigherGrantPrefix {noSite with grant := ⟨0,0⟩} := by
  intro h
  have r0 : Runs {noSite with grant := ⟨0,0⟩} (initialMachine {noSite with grant := ⟨0,0⟩}) (next noSite (initialMachine {noSite with grant := ⟨0,0⟩})) :=
    .advance _ _ (by decide) (.halt _ (by decide))
  obtain ⟨z, r, hz, _⟩ := h _ r0 (by decide) ⟨9,9⟩ (by decide) (by decide)
  have r1 : Runs noSite (initialMachine noSite) (next noSite (next noSite (initialMachine noSite))) :=
    .advance _ _ (by decide) (.advance _ _ (by decide) (.halt _ (by decide)))
  have e : z = _ := runs_unique noSite r r1
  rw [e] at hz; exact absurd hz (by decide)
/-- Lifting's RankCert is not weaker than its goal: it can be had from ExactlyOne itself. -/
theorem cert_iff (s : Start) : Nonempty (Card0238.RankCert s) ↔ ExactlyOne s := by
  constructor
  · rintro ⟨c⟩; exact Card0238.exactlyOne_of_cert s c
  · rintro ⟨z, r, hz, _⟩
    have len : ∀ {m n}, Runs s m n → ∃ f, runFor s f m = some n := fun r => runFor_complete s r
    classical
    let P (m : Machine) (f : Nat) : Prop := runFor s f m = some z
    have ex : ∀ m, Runs s m z → ∃ f, P m f ∧ ∀ g, P m g → f ≤ g := by
      intro m rm
      obtain ⟨f, hf⟩ := len rm
      induction f using Nat.strongRecOn with
      | ind f ih =>
        by_cases h : ∃ g, g < f ∧ P m g
        · obtain ⟨g, h1, h2⟩ := h; exact ih g h1 h2
        · exact ⟨f, hf, fun g hg => Nat.le_of_not_lt fun hl => h ⟨g, hl, hg⟩⟩
    refine ⟨{ good := fun m => Runs s m z, rank := fun m => if h : Runs s m z then (ex m h).choose else 0, root := r, terminal := ?_, advance := ?_ }⟩
    · intro m hm hf; have : z = m := runs_unique s hm (.halt m hf); rw [← this]; exact hz
    · intro m hm hf
      have hn : Runs s (next s m) z := by cases hm with | halt _ h => rw [h] at hf; cases hf | advance _ _ _ h => exact h
      refine ⟨hn, ?_⟩
      dsimp only; rw [dif_pos hn, dif_pos hm]
      have h1 := (ex m hm).choose_spec.1
      have h2 := (ex _ hn).choose_spec.2
      generalize (ex m hm).choose = f at h1 ⊢
      cases f with
      | zero => simp [P, runFor, hf] at h1
      | succ f => simp only [P, runFor, hf] at h1; exact Nat.lt_succ_of_le (h2 f h1)
end Two
end LoomTrial
open LoomTrial LoomTrial.Two
#print axioms sufficientGrant
#print axioms higherGrantPrefix
#print axioms anyTwoGrants
#print axioms exactlyOne
#print axioms higherGrantPrefix_admitted
#print axioms ten_admitted
#print axioms cert_iff
#print axioms higherGrant_needs_admission
