import Checker705
import Count705
open Refute705
set_option maxRecDepth 100000
set_option maxHeartbeats 10000000
def shelf1 : Input := ⟨[[⟨0,true⟩,⟨1,true⟩,⟨2,true⟩],[⟨3,true⟩,⟨4,true⟩,⟨5,true⟩],[⟨6,true⟩,⟨7,true⟩,⟨8,true⟩],[⟨9,true⟩,⟨10,true⟩,⟨11,true⟩],[⟨12,true⟩,⟨13,true⟩,⟨14,true⟩],[⟨15,true⟩,⟨16,true⟩,⟨17,true⟩],[⟨0,false⟩,⟨3,false⟩],[⟨1,false⟩,⟨4,false⟩],[⟨2,false⟩,⟨5,false⟩],[⟨0,false⟩,⟨6,false⟩],[⟨1,false⟩,⟨7,false⟩],[⟨2,false⟩,⟨8,false⟩],[⟨0,false⟩,⟨9,false⟩],[⟨1,false⟩,⟨10,false⟩],[⟨2,false⟩,⟨11,false⟩],[⟨0,false⟩,⟨12,false⟩],[⟨1,false⟩,⟨13,false⟩],[⟨2,false⟩,⟨14,false⟩],[⟨0,false⟩,⟨15,false⟩],[⟨1,false⟩,⟨16,false⟩],[⟨2,false⟩,⟨17,false⟩],[⟨3,false⟩,⟨6,false⟩],[⟨4,false⟩,⟨7,false⟩],[⟨5,false⟩,⟨8,false⟩],[⟨6,false⟩,⟨9,false⟩],[⟨7,false⟩,⟨10,false⟩],[⟨8,false⟩,⟨11,false⟩],[⟨9,false⟩,⟨12,false⟩],[⟨10,false⟩,⟨13,false⟩],[⟨11,false⟩,⟨14,false⟩],[⟨12,false⟩,⟨15,false⟩],[⟨13,false⟩,⟨16,false⟩],[⟨14,false⟩,⟨17,false⟩],[⟨3,false⟩,⟨15,false⟩],[⟨4,false⟩,⟨16,false⟩],[⟨5,false⟩,⟨17,false⟩]],[⟨[⟨0,true⟩,⟨1,true⟩,⟨3,true⟩],[0,8,11,14,17,20,1,22,34,2,5,24,30,3,4,28]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨3,false⟩],[0,11,14,17,20,21,33,2,5,25,31,3,4,27]⟩,⟨[⟨0,true⟩,⟨1,true⟩],[36,37]⟩,⟨[⟨1,false⟩,⟨3,true⟩],[7,10,13,16,19,1,23,35,2,5,24,30,3,4,29]⟩,⟨[⟨1,false⟩,⟨3,false⟩],[10,13,16,19,21,33,2,5,26,32,3,4,27]⟩,⟨[⟨0,true⟩],[38,39,40]⟩,⟨[⟨0,false⟩,⟨4,true⟩],[6,9,12,15,18,1,23,35,2,5,25,31,3,4,29]⟩,⟨[⟨0,false⟩,⟨4,false⟩],[9,12,15,18,22,34,2,5,26,32,3,4,28]⟩,⟨[],[41,42,43]⟩]⟩
def shelf2 : Input := ⟨[[⟨0,true⟩,⟨1,true⟩,⟨2,true⟩],[⟨3,true⟩,⟨4,true⟩,⟨5,true⟩],[⟨6,true⟩,⟨7,true⟩,⟨8,true⟩],[⟨9,true⟩,⟨10,true⟩,⟨11,true⟩],[⟨12,true⟩,⟨13,true⟩,⟨14,true⟩],[⟨15,true⟩,⟨16,true⟩,⟨17,true⟩],[⟨0,false⟩,⟨3,false⟩],[⟨1,false⟩,⟨4,false⟩],[⟨2,false⟩,⟨5,false⟩],[⟨0,false⟩,⟨6,false⟩],[⟨1,false⟩,⟨7,false⟩],[⟨2,false⟩,⟨8,false⟩],[⟨0,false⟩,⟨9,false⟩],[⟨1,false⟩,⟨10,false⟩],[⟨2,false⟩,⟨11,false⟩],[⟨0,false⟩,⟨12,false⟩],[⟨1,false⟩,⟨13,false⟩],[⟨2,false⟩,⟨14,false⟩],[⟨0,false⟩,⟨15,false⟩],[⟨1,false⟩,⟨16,false⟩],[⟨2,false⟩,⟨17,false⟩],[⟨3,false⟩,⟨6,false⟩],[⟨4,false⟩,⟨7,false⟩],[⟨5,false⟩,⟨8,false⟩],[⟨6,false⟩,⟨9,false⟩],[⟨7,false⟩,⟨10,false⟩],[⟨8,false⟩,⟨11,false⟩],[⟨9,false⟩,⟨12,false⟩],[⟨10,false⟩,⟨13,false⟩],[⟨11,false⟩,⟨14,false⟩],[⟨12,false⟩,⟨15,false⟩],[⟨13,false⟩,⟨16,false⟩],[⟨14,false⟩,⟨17,false⟩],[⟨3,false⟩,⟨15,false⟩],[⟨4,false⟩,⟨16,false⟩],[⟨5,false⟩,⟨17,false⟩]],[⟨[⟨0,true⟩,⟨1,true⟩,⟨3,true⟩],[0,8,11,14,17,20,1,22,34,2,5,24,30,3,4,28]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨3,false⟩],[0,11,14,17,20,21,33,2,5,25,31,3,4,27]⟩,⟨[⟨0,true⟩,⟨1,true⟩],[36]⟩,⟨[⟨1,false⟩,⟨3,true⟩],[7,10,13,16,19,1,23,35,2,5,24,30,3,4,29]⟩,⟨[⟨1,false⟩,⟨3,false⟩],[10,13,16,19,21,33,2,5,26,32,3,4,27]⟩,⟨[⟨0,true⟩],[38,39,40]⟩,⟨[⟨0,false⟩,⟨4,true⟩],[6,9,12,15,18,1,23,35,2,5,25,31,3,4,29]⟩,⟨[⟨0,false⟩,⟨4,false⟩],[9,12,15,18,22,34,2,5,26,32,3,4,28]⟩,⟨[],[41,42,43]⟩]⟩
def shelf3 : Input := ⟨[[⟨0,false⟩,⟨1,false⟩,⟨5,false⟩],[⟨0,true⟩,⟨1,true⟩,⟨5,true⟩],[⟨0,false⟩,⟨2,false⟩,⟨6,false⟩],[⟨0,true⟩,⟨2,true⟩,⟨6,true⟩],[⟨0,false⟩,⟨3,false⟩,⟨7,false⟩],[⟨0,true⟩,⟨3,true⟩,⟨7,true⟩],[⟨0,false⟩,⟨4,false⟩,⟨8,false⟩],[⟨0,true⟩,⟨4,true⟩,⟨8,true⟩],[⟨1,false⟩,⟨2,false⟩,⟨9,false⟩],[⟨1,true⟩,⟨2,true⟩,⟨9,true⟩],[⟨1,false⟩,⟨3,false⟩,⟨10,false⟩],[⟨1,true⟩,⟨3,true⟩,⟨10,true⟩],[⟨1,false⟩,⟨4,false⟩,⟨11,false⟩],[⟨1,true⟩,⟨4,true⟩,⟨11,true⟩],[⟨2,false⟩,⟨3,false⟩,⟨12,false⟩],[⟨2,true⟩,⟨3,true⟩,⟨12,true⟩],[⟨2,false⟩,⟨4,false⟩,⟨13,false⟩],[⟨2,true⟩,⟨4,true⟩,⟨13,true⟩],[⟨3,false⟩,⟨4,false⟩,⟨14,false⟩],[⟨3,true⟩,⟨4,true⟩,⟨14,true⟩],[⟨5,false⟩,⟨6,false⟩,⟨9,false⟩],[⟨5,true⟩,⟨6,true⟩,⟨9,true⟩],[⟨5,false⟩,⟨7,false⟩,⟨10,false⟩],[⟨5,true⟩,⟨7,true⟩,⟨10,true⟩],[⟨5,false⟩,⟨8,false⟩,⟨11,false⟩],[⟨5,true⟩,⟨8,true⟩,⟨11,true⟩],[⟨6,false⟩,⟨7,false⟩,⟨12,false⟩],[⟨6,true⟩,⟨7,true⟩,⟨12,true⟩],[⟨6,false⟩,⟨8,false⟩,⟨13,false⟩],[⟨6,true⟩,⟨8,true⟩,⟨13,true⟩],[⟨7,false⟩,⟨8,false⟩,⟨14,false⟩],[⟨7,true⟩,⟨8,true⟩,⟨14,true⟩],[⟨9,false⟩,⟨10,false⟩,⟨12,false⟩],[⟨9,true⟩,⟨10,true⟩,⟨12,true⟩],[⟨9,false⟩,⟨11,false⟩,⟨13,false⟩],[⟨9,true⟩,⟨11,true⟩,⟨13,true⟩],[⟨10,false⟩,⟨11,false⟩,⟨14,false⟩],[⟨10,true⟩,⟨11,true⟩,⟨14,true⟩],[⟨12,false⟩,⟨13,false⟩,⟨14,false⟩],[⟨12,true⟩,⟨13,true⟩,⟨14,true⟩]],[⟨[⟨1,false⟩,⟨2,false⟩,⟨4,false⟩],[8,12,16,35]⟩,⟨[⟨0,true⟩,⟨3,true⟩,⟨4,true⟩],[5,7,19,30]⟩,⟨[⟨1,false⟩,⟨2,false⟩,⟨3,false⟩],[8,10,14,33]⟩,⟨[⟨0,true⟩,⟨1,false⟩,⟨2,false⟩],[40,41,42]⟩,⟨[⟨1,false⟩,⟨3,false⟩,⟨4,false⟩],[10,12,18,37]⟩,⟨[⟨0,true⟩,⟨2,true⟩,⟨4,true⟩],[3,7,17,28]⟩,⟨[⟨0,true⟩,⟨1,false⟩,⟨2,true⟩,⟨3,false⟩],[44,45]⟩,⟨[⟨0,true⟩,⟨2,true⟩,⟨3,true⟩],[3,5,15,26]⟩,⟨[⟨0,true⟩,⟨1,false⟩],[43,46,47]⟩,⟨[⟨2,false⟩,⟨3,false⟩,⟨4,false⟩],[14,16,18,39]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨4,true⟩],[1,7,13,24]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨2,false⟩,⟨3,false⟩],[49,50]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨3,true⟩],[1,5,11,22]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨2,false⟩],[51,52]⟩,⟨[⟨0,true⟩,⟨1,true⟩,⟨2,true⟩],[1,3,9,20]⟩,⟨[⟨0,true⟩],[48,53,54]⟩,⟨[⟨1,true⟩,⟨2,true⟩,⟨4,true⟩],[9,13,17,34]⟩,⟨[⟨0,false⟩,⟨3,false⟩,⟨4,false⟩],[4,6,18,31]⟩,⟨[⟨1,true⟩,⟨2,true⟩,⟨3,true⟩],[9,11,15,32]⟩,⟨[⟨0,false⟩,⟨1,true⟩,⟨2,true⟩],[56,57,58]⟩,⟨[⟨1,true⟩,⟨3,true⟩,⟨4,true⟩],[11,13,19,36]⟩,⟨[⟨0,false⟩,⟨2,false⟩,⟨4,false⟩],[2,6,16,29]⟩,⟨[⟨0,false⟩,⟨1,true⟩,⟨2,false⟩,⟨3,true⟩],[60,61]⟩,⟨[⟨0,false⟩,⟨2,false⟩,⟨3,false⟩],[2,4,14,27]⟩,⟨[⟨0,false⟩,⟨1,true⟩],[59,62,63]⟩,⟨[⟨2,true⟩,⟨3,true⟩,⟨4,true⟩],[15,17,19,38]⟩,⟨[⟨0,false⟩,⟨1,false⟩,⟨4,false⟩],[0,6,12,25]⟩,⟨[⟨0,false⟩,⟨1,false⟩,⟨2,true⟩,⟨3,true⟩],[65,66]⟩,⟨[⟨0,false⟩,⟨1,false⟩,⟨3,false⟩],[0,4,10,23]⟩,⟨[⟨0,false⟩,⟨1,false⟩,⟨2,true⟩],[67,68]⟩,⟨[⟨0,false⟩,⟨1,false⟩,⟨2,false⟩],[0,2,8,21]⟩,⟨[],[55,64,69,70]⟩]⟩
def chain (n : Nat) : Input :=
  ⟨[[⟨0,true⟩]] ++ (List.range (n-1)).map (fun i => [⟨i,false⟩,⟨i+1,true⟩]) ++ [[⟨n-1,false⟩]], [⟨[], List.range (n+1)⟩]⟩
def choose (s : String) : Option Input :=
  match s with
  | "shelf1" => some shelf1
  | "shelf2" => some shelf2
  | "shelf3" => some shelf3
  | "chain128" => some (chain 128)
  | "chain256" => some (chain 256)
  | "chain512" => some (chain 512)
  | _ => none
def resultText : Result → String
  | .yes => "yes"
  | .initialBad => "initialBad"
  | .bad k => "bad "++toString k
def main (args : List String) : IO UInt32 := do
  let some name := args.head? | return 2
  let some x := choose name | return 2
  let t0 ← IO.monoNanosNow
  let r := check x
  let text := resultText r.1
  let paid := r.2
  let t1 ← IO.monoNanosNow
  IO.println s!"{name}|{text}|{paid}|{bound x}|{t1-t0}"
  return 0
