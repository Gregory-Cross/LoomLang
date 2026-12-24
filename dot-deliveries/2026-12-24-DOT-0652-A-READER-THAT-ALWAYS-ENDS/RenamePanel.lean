import LoomE4.Decode
open LoomE4 LoomE4.Decode
def observation (line:String) : Option (Value × Pair) := do
  let .ok doc := document line | none
  if !doc.grounds.isEmpty then none else
  let .ok s := doc.start | none
  let out ← runFor s.program s.schedule 1000 (start s.input s.allowance)
  let .returned v := out.result | none
  some (v,total out.trace)
def main (args:List String) : IO Unit := do
  let [file] := args | throw (IO.userError "one file")
  let text ← IO.FS.readFile file
  let rows := (text.splitOn "\n").filter (!·.isEmpty)
  for (a,b) in rows.zipIdx.filterMap (fun (a,i)=>if i%2==0 then (rows[i+1]?).map (fun b=>(a,b)) else none) do
    match observation a, observation b with
    | some (v,k),some (v',k') => IO.println s!"equal={v==v' && k==k'}"
    | _,_ => IO.println "incomplete"
