import CoreRepaired
import More
namespace LoomTrial
namespace Card0238

-- Missing: synthesize certificate from independent resolved-admission judgment.
structure RankCert (s : Start) where
  good : Machine → Prop
  rank : Machine → Nat
  root : good (initialMachine s)
  terminal : ∀ m, good m → final m.ctrl = true → semanticFinal m.ctrl = true
  advance : ∀ m, good m → final m.ctrl = false →
    good (next s m) ∧ rank (next s m) < rank m

-- A structural Nat induction, rather than trusting a metalevel run limit.
theorem rank_runs (s : Start) (c : RankCert s) (fuel : Nat)
    (m : Machine) (good : c.good m) (bound : c.rank m ≤ fuel) :
    ∃ n, Runs s m n ∧ semanticFinal n.ctrl = true := by
  induction fuel generalizing m with
  | zero =>
    by_cases hm : final m.ctrl = true
    · exact ⟨m, Runs.halt m hm, c.terminal m good hm⟩
    · have hf : final m.ctrl = false := by
        cases he : final m.ctrl <;> simp_all
      have hl := (c.advance m good hf).2
      omega
  | succ fuel ih =>
    by_cases hm : final m.ctrl = true
    · exact ⟨m, Runs.halt m hm, c.terminal m good hm⟩
    · have hf : final m.ctrl = false := by
        cases he : final m.ctrl <;> simp_all
      have hs := c.advance m good hf
      have hb : c.rank (next s m) ≤ fuel := by omega
      obtain ⟨n, r, ht⟩ := ih (next s m) hs.1 hb
      exact ⟨n, Runs.advance m n hf r, ht⟩

-- Exactly the Core theorem target, conditional on a rank certificate.
theorem exactlyOne_of_cert (s : Start) (c : RankCert s) : ExactlyOne s := by
  obtain ⟨n, r, h⟩ := rank_runs s c (c.rank (initialMachine s))
    (initialMachine s) c.root (Nat.le_refl _)
  exact ⟨n, r, h, fun n' r' => runs_unique s r' r⟩

-- Distinguish allowance refusal from a host row (possibly paid).
def allowanceCut (c : Control) : Bool :=
  match c with
  | .cut t =>
    match t.reason with
    | .work => true
    | .construction => true
    | _ => false
  | _ => false

def stableRows (m : Machine) : List LogLine :=
  if allowanceCut m.ctrl then m.st.log.take (m.st.log.length - 1) else m.st.log

def AlignedPrefix (g h : Pair) (m n : Machine) : Prop :=
  ∃ p suffix, n.st.log = p ++ suffix ∧
    (stableRows m).map stripBalances = p.map stripBalances ∧
    balanceAlignment g h (stableRows m) p

def CommonSample (g h : Pair) (m n : Machine) : Prop :=
  ∀ a, m.st.sample = some a → ∃ b, n.st.sample = some b ∧
    a.debit = b.debit ∧ shiftPair g h a.available b.available

-- Non-allowance terminal: retain the complete aligned record, not just prefix.
def SameTerminal (g h : Pair) (m n : Machine) : Prop :=
  m.ctrl = n.ctrl ∧ m.st.keys = n.st.keys ∧ m.st.paid = n.st.paid ∧
    m.st.spent = n.st.spent ∧ m.st.visits = n.st.visits ∧
    m.st.assigned = n.st.assigned ∧ m.st.nextName = n.st.nextName ∧
    m.st.nextActivation = n.st.nextActivation ∧ m.stack = n.stack ∧
    m.st.log.map stripBalances = n.st.log.map stripBalances ∧
    balanceAlignment g h m.st.log n.st.log ∧
    shiftPair g h m.st.remaining n.st.remaining ∧
    (sampleFor m).debit = (sampleFor n).debit ∧
    shiftPair g h (sampleFor m).available (sampleFor n).available

def PrefixResult (g h : Pair) (m n : Machine) : Prop :=
    semanticFinal n.ctrl = true ∧ AlignedPrefix g h m n ∧
    CommonSample g h m n ∧ (allowanceCut m.ctrl = false → SameTerminal g h m n)

-- NEW target in terms of Core; not a proof that all starts are admitted.
def HigherGrantPrefix (s : Start) : Prop :=
  ∀ n, Runs s (initialMachine s) n → semanticFinal n.ctrl = true →
    ∀ k, s.grant.w ≤ k.w → s.grant.c ≤ k.c →
      ∃ n', Runs {s with grant := k} (initialMachine {s with grant := k}) n' ∧
        PrefixResult s.grant k n n'

