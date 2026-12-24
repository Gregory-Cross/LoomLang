import Init
namespace WeightedFinite
abbrev State := List Nat
abbrev Entry := State × Nat
def bits (z : Nat) : Nat := z.log2 + 1
def insertSorted (z : Nat) : State → State
  | [] => [z]
  | a::s => if z < a then z::a::s else a::insertSorted z s
def next (s : State) : List Entry :=
  (s.flatMap fun a => s.flatMap fun b => [a+b, a-b]).filterMap
    fun z => if s.contains z then none else some (insertSorted z s,bits z)
inductive Run : State → Nat → Prop where
  | seed : Run [0,1] 0
  | step {s t c w} : Run s c → (t,w) ∈ next s → Run t (c+w)
def HasCost (n c : Nat) : Prop := ∃ s, n ∈ s ∧ Run s c
def Optimal (n c : Nat) : Prop := HasCost n c ∧ ∀ d, HasCost n d → c ≤ d
noncomputable def C (n : Nat) : Nat := open Classical in
  if h : ∃ c, Optimal n c then Classical.choose h else 0
theorem exact_of_opt {n c : Nat} (h : Optimal n c) : C n = c := by
  classical
  unfold C
  split
  · rename_i h'
    have h2 := Classical.choose_spec h'
    exact Nat.le_antisymm (h2.2 c h.1) (h.2 _ h2.1)
  · rename_i h'
    exact False.elim (h' ⟨c,h⟩)
def closureOK (cert : List Entry) (K : Nat) : Bool :=
  cert.all fun sc => (next sc.1).all fun tw =>
    if sc.2+tw.2 ≤ K then cert.contains (tw.1,sc.2+tw.2) else true
def lowerOK (cert : List Entry) (Ctab : Nat → Nat) (N : Nat) : Bool :=
  cert.all fun sc => sc.1.all fun z => if z ≤ N then decide (Ctab z ≤ sc.2) else true
theorem closure_sound {cert : List Entry} {K : Nat} (h : closureOK cert K = true)
    {s t : State} {c w : Nat} (hs : (s,c)∈cert) (ht : (t,w)∈next s) (hK : c+w ≤ K) :
    (t,c+w)∈cert := by
  have h1 := List.all_eq_true.mp h (s,c) hs
  have h2 := List.all_eq_true.mp h1 (t,w) ht
  simpa [hK] using h2
theorem reach_cert {cert : List Entry} {K : Nat} (hc : closureOK cert K = true)
    (hseed : ([0,1],0)∈cert) {s : State} {c : Nat} (r : Run s c) (hK : c≤K) :
    (s,c)∈cert := by
  induction r with
  | seed => exact hseed
  | @step s t c w hr hn ih =>
    exact closure_sound hc (ih (by omega)) hn hK
theorem lower_sound {cert : List Entry} {Ct : Nat → Nat} {N : Nat}
    (h : lowerOK cert Ct N = true) {s : State} {c n : Nat}
    (hs : (s,c)∈cert) (hn : n∈s) (hN : n≤N) : Ct n≤c := by
  have h1 := List.all_eq_true.mp h (s,c) hs
  have h2 := List.all_eq_true.mp h1 n hn
  simpa [hN] using h2
def replay (s : State) (c : Nat) : List Entry → Option Entry
  | [] => some (s,c)
  | (t,w)::ws => if (next s).contains (t,w) then replay t (c+w) ws else none
theorem replay_sound {s t : State} {c d : Nat} {ws : List Entry}
    (r : Run s c) (h : replay s c ws = some (t,d)) : Run t d := by
  induction ws generalizing s c with
  | nil => simp [replay] at h; rcases h with ⟨rfl,rfl⟩; exact r
  | cons tw rest ih =>
    rcases tw with ⟨u,w⟩
    simp only [replay] at h
    split at h
    · rename_i he
      exact ih (Run.step r (by simpa using he)) h
    · contradiction
def cert : List Entry := [
  ([0, 1], 0),
  ([0, 1, 2], 2),
  ([0, 1, 2, 3], 4),
  ([0, 1, 2, 4], 5),
  ([0, 1, 2, 3, 4], 7),
  ([0, 1, 2, 3, 5], 7),
  ([0, 1, 2, 3, 6], 7),
  ([0, 1, 2, 4, 5], 8),
  ([0, 1, 2, 4, 6], 8),
  ([0, 1, 2, 4, 8], 9),
  ([0, 1, 2, 3, 4, 5], 10),
  ([0, 1, 2, 3, 4, 6], 10),
  ([0, 1, 2, 3, 4, 7], 10),
  ([0, 1, 2, 3, 5, 6], 10),
  ([0, 1, 2, 3, 5, 7], 10),
  ([0, 1, 2, 3, 6, 7], 10),
  ([0, 1, 2, 3, 4, 8], 11),
  ([0, 1, 2, 3, 5, 8], 11),
  ([0, 1, 2, 3, 5, 10], 11),
  ([0, 1, 2, 3, 6, 8], 11),
  ([0, 1, 2, 3, 6, 9], 11),
  ([0, 1, 2, 3, 6, 12], 11),
  ([0, 1, 2, 4, 5, 6], 11),
  ([0, 1, 2, 4, 5, 7], 11),
  ([0, 1, 2, 4, 6, 7], 11)
]

def Ctab : Nat → Nat
  | 0 => 0
  | 1 => 0
  | 2 => 2
  | 3 => 4
  | 4 => 5
  | 5 => 7
  | 6 => 7
  | 7 => 10
  | 8 => 9
  | 9 => 11
  | 10 => 11
  | _ => 0

def MaxTarget : Nat := 10

def Budget : Nat := 11

theorem cert_closed : closureOK cert Budget = true := by decide

theorem cert_seed : ([0,1],0) ∈ cert := by decide

theorem cert_lower : lowerOK cert Ctab MaxTarget = true := by decide

theorem claim_upper_bound : ∀ n, n ≤ MaxTarget → Ctab n ≤ Budget := by
  intro n h
  have hn : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 ∨ n = 6 ∨ n = 7 ∨ n = 8 ∨ n = 9 ∨ n = 10 := by unfold MaxTarget at h; omega
  rcases hn with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> decide

theorem witness_upper : ∀ n, n ≤ MaxTarget → HasCost n (Ctab n) := by
  intro n h
  have hn : n = 0 ∨ n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 ∨ n = 6 ∨ n = 7 ∨ n = 8 ∨ n = 9 ∨ n = 10 := by unfold MaxTarget at h; omega
  rcases hn with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl

  · exact ⟨[0, 1], by decide, replay_sound Run.seed (ws := []) (by decide)⟩

  · exact ⟨[0, 1], by decide, replay_sound Run.seed (ws := []) (by decide)⟩

  · exact ⟨[0, 1, 2], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 4], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 4], 3)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3, 5], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 5], 3)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3, 6], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 6], 3)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3, 4, 7], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 4], 3), ([0, 1, 2, 3, 4, 7], 3)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 4, 8], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 4], 3), ([0, 1, 2, 4, 8], 4)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3, 6, 9], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 6], 3), ([0, 1, 2, 3, 6, 9], 4)]) (by decide)⟩

  · exact ⟨[0, 1, 2, 3, 5, 10], by decide, replay_sound Run.seed (ws := [([0, 1, 2], 2), ([0, 1, 2, 3], 2), ([0, 1, 2, 3, 5], 3), ([0, 1, 2, 3, 5, 10], 4)]) (by decide)⟩

