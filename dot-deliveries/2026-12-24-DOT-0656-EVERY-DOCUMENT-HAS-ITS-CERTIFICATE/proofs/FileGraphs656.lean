import FileReturnBase656

namespace LoomE4.FileExamples656
open Decode
set_option maxRecDepth 100000
set_option maxHeartbeats 5000000

-- Independently transcribed resolved graphs from the three fixed shelf programs.
def s (d o : String) : Site := ⟨d,o⟩
def p1 : Program := ⟨[],[⟨"main",1,.plain (.prim (s "main" "sum") .add
  (.loc (s "main" "left") 0) (.lit (s "main" "right") (.nat 2)))⟩],0⟩
def p2 : Program := ⟨[],[⟨"main",1,.plain (.caseOf (s "main" "look")
  (.prim (s "main" "test") .compare (.loc (s "main" "a") 0) (.lit (s "main" "b") (.nat 6)))
  ⟨"order",3⟩ [(0,.lit (s "main" "low") (.nat 6))] (some (.loc (s "main" "rest") 0)))⟩],0⟩
def p3 : Program := ⟨[],[
  ⟨"main",1,.plain (.call (s "main" "startSum") 1 [.loc (s "main" "n") 0])⟩,
  ⟨"sum",1,.plain (.caseOf (s "sum" "look")
    (.prim (s "sum" "test") .compare (.loc (s "sum" "a") 0) (.lit (s "sum" "b") (.nat 0)))
    ⟨"order",3⟩ [(1,.lit (s "sum" "done") (.nat 0))]
    (some (.prim (s "sum" "step") .add (.loc (s "sum" "head") 0)
      (.call (s "sum" "tail") 1 [.prim (s "sum" "dec") .sub (.loc (s "sum" "n2") 0)
        (.lit (s "sum" "one") (.nat 1))]))))⟩],0⟩

def projection (o : Outcome) : Option (Nat × Pair) :=
  match o.result with
  | .returned (.nat v) => some (v, total o.trace)
  | _ => none

def graphProject (p : Program) (x : Value) (g : Pair) : Option (Nat × Pair) :=
  (runFor p none 500 (LoomE4.start x g)).bind projection

theorem graphRun {p x g v paid} (h : graphProject p x g = some (v,paid)) :
    ∃ o, Runs p none x g o ∧ o.result = .returned (.nat v) ∧ total o.trace = paid := by
  unfold graphProject at h
  cases he : runFor p none 500 (LoomE4.start x g) with
  | none => simp [he] at h
  | some o =>
    simp only [he, Option.bind_some] at h
    unfold projection at h
    split at h <;> try contradiction
    rename_i w hw
    obtain h' := Option.some.inj h
    cases h'
    exact ⟨o,runFor_ends he,hw,rfl⟩

theorem graph1 : ∃ o, Runs p1 none (.nat 3) ⟨32,3⟩ o ∧
    o.result = .returned (.nat 5) ∧ total o.trace = ⟨32,3⟩ :=
  graphRun rfl
theorem graph2 : ∃ o, Runs p2 none (.nat 2) ⟨1000,200⟩ o ∧
    o.result = .returned (.nat 6) ∧ total o.trace = ⟨29,2⟩ :=
  graphRun rfl
theorem graph3 : ∃ o, Runs p3 none (.nat 3) ⟨1000,200⟩ o ∧
    o.result = .returned (.nat 6) ∧ total o.trace = ⟨276,18⟩ :=
  graphRun rfl

-- The conditional bridge has explicit actual decode and graph hypotheses.
theorem graph_to_file {bytes : ByteArray} {d : Document} {st : Decode.Start}
    {p : Program} {x : Value} {g : Pair} {v : Nat} {paid : Pair}
    (hd : documentOfBytes bytes = .ok d) (hg : d.grounds = [])
    (hs : d.start = .ok st) (hp : st.program=p) (hx : st.input=x)
    (hk : st.allowance=g) (hσ : st.schedule=none)
    (hr : ∃ o, Runs p none x g o ∧ o.result = .returned (.nat v) ∧ total o.trace=paid) :
    ∃ o, Runs st.program st.schedule st.input st.allowance o ∧ o.result = .returned (.nat v) ∧
      total o.trace=paid := by
  rw [hp,hx,hk,hσ]
  exact hr

#print axioms graph1
#print axioms graph2
#print axioms graph3
#print axioms graph_to_file
end LoomE4.FileExamples656
