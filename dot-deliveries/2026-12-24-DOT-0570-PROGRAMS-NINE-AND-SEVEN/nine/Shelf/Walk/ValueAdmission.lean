import Shelf.Walk.ValueTrichotomy
namespace LoomE3.ShelfProved
set_option maxRecDepth 100000
open CertifiedWalk ShortestShelf
theorem nats_ok (P : Program) (l : List Nat) : Value.allOk P (l.map .nat) = true := by
  rw [Value.allOk_iff]; intro v hv; obtain ⟨x, _, rfl⟩ := List.mem_map.1 hv; rfl

theorem graph_ok (P : Program) (l : List Edges.Edge) : Value.allOk P (l.map Edges.Edge.value) = true := by
  rw [Value.allOk_iff]; intro v hv; obtain ⟨x, _, rfl⟩ := List.mem_map.1 hv; rfl

theorem admitted09 : ShortestShelf.program.admitted = true := by decide +kernel
theorem screened09 : ShortestShelf.program.screened = true := by decide +kernel

/-- Program 09 is let in with every input of the first kind, whether its certificate is right or not. -/
theorem enters_finite (q : Input) : ShortestShelf.program.enters none q.encode = true := by
  have hP : Value.allOk ShortestShelf.program (q.P.map fun x => .tuple [.nat x.1, .nat x.2]) = true := by
    rw [Value.allOk_iff]; intro v hv; obtain ⟨x, _, rfl⟩ := List.mem_map.1 hv; rfl
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted09, by simp [Input.encode, Input.cert, Input.graph, maskVal, potsVal, Value.ok, Value.allOk, nats_ok, graph_ok, hP]⟩,
    screened09⟩, rfl⟩

/-- The same for the two other kinds of certificate. -/
theorem enters_noPath (q : Input) : ShortestShelf.program.enters none (encodeCert q (noPathCert q)) = true := by
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted09, by simp [encodeCert, noPathCert, Input.graph, maskVal, Value.ok, Value.allOk, nats_ok, graph_ok]⟩, screened09⟩, rfl⟩

theorem enters_negative (q : Input) (v : Nat) (pre cyc post : List Nat) :
    ShortestShelf.program.enters none (encodeCert q (negativeCert v pre cyc post)) = true := by
  simp only [Program.enters, Bool.and_eq_true]
  exact ⟨⟨⟨admitted09, by simp [encodeCert, negativeCert, Input.graph, maskVal, Value.ok, Value.allOk, nats_ok, graph_ok]⟩, screened09⟩, rfl⟩

/-- Two points, one edge from 1 to 2 of cost 2: the graph of the shelf's input-1. -/
def two : List CertifiedWalk.Edge := [⟨1, 2, 2⟩]

example : Walk two 1 2 [⟨1, 2, 2⟩] := .cons (List.mem_singleton.2 rfl) (.nil 2)
example : Walk two 1 1 [] := .nil 1
/-- Not against the direction of the edge, and not by an edge that the graph hasn't got. -/
example (es) : ¬ Walk two 2 1 es := by
  intro h; have := forward (fun v => v = 2) (G := two) (by simp [two]) h rfl; omega
example : ¬ Walk two 1 2 [⟨1, 2, 1⟩] := by
  intro h
  have hm : ∀ {s t : Nat} {es : List CertifiedWalk.Edge}, Walk two s t es → ∀ e ∈ es, e ∈ two := by
    intro s t es h
    induction h with
    | nil => simp
    | cons he _ ih =>
      intro e hx
      rcases List.mem_cons.1 hx with rfl | hx
      · exact he
      · exact ih e hx
  have := hm h _ (List.mem_singleton.2 rfl)
  simp [two] at this
example : cost [⟨1, 2, 2⟩, ⟨2, 1, -5⟩, ⟨1, 2, 2⟩] = -1 := rfl
example : cost [⟨1, 2, 2⟩] ≠ 3 := by decide

/-- "Least" as in the theorem: true for 2, false for the dearer of two parallel edges. -/
example : ∀ fs, Walk two 1 2 fs → cost [⟨1, 2, 2⟩] ≤ cost fs :=
  fun _ h => by
  have := lower (G := two) (S := fun _ => True) (T := fun _ => True) (P := fun v => 2 * (v : Int) - 2)
    (fun _ _ _ => trivial) (fun _ _ _ => trivial) (by intro e he _ _ _ _; rw [List.mem_singleton.1 he]; decide) h trivial trivial
  simpa [cost] using this
