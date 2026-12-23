import LoomE3.Programs.Sum
import LoomE3.Programs.Gcd
import LoomE3.Programs.Search
/-
Small cases, decided by Lean at build time: programs that the checks before entry must accept or refuse,
and the clauses of matching and case analysis.
-/
namespace LoomE3.Checks

def s : Site := ⟨"d", "n"⟩
def one (e : Expr) : Program := ⟨[], [⟨"d", 1, .plain e⟩], 0⟩
def lit0 : Expr := .lit s (.nat 0)
def analysis : Expr := .caseOf s (.loc s 0) option [] (some lit0)

example : Sum.program.enters none (.nat 3) = true := by decide
example : Gcd.program.enters none (.tuple [.nat 3, .nat 0]) = true := by decide
example : Search.program.enters none (.tuple [.nat 3, Search.encode [1, 3]]) = true := by decide
example : Search.program.inA3a = false := by decide
example : Sum.program.inA3a = false := by decide
example : (one (.len s lit0)).inA3a = true := by decide

-- an analysis as operand of a primitive, bare and through a let; not through a tuple
example : (one analysis).screened = true := by decide
example : (one (.len s analysis)).screened = false := by decide
example : (one (.prim s .add lit0 (.letIn s lit0 analysis))).screened = false := by decide
example : (one (.len s (.tup s [analysis]))).screened = true := by decide
-- the same in a definition that is not reached, and in one that is
example : (Program.mk [] [⟨"d", 1, .plain lit0⟩, ⟨"e", 1, .plain (.len s analysis)⟩] 0).screened = true := by decide
example : (Program.mk [] [⟨"d", 1, .plain (.call s 1 [lit0])⟩, ⟨"e", 1, .plain (.len s analysis)⟩] 0).screened
    = false := by decide

-- refused programs
example : (one (.loc s 1)).admitted = false := by decide
example : (one (.call s 0 [])).admitted = false := by decide
example : (one (.call s 0 [lit0, lit0])).admitted = false := by decide
example : (one (.cas s ⟨"a", 1⟩ 0 lit0)).admitted = false := by decide
example : (one (.cas s option 2 lit0)).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0)] none)).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0), (1, lit0)] (some lit0))).admitted = false := by decide
example : (one (.caseOf s lit0 option [(1, lit0), (0, lit0)] none)).admitted = true := by decide
example : (Program.mk [⟨"option", 2⟩] [⟨"d", 1, .plain lit0⟩] 0).admitted = false := by decide
example : (Program.mk [] [⟨"d", 1, .ruled [⟨[.var], lit0⟩]⟩] 0).admitted = false := by decide
example : (Value.case option 5 .empty).ok (one lit0) = false := by decide

-- schedules
example : (one lit0).scheduleOk (some ⟨s, 0, .hold, "x"⟩) = false := by decide
example : (one lit0).scheduleOk (some ⟨s, 1, .hold, "x"⟩) = true := by decide
example : (one lit0).scheduleOk (some ⟨⟨"d", "entry"⟩, 1, .hold, "x"⟩) = true := by decide
example : (one lit0).scheduleOk (some ⟨⟨"d", "m"⟩, 1, .hold, "x"⟩) = false := by decide

/-! Matching and analysis. Each clause of the pages has a case of its own here, since a comparison of runs
can miss a clause that its starts do not reach. Expected answers are from MATCH.md and ANALYSIS.md. -/

def a3 : Choice := ⟨"a", 3⟩
def n (k : Nat) : Value := .nat k

-- a variable takes any value; a constructor needs the same name, count and number
example : Pattern.var.fit (n 5) = some [n 5] := rfl
example : (Pattern.con1 a3 1 .var).fit (.case a3 1 (n 5)) = some [n 5] := rfl
example : (Pattern.con1 a3 1 .var).fit (.case a3 2 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.case ⟨"b", 3⟩ 1 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.case ⟨"a", 2⟩ 1 (n 5)) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (n 1) = none := rfl
example : (Pattern.con1 a3 1 .var).fit (.tuple [n 1]) = none := rfl
-- without a child it needs the empty tuple
example : (Pattern.con0 a3 1).fit (.case a3 1 .empty) = some [] := rfl
example : (Pattern.con0 a3 1).fit (.case a3 1 (n 0)) = none := rfl
example : (Pattern.con0 a3 1).fit (.case a3 1 (.tuple [n 0])) = none := rfl
example : (Pattern.con0 a3 1).fit (.case a3 0 .empty) = none := rfl
example : (Pattern.con0 a3 1).fit (.case ⟨"a", 2⟩ 1 .empty) = none := rfl
example : (Pattern.con0 a3 1).fit .empty = none := rfl
-- depth two, and the whole head in order of the parameters
example : (Pattern.con1 a3 0 (.con1 option 1 .var)).fit (.case a3 0 (.case option 1 (n 7))) = some [n 7] := rfl
example : (Pattern.con1 a3 0 (.con1 option 1 .var)).fit (.case a3 0 (.case option 0 (n 7))) = none := rfl
example : fitHead [.var, .con0 a3 1, .var] [n 1, .case a3 1 .empty, n 2] = some [n 1, n 2] := rfl
example : fitHead [.var, .con0 a3 1, .var] [n 1, .case a3 2 .empty, n 2] = none := rfl
-- the first rule that matches, not a later one; none if none matches
example : (firstMatch [⟨[.con0 a3 1], .loc s 0⟩, ⟨[.var], .loc s 1⟩, ⟨[.var], .loc s 2⟩] [n 1]).map Prod.snd
    = some (.loc s 1) := rfl
example : firstMatch [⟨[.con0 a3 1], .loc s 0⟩, ⟨[.con0 a3 2], .loc s 1⟩] [n 1] = none := rfl

-- analysis: branch with the payload bound innermost, else in the old environment, outside none
def arms : List (Nat × Expr) := [(2, .loc s 0), (0, .loc s 1)]
example : analyse [n 9] a3 arms (some lit0) (.case a3 0 (n 4)) = some (.eval [n 4, n 9] (.loc s 1)) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case a3 2 (n 4)) = some (.eval [n 4, n 9] (.loc s 0)) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case a3 1 (n 4)) = some (.eval [n 9] lit0) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case ⟨"a", 2⟩ 0 (n 4)) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (.case ⟨"b", 3⟩ 0 (n 4)) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (n 0) = some (.ret .none) := rfl
example : analyse [n 9] a3 arms (some lit0) (.tuple [n 0]) = some (.ret .none) := rfl

end LoomE3.Checks
