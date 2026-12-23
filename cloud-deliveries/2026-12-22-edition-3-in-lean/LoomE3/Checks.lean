import LoomE3.Programs.Sum
import LoomE3.Programs.Gcd
import LoomE3.Programs.Search
/-
Small cases that the checks before entry must accept or refuse. Lean decides each one at build time.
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

end LoomE3.Checks