theorem optimal_table (n : Nat) (hN : n≤MaxTarget) : Optimal n (Ctab n) := by
  refine ⟨witness_upper n hN, ?_⟩
  intro d hd
  rcases hd with ⟨s,hs,hr⟩
  by_cases hK : d≤Budget
  · exact lower_sound cert_lower (reach_cert cert_closed cert_seed hr hK) hs hN
  · have hbound := claim_upper_bound n hN
    omega

theorem finite_doubling : ∀ n, 1 ≤ n → n ≤ 5 → C (2*n) = C n + bits (2*n) := by
  intro n h hn
  have hcases : n = 1 ∨ n = 2 ∨ n = 3 ∨ n = 4 ∨ n = 5 := by omega
  rcases hcases with rfl | rfl | rfl | rfl | rfl

  · rw [exact_of_opt (optimal_table 1 (by decide)), exact_of_opt (optimal_table (2*1) (by decide))]; decide

  · rw [exact_of_opt (optimal_table 2 (by decide)), exact_of_opt (optimal_table (2*2) (by decide))]; decide

  · rw [exact_of_opt (optimal_table 3 (by decide)), exact_of_opt (optimal_table (2*3) (by decide))]; decide

  · rw [exact_of_opt (optimal_table 4 (by decide)), exact_of_opt (optimal_table (2*4) (by decide))]; decide

  · rw [exact_of_opt (optimal_table 5 (by decide)), exact_of_opt (optimal_table (2*5) (by decide))]; decide

#print axioms finite_doubling
#print axioms optimal_table
end WeightedFinite
