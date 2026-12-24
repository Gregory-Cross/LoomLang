import NetComplete
import LoomE4.Decode
/- Reads start documents with the repository's own reader (LoomE4.Decode), compares the program read with the
   program of the theorems by their full printed form (derived Repr), and runs the model. One document per line. -/
open LoomE4
instance : Nonempty (End × Nat × Nat) := ⟨(.malformed, 0, 0)⟩
/-- The model's own `step`, with the events forgotten after each one: they only number the visits, which matter to a scheduled
interruption alone. Keeps the work and construction paid. -/
partial def go (P : Program) (c : Config) (w n : Nat) : End × Nat × Nat :=
  match step P none c with
  | .go c' => go P {c' with trace := []} (w + (total c'.trace).W) (n + (total c'.trace).C)
  | .stop o => (o.result, w, n)
def main (a : List String) : IO UInt32 := do
  for f in a do
    match Decode.documentOfBytes (← IO.FS.readBinFile f) with
    | .error e => IO.println s!"{f} not read: {e}"
    | .ok d =>
      if !d.grounds.isEmpty then IO.println s!"{f} grounds {d.grounds}" else
      match d.start with
      | .error e => IO.println s!"{f} no start: {e}"
      | .ok s =>
        let x := toString (repr s.program); let y := toString (repr Net600.program)
        let (e, w, n) := go s.program (start s.input s.allowance) 0 0
        let r := match e with
          | .returned v => (toString (repr v)).replace "\n" " " | .cut _ => "cut" | .failed _ _ => "failed" | .interrupted _ _ => "interrupted" | .malformed => "malformed"
        IO.println s!"{f} same program: {x == y} (chars {x.length}) result {r} price {w} {n}"
  return 0
