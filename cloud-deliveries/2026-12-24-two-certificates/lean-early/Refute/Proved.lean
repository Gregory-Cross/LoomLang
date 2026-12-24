import Shelf4.Refute.Program
import Shelf4.Refute.Meaning
import Shelf4.Back
/-
Program 23: a run that returns 1 got a formula without a solution. For every input, of whatever kind.
-/
namespace LoomE4.Refute
open Back

/-- The clause as a value. -/
def clauseVal (c : Clause) : Value := .tuple [.nat c.1, .nat c.2]
/-- The input: how many entries are clauses of the formula, and the clauses with the steps after them. -/
def input (F : List Clause) (steps : List Value) : Value := .tuple [.nat F.length, .tuple (F.map clauseVal ++ steps)]

/-- The clause that an entry shows, if it shows one, is true. -/
def True_ (a : Nat → Bool) (v : Value) : Prop := ∀ d e, fld v 0 = .nat d → fld v 1 = .nat e → Holds a (d, e)

theorem clauses_yes {T : Value} : ∀ {i : Nat}, program.value 0 [T, .nat i] = some yes → ∀ j, j < i → ∃ c, fld T j = clauseVal c := by
  intro i
  induction i with
  | zero => intro _ j hj; omega
  | succ i ih =>
    intro h
    body val_clauses body_clauses h
    obtain ⟨_, _, e, e', ⟨h0, _⟩ | ⟨_, h⟩⟩ := of_same h yes_ne
    · cases e; cases e'; omega
    clear e e'
    obtain ⟨n, _, e, e', ⟨h0, h⟩ | ⟨_, h⟩⟩ := of_same h yes_ne
    · cases e'; subst h0
      obtain ⟨vs, hv, hl⟩ := length_nat.1 e
      obtain ⟨u, w, rfl⟩ : ∃ u w, vs = [u, w] := by
        rcases vs with _ | ⟨u, _ | ⟨w, _ | ⟨z, vs⟩⟩⟩ <;> simp at hl
        exact ⟨u, w, rfl⟩
      obtain ⟨_, _, e1, _, ⟨_, h⟩ | ⟨_, h⟩⟩ := of_less h yes_ne
      · exact absurd (Option.some.inj h).symm yes_ne_no
      obtain ⟨a, b, ha, hb⟩ := of_op (by decide) (by decide) e1
      rw [hv] at ha hb
      cases (show u = .nat a from ha); cases (show w = .nat b from hb)
      intro j hj
      rcases Nat.lt_succ_iff_lt_or_eq.1 hj with hj | rfl
      · exact ih h j hj
      · exact ⟨(a, b), hv⟩
    · exact absurd (Option.some.inj h).symm yes_ne_no

