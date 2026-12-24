import Shelf.Walk.ValueArrays
namespace LoomE3.ShortestShelf
open Edges CertifiedWalk
set_option maxRecDepth 30000
set_option linter.unusedSimpArgs false
def checkOK (q : Input) : Bool :=
  decide (1 ≤ q.n) && (isVertex q.n q.s && (isVertex q.n q.t && q.G.all (Edge.good q.n)))
def encodeCert (q : Input) (cert : Value) : Value := .tuple [.nat q.n,.nat q.s,.nat q.t,q.graph,cert]
def argsCert (q : Input) (cert : Value) : List Value := [q.graph,.nat q.n,.nat q.G.length,.nat q.s,.nat q.t,cert]
theorem graph_len (q:Input) : (lengthEvent q.graph).2 = .nat q.G.length := by simp [Input.graph,len_tuple]
theorem check_value (q:Input) (cert:Value) :
  program.value 2 [encodeCert q cert] = if checkOK q then program.value 3 (argsCert q cert) else some Edges.no := by
  rw [check_def,checkBody]
  have hgraph:=edgesValid_value q.G q.n 0 (by omega)
  simp only [List.drop_zero] at hgraph
  change program.value 7 [q.graph,.nat q.n,.nat q.G.length,.nat 0] = _ at hgraph
  simp (config := {maxSteps:=1000000}) only [ev,evs,evArms,evElse,Option.bind_some,List.getElem?_cons_zero,List.getElem?_cons_succ,
    encodeCert,len_tuple,List.length_cons,List.length_nil,get_nat,List.getElem?_cons_zero,List.getElem?_cons_succ,Option.getD,eq_value,
    Edges.bool,Value.empty,truth,Option.some.injEq,Choice.mk.injEq,ite_true,ite_false,reduceCtorEq]
  simp (config := {maxSteps:=1000000}) only [graph_len,le_value,vertex_value,natok_value,yesV,Edges.yes,hgraph,checkOK,argsCert]
  by_cases hn:1≤q.n <;> by_cases hs:isVertex q.n q.s=true <;> by_cases ht:isVertex q.n q.t=true <;> by_cases hg:q.G.all (Edge.good q.n)=true <;>
    try simp only [Bool.not_eq_true] at hs ht hg
  all_goals
    simp [hn,hs,ht,hg,Edges.no,Edges.bool,Value.empty,truth,evArms,Option.getD,eq_value,le_value,vertex_value,natok_value,yesV,Edges.yes,graph_len,hgraph]
theorem dispatch0_value (q:Input) :
    program.value 3 q.args = program.value 9 q.args := by
  rw [dispatch_def,dispatchBody]
  simp [Input.args,Input.cert,ev,evs,evArms,evElse,get_first,le_value,eq_value,Edges.bool,Value.empty,truth]
def noPathCert (q:Input) : Value := .tuple [.nat 1,maskVal q.S]
def negativeCert (v:Nat) (pre cyc post:List Nat) : Value := .tuple [.nat 2,.nat v,maskVal pre,maskVal cyc,maskVal post]
def noPathResult : Value := .case ⟨"no-path",1⟩ 0 .empty
def unboundedResult : Value := .case ⟨"unbounded",1⟩ 0 .empty
theorem dispatch1_value (q:Input) :
    program.value 3 (argsCert q (noPathCert q)) = program.value 19 (argsCert q (noPathCert q)) := by
  rw [dispatch_def,dispatchBody]
  simp [argsCert,noPathCert,ev,evs,evArms,evElse,get_first,le_value,eq_value,Edges.bool,Value.empty,truth]
theorem dispatch2_value (q:Input) (v:Nat) (pre cyc post:List Nat) :
    program.value 3 (argsCert q (negativeCert v pre cyc post)) = program.value 18 (argsCert q (negativeCert v pre cyc post)) := by
  rw [dispatch_def,dispatchBody]
  simp [argsCert,negativeCert,ev,evs,evArms,evElse,get_first,le_value,eq_value,Edges.bool,Value.empty,truth]
#print axioms check_value
#print axioms dispatch0_value
end LoomE3.ShortestShelf
