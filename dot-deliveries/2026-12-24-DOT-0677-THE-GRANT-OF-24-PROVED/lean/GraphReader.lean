import LoomE4.Decode
open Lean Elab Command LoomE4
namespace Graph668Reader
open LoomE4.Decode
def readGraph (text:String):R Program:=do
 let top ← (← read text).members "shelf"
 let graph ← (← get "shelf" top "program").members "program"
 let entryName ← (← get "program" graph "entry").string "entry"
 let defs ← (← (← get "program" graph "definitions").members "definitions").mapM fun (n,d)=>defDoc n d
 let some idx:=defs.findIdx? (·.name==entryName) | bad "entry"
 let pool ← (← (← get "shelf" top "pool").members "pool").mapM fun (r,e)=>do return (r,← entry e)
 let (_,values) ← (pool.forM fun (r,_)=>discard (build pool [] r)).run []
 let decl ← declarations (← get "shelf" top "declarations")
 let cx:Ctx:=⟨[option,order,truth]++decl,pool,values,defs,true,true⟩
 let (resolved,st) ← (defs.mapM (definition cx)).run {}
 if !st.grounds.isEmpty then bad s!"grounds: {st.grounds}"
 pure ⟨decl,resolved,idx⟩
end Graph668Reader