/-- What is known of a step whose check says yes: its row p, q is a clause that follows from the earlier ones. -/
theorem follows_yes {T c : Value} {k : Nat} : ∀ (n j : Nat) {p q : Value}, (∀ i, j + n ≤ i → fld c i = .none) →
    program.value 1 [T, .nat k, c, .nat j, p, q] = some yes →
    ∃ p' q', p = .nat p' ∧ q = .nat q' ∧ ∀ a, (∀ i, i < k → True_ a (fld T i)) → ¬ AllFalse a p' q' := by
  intro n
  induction n with
  | zero =>
    intro j p q hc h
    body val_follows body_follows h
    obtain ⟨_, _, e, _⟩ := of_less h yes_ne
    rw [hc j (by omega)] at e; exact absurd e.symm nat_ne
  | succ n ih =>
    intro j p q hc h
    body val_follows body_follows h
    obtain ⟨i, _, e, e', ⟨hi, h⟩ | ⟨_, h⟩⟩ := of_less h yes_ne
    · cases e'
      rw [e, fld_def] at h
      obtain ⟨r, _, e1, e2, h⟩ := of_same h yes_ne
      cases e2
      obtain ⟨d, _, hd, hx⟩ := of_op (by decide) (by decide) e1
      obtain ⟨_, p', hd', rfl⟩ := of_op (by decide) (by decide) hx
      have second : ∀ {r2 : Nat}, (primEvent .bxor (fld (fld T i) 1) (primEvent .band (fld (fld T i) 1) q).2).2 = .nat r2 →
          ∃ e' q', fld (fld T i) 1 = .nat e' ∧ q = .nat q' := by
        intro r2 e3
        obtain ⟨e', _, he, hy⟩ := of_op (by decide) (by decide) e3
        obtain ⟨_, q', _, rfl⟩ := of_op (by decide) (by decide) hy
        exact ⟨e', q', he, rfl⟩
      rcases h with ⟨h0, h⟩ | ⟨h0, h⟩
      · obtain ⟨r2, _, e3, e4, h⟩ := of_same h yes_ne
        cases e4
        obtain ⟨e', q', he, rfl⟩ := second e3
        rw [hd] at e1; rw [he] at e3 h
        simp only [and_nat, xor_nat, or_nat, sub_nat] at e1 e3 h
        have e1 := Value.nat.inj e1; have e3 := Value.nat.inj e3
        refine ⟨p', q', rfl, rfl, fun a hT hf => ?_⟩
        have hold := hT i hi d e' hd he
        rcases h with ⟨h2, h⟩ | ⟨h2, h⟩
        · exact conflict hf hold (by omega) (by omega)
        · obtain ⟨_, _, e5, e6, ⟨h5, h⟩ | ⟨_, h⟩⟩ := of_same h yes_ne
          · cases e6; have e5 := Value.nat.inj e5
            obtain ⟨p2, q2, ep, eq, hn⟩ := ih (j + 1) (fun i hi => hc i (by omega)) h
            cases ep; cases eq
            exact hn a hT (forced_false hf hold (by omega) (by omega))
          · exact absurd (Option.some.inj h).symm yes_ne_no
      · obtain ⟨r2, _, e3, e4, h⟩ := of_same h yes_ne
        cases e4
        obtain ⟨e', q', he, rfl⟩ := second e3
        rw [hd] at e1 h; rw [he] at e3
        simp only [and_nat, xor_nat, or_nat, sub_nat] at e1 e3 h
        have e1 := Value.nat.inj e1; have e3 := Value.nat.inj e3
        refine ⟨p', q', rfl, rfl, fun a hT hf => ?_⟩
        have hold := hT i hi d e' hd he
        rcases h with ⟨h2, h⟩ | ⟨h2, h⟩
        · obtain ⟨_, _, e5, e6, ⟨h5, h⟩ | ⟨_, h⟩⟩ := of_same h yes_ne
          · cases e6; have e5 := Value.nat.inj e5
            obtain ⟨p2, q2, ep, eq, hn⟩ := ih (j + 1) (fun i hi => hc i (by omega)) h
            cases ep; cases eq
            exact hn a hT (forced_true hf hold (by omega) (by omega))
          · exact absurd (Option.some.inj h).symm yes_ne_no
        · exact absurd (Option.some.inj h).symm yes_ne_no
    · exact absurd (Option.some.inj h).symm yes_ne_no

theorem fit_no {v : Value} (h : v ≠ yes) : (Pattern.con0 ⟨"truth", 2⟩ 1).fit v = none := by
  cases v with
  | nat _ => rfl
  | tuple _ => rfl
  | case c j v =>
    cases v with
    | nat _ => rfl
    | case _ _ _ => rfl
    | tuple vs =>
      cases vs with
      | cons _ _ => rfl
      | nil =>
        simp only [Pattern.fit]
        rw [ite_eq_right]
        rintro ⟨rfl, rfl⟩; exact h rfl

theorem next_one {said T k c : Value} (h : program.value 3 [said, T, k, c] = some (.nat 1)) :
    said = yes ∧ same c (.nat 0) (some (.nat 1)) (program.value 2 [T, (primEvent .add k (.nat 1)).2]) = some (.nat 1) := by
  by_cases hs : said = yes
  · subst hs
    rw [val_next, rules_next] at h
    simp only [yes, firstMatch, fitHead, Pattern.fit] at h
    simp [ev_same, ev_loc, ev_lit, ev_call, ev_prim, evs] at h
    exact ⟨rfl, h⟩
  · exfalso
    have : firstMatch rules_next [said, T, k, c] = some ([said, T, k, c], .tup ⟨"next", "s10"⟩ [.loc ⟨"next", "s11"⟩ 2]) := by
      simp only [rules_next, firstMatch, fitHead, fit_no hs]; rfl
    rw [val_next, this] at h
    simp [ev_tup, ev_loc, evs] at h

