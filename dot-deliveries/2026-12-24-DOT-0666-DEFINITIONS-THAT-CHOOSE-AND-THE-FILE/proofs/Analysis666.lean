import Definition661
namespace LoomE4.Document652
open LoomE4.Decode
set_option maxHeartbeats 6000000
set_option maxRecDepth 100000

-- These are a proof-only factoring of the actual case_of branch, checked
-- against exprStep below. Do not alter any evaluator or reader.
def analysisPrefix666 (cx:Ctx)(own name:String)(arms:List J)(els:J):M Choice := do
  if !cx.rows then ground "missing-operation-row"
  let numbers ← arms.mapM fun
    | .arr [.num j, _] => pure j
    | _ => bad s!"branch at {own}"
  let mut before := []
  for j in numbers do
    if before.contains j then ground "duplicate-branch-number"
    before := j :: before
  match cx.resolve name with
  | some (some c) => do
    for j in numbers do if c.count ≤ j then ground "branch-number-out-of-range"
    if els == .null ∧ (numbers.eraseDups.filter (· < c.count)).length < c.count then ground "incomplete-case-coverage"
    pure c
  | some none => pure ⟨name, 0⟩
  | none => do ground "undeclared-analysis-choice"; pure ⟨name, 0⟩

def armStep666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)(own:String):
  J×Nat→M (Nat×Expr)
  | (.arr [.num j, b], i) => do return (j, ← go cx d (s!"{own}.b{i}" :: scope) b)
  | _ => bad s!"branch at {own}"

def elseStep666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)(els:J):M (Option Expr) :=
  if els == .null then pure none else some <$> go cx d scope els

def analysisRun666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)
    (o:String)(subject:J)(name:String)(arms:List J)(els:J):M Expr := do
  let own := s!"{d.name}.{o}"
  let c ← analysisPrefix666 cx own name arms els
  let e ← go cx d scope subject
  let bs ← arms.zipIdx.mapM (armStep666 go cx d scope own)
  let eelse ← elseStep666 go cx d scope els
  return .caseOf ⟨d.name,o⟩ e c bs eelse

theorem analysis_step_eq666 (go:Ctx→DefDoc→List String→J→M Expr)(cx:Ctx)(d:DefDoc)(scope:List String)
    (o:String)(subject:J)(name:String)(arms:List J)(els:J)(st:St)
    (hs:d.sites.lookup o=some (.arr [.str "case_of",subject,.str name,.arr arms,els]))
    (fresh:st.seen.contains o=false):
  (exprStep go cx d scope (.str o)).run st =
  (analysisRun666 go cx d scope o subject name arms els).run (seenAt st o) := by
  have hn:o∉st.seen:=by simpa using fresh
  cases hrows:cx.rows <;> cases hc:cx.resolve name <;> cases he:els == .null
  all_goals try (rename_i opt; cases opt)
  all_goals simp [exprStep,J.string,hs,hn,analysisRun666,analysisPrefix666,elseStep666,hrows,hc,he,seenAt,bind_assoc]
  all_goals repeat' first | rfl | funext x | (split <;> simp_all [armStep666]) | congr 1
#print axioms analysis_step_eq666
end LoomE4.Document652