example : ¬ ∀ fs, Walk [⟨1, 2, 2⟩, ⟨1, 2, 3⟩] 1 2 fs → cost [⟨1, 2, 3⟩] ≤ cost fs := by
  intro h; have := h [⟨1, 2, 2⟩] (.cons (e := ⟨1, 2, 2⟩) (by simp) (.nil 2)); simp [cost] at this

example : ShortestExist.Reach two 1 2 := ⟨_, .cons (List.mem_singleton.2 rfl) (.nil 2)⟩
example : ¬ ShortestExist.Reach two 2 1 := by
  rintro ⟨es, h⟩; have := forward (fun v => v = 2) (G := two) (by simp [two]) h rfl; omega

/-- The shelf's input-1 and input-2 as the theorem's inputs, with the shelf's answers and prices. -/
def input1 : Input := ⟨2, 1, 2, [⟨1, 2, 2, 0⟩], [1, 1], [1, 1], [(0, 0), (2, 0)], [1]⟩
def input2 : Input := ⟨2, 1, 2, [⟨1, 2, 2, 0⟩], [1, 1], [1, 1], [(0, 0), (3, 0)], [1]⟩
theorem returns1 : Returns ShortestShelf.program input1.encode (finiteResult 2 0) ⟨3678, 222⟩ :=
  returns_of_computed (n := 8000) (k := ⟨10000, 1000⟩) rfl
theorem returns2 : Returns ShortestShelf.program input2.encode Edges.no ⟨3015, 181⟩ :=
  returns_of_computed (n := 8000) (k := ⟨10000, 1000⟩) rfl
/-- `Returns` is false for another value and for another price, by one unit. -/
example : ¬ Returns ShortestShelf.program input1.encode (finiteResult 3 0) ⟨3678, 222⟩ :=
  fun h => by have := (Returns.unique h returns1).1; simp [finiteResult] at this
example : ¬ Returns ShortestShelf.program input1.encode (finiteResult 2 0) ⟨3677, 222⟩ :=
  fun h => by have := (Returns.unique h returns1).2; simp at this
/-- `Runs`: with one unit of work too little the run is another one. -/
example : ¬ ∃ o, Runs ShortestShelf.program none input1.encode ⟨3677, 222⟩ o ∧ o.result = .returned (finiteResult 2 0) := by
  rintro ⟨o, h, hr⟩
  obtain ⟨o', _, hu, _, hs⟩ := returns1 ⟨3677, 222⟩
  obtain ⟨r, hc, _⟩ := hs (by intro h; have := h.1; simp at this)
  rw [hu o h, hc] at hr; cases hr

example : finiteAnswer [⟨1, 2, 2, 0⟩] 2 1 2 := ⟨input1, 2, 0, ⟨rfl, rfl, rfl, rfl⟩, _, returns1⟩
/-- Without an edge the only answer is that there is no walk. -/
theorem empty_noPath : noPathAnswer [] 2 1 2 ∧ ¬ finiteAnswer [] 2 1 2 ∧ ¬ negativeAnswer [] 2 1 2 := by
  have hn : ¬ ShortestExist.Reach (ShortestExist.mapped []) 1 2 := by
    rintro ⟨es, h⟩; have := forward (fun v => v = 1) (by simp [ShortestExist.mapped]) h rfl; omega
  have h := graphTrichotomy [] 2 1 2 (by omega) (by omega) rfl
  rcases h with h | h | h
  · obtain ⟨es, hw, _⟩ := finiteAnswerMath h.1; exact absurd ⟨es, hw⟩ hn
  · exact h
  · obtain ⟨es, hw, _⟩ := negativeAnswerMath h.1 0; exact absurd ⟨es, hw⟩ hn
/-- A loop of cost −1 at the only point: no lower limit. -/
def loop1 : Input := ⟨1, 1, 1, [⟨1, 1, 0, 1⟩], [], [], [], []⟩
theorem returnsLoop : ∃ p, Returns ShortestShelf.program (encodeCert loop1 (negativeCert 1 [] [1] [])) unboundedResult p :=
  ⟨⟨1782, 124⟩, returns_of_computed (n := 8000) (k := ⟨10000, 1000⟩) rfl⟩
example : negativeAnswer [⟨1, 1, 0, 1⟩] 1 1 1 := ⟨loop1, 1, [], [1], [], ⟨rfl, rfl, rfl, rfl⟩, returnsLoop⟩


#print axioms enters_finite
#print axioms enters_noPath
#print axioms enters_negative
#print axioms returns1
#print axioms returns2
#print axioms returnsLoop
end LoomE3.ShelfProved