theorem begin_one {said T m : Value} (h : program.value 4 [said, T, m] = some (.nat 1)) : said = yes ∧ program.value 2 [T, m] = some (.nat 1) := by
  by_cases hs : said = yes
  · subst hs
    rw [val_begin, rules_begin] at h
    simp only [yes, firstMatch, fitHead, Pattern.fit] at h
    simp [ev_loc, ev_call, evs] at h
    exact ⟨rfl, h⟩
  · exfalso
    have : firstMatch rules_begin [said, T, m] = some ([said, T, m], .lit ⟨"begin", "s3"⟩ (.nat 0)) := by
      simp only [rules_begin, firstMatch, fitHead, fit_no hs]; rfl
    rw [val_begin, this] at h
    simp [ev_lit] at h

/-- If the steps from k on end with a 1, the entries before k have no common solution; and T is a tuple. -/
theorem steps_one {T : Value} : ∀ (n k : Nat), (∀ i, k + n ≤ i → fld T i = .none) → program.value 2 [T, .nat k] = some (.nat 1) →
    (∃ vs, T = .tuple vs) ∧ ∀ a, ¬ ∀ i, i < k → True_ a (fld T i) := by
  intro n
  induction n with
  | zero =>
    intro k hT h
    body val_steps body_steps h
    rw [hT k (by omega)] at h
    obtain ⟨said, hs, h⟩ := Option.bind_eq_some_iff.1 h
    obtain ⟨rfl, _⟩ := next_one h
    obtain ⟨_, _, e, _⟩ := follows_yes 0 2 (fun i _ => rfl) hs
    exact absurd e.symm nat_ne
  | succ n ih =>
    intro k hT h
    body val_steps body_steps h
    obtain ⟨said, hs, h⟩ := Option.bind_eq_some_iff.1 h
    obtain ⟨rfl, hn⟩ := next_one h
    obtain ⟨m, hm⟩ := ends (fld T k)
    obtain ⟨p, q, hp, hq, hf⟩ := follows_yes m 2 (fun i hi => hm i (by omega)) hs
    have hT' : ∃ vs, T = .tuple vs := by
      cases T with
      | tuple vs => exact ⟨vs, rfl⟩
      | nat _ => exact absurd hp.symm nat_ne
      | case _ _ _ => exact absurd hp.symm nat_ne
    refine ⟨hT', fun a ha => ?_⟩
    rw [hp, hq] at hn
    simp only [or_nat] at hn
    have here : Holds a (p, q) := Classical.byContradiction fun hn => hf a ha (not_holds.1 hn)
    obtain ⟨_, _, e, e', ⟨h0, _⟩ | ⟨_, h⟩⟩ := of_same hn nat_ne
    · cases e; cases e'
      obtain ⟨h1, h2⟩ := Nat.or_eq_zero_iff.1 h0
      subst h1; subst h2
      rcases here with ⟨v, hv, _⟩ | ⟨v, hv, _⟩ <;> simp at hv
    · refine (ih (k + 1) (fun i hi => hT i (by omega)) h).2 a fun i hi => ?_
      rcases Nat.lt_succ_iff_lt_or_eq.1 hi with hi | rfl
      · exact ha i hi
      · intro d e hd he
        rw [hp] at hd; rw [hq] at he; cases hd; cases he; exact here

