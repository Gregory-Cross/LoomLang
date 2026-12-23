import LoomE3.Rules
import LoomE3.Admission
namespace LoomE3
/-- PROPOSED statement only, NOT kernel checked. Converse of program_returns. -/
def ReturnRulesComplete : Prop :=
  ∀ (P : Program) (x v : Value) (d : Def) (e : Expr) (k : Pair) (o : Outcome),
    P.admitted = true → x.ok P = true →
    P.defs[P.entry]? = some d → d.body = .plain e →
    Runs P none x k o → o.result = .returned v →
    ∃ p : Pair, Computes P [x] e v p ∧ total o.trace = entryQuote.price + p
end LoomE3