-- Generic log-growth lift; actual next append lemma remains a local obligation.
theorem run_log (s : Start)
    (step : ∀ m, final m.ctrl = false → ∃ xs, (next s m).st.log = m.st.log ++ xs)
    {m n : Machine} (r : Runs s m n) : ∃ xs, n.st.log = m.st.log ++ xs := by
  induction r with
  | halt m _ => exact ⟨[], by simp⟩
  | advance m n hm _ ih =>
    obtain ⟨x, hx⟩ := step m hm
    obtain ⟨y, hy⟩ := ih
    exact ⟨x ++ y, by rw [hy, hx, List.append_assoc]⟩

theorem prefix_extend {g h : Pair} {m b n : Machine}
    (p : AlignedPrefix g h m b) (tail : ∃ xs, n.st.log = b.st.log ++ xs) :
    AlignedPrefix g h m n := by
  obtain ⟨u, v, hv, hm, ha⟩ := p
  obtain ⟨xs, hx⟩ := tail
  exact ⟨u, v ++ xs, by rw [hx, hv, List.append_assoc], hm, ha⟩

-- Invariant-renewal lemma for common selected sample on healthy suffix.
theorem run_sample (s : Start) (c : RankCert s)
    (keep : ∀ m, c.good m → final m.ctrl = false → ∀ a,
      m.st.sample = some a → (next s m).st.sample = some a)
    {m n : Machine} (r : Runs s m n) (good : c.good m)
    (a : Sample) (has : m.st.sample = some a) : n.st.sample = some a := by
  induction r with
  | halt _ _ => exact has
  | advance m n hm _ ih =>
    exact ih (c.advance m good hm).1 (keep m good hm a has)

-- Replay a given Runs derivation; suffix budget belongs inside R.
theorem replay_returns (s t : Start) (R : Machine → Machine → Prop)
    (advance : ∀ a b, R a b → final a.ctrl = false →
      final b.ctrl = false ∧ R (next s a) (next t b))
    (finish : ∀ a b, R a b → final a.ctrl = true →
      final b.ctrl = true ∧ SameReturningTrace a b)
    {a b z : Machine} (r : Runs s a z) (rel : R a b) :
    ∃ z', Runs t b z' ∧ SameReturningTrace z z' := by
  induction r generalizing b with
  | halt a h =>
    obtain ⟨hf, ht⟩ := finish a b rel h
    exact ⟨b, Runs.halt b hf, ht⟩
  | advance a z ha _ ih =>
    obtain ⟨hb, hr⟩ := advance a b rel ha
    obtain ⟨z', rz', hz'⟩ := ih hr
    exact ⟨z', Runs.advance b z' hb rz', hz'⟩

-- Low-side unpaid event can be excluded entirely. In this branch high still
-- has an admitted suffix; no promise on low terminal sample if never selected.
theorem prefix_replay (s t : Start) (g h : Pair) (c : RankCert t)
    (R : Machine → Machine → Prop)
    (goodHigh : ∀ a b, R a b → c.good b)
    (appendStep : ∀ b, final b.ctrl = false → ∃ xs, (next t b).st.log = b.st.log ++ xs)
    (keepSample : ∀ b, c.good b → final b.ctrl = false → ∀ a,
      b.st.sample = some a → (next t b).st.sample = some a)
    (finish : ∀ a b, R a b → final a.ctrl = true →
      final b.ctrl = true ∧ PrefixResult g h a b)
    (advance : ∀ a b, R a b → final a.ctrl = false →
      (final b.ctrl = false ∧ R (next s a) (next t b)) ∨
      (final (next s a).ctrl = true ∧ allowanceCut (next s a).ctrl = true ∧
       AlignedPrefix g h (next s a) b ∧ CommonSample g h (next s a) b))
    {a b z : Machine} (r : Runs s a z) (rel : R a b) :
    ∃ z', Runs t b z' ∧ PrefixResult g h z z' := by
  induction r generalizing b with
  | halt a ha =>
    obtain ⟨hb, hr⟩ := finish a b rel ha
    exact ⟨b, Runs.halt b hb, hr⟩
  | advance a z ha rr ih =>
    cases advance a b rel ha with
    | inl hh =>
      obtain ⟨z', rz', hz'⟩ := ih hh.2
      exact ⟨z', Runs.advance b z' hh.1 rz', hz'⟩
    | inr hc =>
      obtain ⟨hf, hcut, hp, hs⟩ := hc
      have eq : z = next s a := runs_unique s rr (Runs.halt (next s a) hf)
      subst z
      have gb := goodHigh a b rel
      obtain ⟨z', rz', hsem⟩ := rank_runs t c (c.rank b) b gb (Nat.le_refl _)
      have ext := run_log t appendStep rz'
      have pref := prefix_extend hp ext
      have sam : CommonSample g h (next s a) z' := by
        intro x hx
        obtain ⟨y, hy, hd, hsh⟩ := hs x hx
        exact ⟨y, run_sample t c keepSample rz' gb y hy, hd, hsh⟩
      refine ⟨z', rz', hsem, pref, sam, ?_⟩
      intro hn
      rw [hcut] at hn
      contradiction

end Card0238
end LoomTrial
