import LoomE3.Decode
import LoomE3.Names.Faithful
/-
The names of a start document: which values are installed, and under which names. `Decode.start` has
already accepted the document; this file only reads the labels that `Decode.start` drops.
-/
namespace LoomE3.Names
open LoomE3.Decode

/-- The labels in a pool entry and in the entries below it. -/
partial def closure (pool : Pool) (seen : List String) (r : String) : List String :=
  if seen.contains r then seen
  else match pool.lookup r with
    | some (.tuple rs) => rs.foldl (closure pool) (r :: seen)
    | some (.case _ _ p) => closure pool (r :: seen) p
    | _ => r :: seen

/-- SOURCE reference/ocaml/PROGRAM-INPUT.md: "Install every catalogue natural and only the rooted compounds."
SOURCE reference/ocaml/PROGRAM-INPUT.md: "This field names additional roots."
The roots are the offered value, every written literal and the labels of `builtin_pool`. -/
def catalogue (text : String) : R Catalogue := do
  let top ← (← read text).members "document"
  let pool ← (← (← get "document" top "pool").members "pool").mapM fun (r, e) => do return (r, ← entry e)
  let (_, values) ← (pool.forM fun (r, _) => discard (build pool [] r)).run []
  let admissions ← (← get "document" top "admissions").members "admissions"
  let .arr [.str handle] ← get "document" top "offered" | bad "offered is not one handle"
  let some (.str input) := admissions.lookup handle | bad "offer"
  let reserved ← (← (← get "document" top "builtin_pool").list "builtin_pool").mapM (J.string "builtin_pool")
  let defs ← (← get "program" (← (← get "document" top "program").members "program") "definitions").members "definitions"
  let mut roots := input :: reserved
  for (_, d) in defs do
    for (_, node) in ← (← get "definition" (← d.members "definition") "sites").members "sites" do
      if let .arr [.str "literal", .str r] := node then roots := r :: roots
  let rooted := roots.foldl (closure pool) []
  let entries := pool.filterMap fun (r, e) =>
    let natural := match e with | .nat _ => true | _ => false
    if natural || rooted.contains r then
      (values.lookup r).map fun v => (v, if v = .nat 0 then DocName.zero else .label r)
    else none
  return ⟨entries⟩

end LoomE3.Names