/-- What a 1 of the program says about its input, of whatever kind. -/
theorem value_one {x : Value} (h : program.value 5 [x] = some (.nat 1)) : ∃ F steps, x = input F steps ∧ NoSolution F := by
  body val_main body_main h
  obtain ⟨l, _, e, e', ⟨h0, h⟩ | ⟨_, h⟩⟩ := of_same h nat_ne
  · cases e'; subst h0
    obtain ⟨vs, rfl, hl⟩ := length_nat.1 e
    obtain ⟨m, T, rfl⟩ : ∃ m T, vs = [m, T] := by
      rcases vs with _ | ⟨u, _ | ⟨w, _ | ⟨z, vs⟩⟩⟩ <;> simp at hl
      exact ⟨u, w, rfl⟩
    change ((program.value 0 [T, m]).bind fun v => program.value 4 [v, T, m]) = some (.nat 1) at h
    obtain ⟨said, hs, h⟩ := Option.bind_eq_some_iff.1 h
    obtain ⟨rfl, hb⟩ := begin_one h
    obtain ⟨m, rfl⟩ : ∃ n, m = .nat n := by
      body val_clauses body_clauses hs
      obtain ⟨_, _, e, _⟩ := of_same hs yes_ne
      exact ⟨_, e⟩
    have hc := clauses_yes hs
    obtain ⟨n, hn⟩ := ends T
    obtain ⟨⟨vs, rfl⟩, hno⟩ := steps_one n m (fun i hi => hn i (by omega)) hb
    obtain ⟨F, rest, rfl, hF⟩ := first_fields (f := clauseVal) (fun _ => by simp [clauseVal, Value.none, option]) rfl hc
    refine ⟨F, rest, by rw [input, hF], fun ⟨a, ha⟩ => hno a fun i hi => ?_⟩
    have hi' : i < F.length := by omega
    have : fld (.tuple (F.map clauseVal ++ rest)) i = clauseVal F[i] := by
      rw [fld, get_nat, List.getElem?_append_left (by simpa using hi')]; simp [hi']
    intro d e hd he
    rw [this] at hd he
    cases (show Value.nat _ = _ from hd); cases (show Value.nat _ = _ from he)
    exact ha _ (List.getElem_mem hi')
  · exact absurd (Option.some.inj h) (by simp)

/-- **Whoever gets a 1 can trust it.** For every input, allowance and interruption: if a run returns 1, the input is a formula with some entries after
it, and no choice of values makes all clauses of the formula true. -/
theorem refutationRun {σ : Schedule} {x : Value} {g : Pair} {o : Outcome} (h : Runs program σ x g o) (hr : o.result = .returned (.nat 1)) :
    ∃ F steps, x = input F steps ∧ NoSolution F := value_one (value_of_run h hr)

/-! ## Right evidence gets its 1 -/

/-- A step: a clause and the numbers behind it. -/
abbrev Step := Clause × List Nat
def stepVal (s : Step) : Value := .tuple (.nat s.1.1 :: .nat s.1.2 :: s.2.map .nat)

/-- The numbers hs lead to a contradiction, if the variables p are false and q are true and only the clauses before k are used. -/
def Follows (T : List Clause) (k : Nat) : List Nat → Nat → Nat → Prop
  | [], _, _ => False
  | i :: hs, p, q => i < k ∧ ∃ d e, T[i]? = some (d, e) ∧
      (let r := d ^^^ (d &&& p); let u := e ^^^ (e &&& q)
       r = 0 ∧ u = 0 ∨ r = 0 ∧ u ≠ 0 ∧ u &&& (u - 1) = 0 ∧ Follows T k hs (p ||| u) q ∨ r ≠ 0 ∧ u = 0 ∧ r &&& (r - 1) = 0 ∧ Follows T k hs p (q ||| r))
/-- Every step up to the first without a literal follows from the clauses T before it, and there is one without a literal. -/
def Right : List Clause → List Step → Prop
  | _, [] => False
  | T, (c, hs) :: S => Follows T T.length hs c.1 c.2 ∧ (c = (0, 0) ∨ Right (T ++ [c]) S)

theorem clauses_say {T : Value} : ∀ {i : Nat}, (∀ j, j < i → ∃ c, fld T j = clauseVal c) → program.value 0 [T, .nat i] = some yes := by
  intro i
  induction i with
  | zero => intro _; goes val_clauses body_clauses; rfl
  | succ i ih =>
    intro h
    obtain ⟨c, hc⟩ := h i (by omega)
    goes val_clauses body_clauses
    rw [hc]
    simp only [same_nat, show (lengthEvent (clauseVal c)).2 = .nat 2 from rfl, show fld (clauseVal c) 0 = .nat c.1 from rfl,
      show fld (clauseVal c) 1 = .nat c.2 from rfl, or_nat, less_nat, Nat.not_lt_zero, Nat.succ_ne_zero, ite_true, ite_false]
    exact ih fun j hj => h j (by omega)

theorem follows_say {T : List Clause} {t c : Value} {k : Nat} (hT : ∀ i d e, i < k → T[i]? = some (d, e) → fld (fld t i) 0 = .nat d ∧ fld (fld t i) 1 = .nat e) :
    ∀ {hs : List Nat} {j p q : Nat}, (∀ i, i < hs.length → fld c (j + i) = .nat (hs[i]?.getD 0)) → Follows T k hs p q →
      program.value 1 [t, .nat k, c, .nat j, .nat p, .nat q] = some yes := by
  intro hs
  induction hs with
  | nil => intro j p q _ h; exact h.elim
  | cons i hs ih =>
    intro j p q hc h
    obtain ⟨hi, d, e, hd, h⟩ := h
    obtain ⟨h0, h1⟩ := hT i d e hi hd
    have here : fld c j = .nat i := by simpa using hc 0 (by simp)
    have there : ∀ m, m < hs.length → fld c (j + 1 + m) = .nat (hs[m]?.getD 0) := fun m hm => by
      have := hc (m + 1) (by simpa using hm)
      simpa [Nat.add_assoc, Nat.add_comm 1 m] using this
    goes val_follows body_follows
    simp only [here, less_nat, hi, ite_true, fld_def, h0, h1, and_nat, xor_nat, same_nat]
    rcases h with ⟨hr, hu⟩ | ⟨hr, hu, h2, h⟩ | ⟨hr, hu, h2, h⟩
    · simp only [hr, hu, ite_true]; rfl
    · simp only [hr, hu, sub_nat, and_nat, or_nat, same_nat, h2, ite_true, ite_false]
      exact ih there h
    · simp only [hr, hu, sub_nat, and_nat, or_nat, same_nat, h2, ite_true, ite_false]
      exact ih there h

theorem next_yes (T k : Value) (c : Nat) : program.value 3 [yes, T, k, .nat c] =
    if c = 0 then some (.nat 1) else program.value 2 [T, (primEvent .add k (.nat 1)).2] := by
  rw [val_next, rules_next]
  simp only [yes, firstMatch, fitHead, Pattern.fit]
  simp [ev_same, ev_loc, ev_lit, ev_call, ev_prim, evs, same_nat]
theorem begin_yes (T m : Value) : program.value 4 [yes, T, m] = program.value 2 [T, m] := by
  rw [val_begin, rules_begin]
  simp only [yes, firstMatch, fitHead, Pattern.fit]
  simp [ev_loc, ev_call, evs]

theorem steps_say {t : Value} : ∀ {S : List Step} {T : List Clause}, (∀ i d e, T[i]? = some (d, e) → fld (fld t i) 0 = .nat d ∧ fld (fld t i) 1 = .nat e) →
    (∀ i s, S[i]? = some s → fld t (T.length + i) = stepVal s) → Right T S → program.value 2 [t, .nat T.length] = some (.nat 1) := by
  intro S
  induction S with
  | nil => intro T _ _ h; exact h.elim
  | cons s S ih =>
    intro T hT hS h
    obtain ⟨⟨p, q⟩, hs⟩ := s
    obtain ⟨hf, h⟩ := h
    have here : fld t T.length = stepVal ((p, q), hs) := by simpa using hS 0 _ (by simp)
    have h0 : fld (stepVal ((p, q), hs)) 0 = .nat p := rfl
    have h1 : fld (stepVal ((p, q), hs)) 1 = .nat q := rfl
    goes val_steps body_steps
    rw [here, h0, h1, follows_say (T := T) (fun i d e _ hd => hT i d e hd) (hs := hs) (j := 2) ?_ hf]
    · simp only [Option.bind_some, or_nat, next_yes, add_nat]
      by_cases hz : p ||| q = 0
      · rw [ite_eq_left hz]
      · rw [ite_eq_right hz]
        have hc : ¬ ((p, q) : Clause) = (0, 0) := by rintro ⟨⟩; exact hz rfl
        have := ih (T := T ++ [(p, q)]) (fun i d e hd => ?_) (fun i s hi => ?_) (h.resolve_left hc)
        · simpa using this
        · by_cases hi : i < T.length
          · rw [List.getElem?_append_left hi] at hd; exact hT i d e hd
          · rw [List.getElem?_append_right (by omega)] at hd
            obtain rfl : i = T.length := by
              by_cases h : i - T.length = 0
              · omega
              · obtain ⟨m, hm⟩ := Nat.exists_eq_succ_of_ne_zero h
                rw [hm] at hd; simp at hd
            simp only [Nat.sub_self, List.getElem?_cons_zero, Option.some.injEq, Prod.mk.injEq] at hd
            obtain ⟨rfl, rfl⟩ := hd
            rw [here]; exact ⟨h0, h1⟩
        · have := hS (i + 1) s (by simpa using hi)
          simpa [Nat.add_assoc, Nat.add_comm 1 i] using this
    · intro i hi
      simp only [stepVal, fld, get_nat, Nat.add_comm 2 i, List.getElem?_cons_succ, List.getElem?_map, List.getElem?_eq_getElem hi, Option.map_some, Option.getD_some]

/-- A formula with right steps after it gets a 1 from every allowance that covers a certain price. -/
theorem accepted {F : List Clause} {S : List Step} (h : Right F S) : ∃ p, Returns program (input F (S.map stepVal)) (.nat 1) p := by
  refine returns_of_value (P := program) (show program.value 5 [input F (S.map stepVal)] = _ from ?_)
  have hF : ∀ i c, F[i]? = some c → fld (.tuple (F.map clauseVal ++ S.map stepVal)) i = clauseVal c := by
    intro i c hc
    have hi : i < F.length := (List.getElem?_eq_some_iff.1 hc).1
    rw [fld, get_nat, List.getElem?_append_left (by simpa using hi), List.getElem?_map, hc]; rfl
  goes val_main body_main
  simp only [show (lengthEvent (input F (S.map stepVal))).2 = .nat 2 from rfl, same_nat, ite_true]
  change ((program.value 0 [.tuple (F.map clauseVal ++ S.map stepVal), .nat F.length]).bind fun v =>
    program.value 4 [v, .tuple (F.map clauseVal ++ S.map stepVal), .nat F.length]) = _
  rw [clauses_say fun j hj => ⟨_, hF j F[j] (by simp [hj])⟩, Option.bind_some, begin_yes]
  refine steps_say (fun i d e hd => ?_) (fun i s hs => ?_) h
  · rw [hF i _ hd]; exact ⟨rfl, rfl⟩
  · rw [fld, get_nat, List.getElem?_append_right (by simp)]
    simp [hs]

theorem admitted : program.admitted = true := by decide +kernel
theorem screened : program.screened = true := by decide +kernel
/-- The edition lets every formula with steps in, right or wrong. -/
theorem enters (F : List Clause) (S : List Step) : program.enters none (input F (S.map stepVal)) = true := by
  have h : Value.allOk program (F.map clauseVal ++ S.map stepVal) = true := by
    rw [Value.allOk_iff]; intro v hv
    rcases List.mem_append.1 hv with hv | hv
    · obtain ⟨c, _, rfl⟩ := List.mem_map.1 hv; rfl
    · obtain ⟨s, _, rfl⟩ := List.mem_map.1 hv
      simp [stepVal, Value.ok, Value.allOk, ok_nats program]
  simp [Program.enters, admitted, screened, Program.scheduleOk, input, Value.ok, Value.allOk, h]
end LoomE4.Refute
