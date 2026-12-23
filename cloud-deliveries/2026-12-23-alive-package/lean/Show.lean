import LoomE3.Alive.Limit
import LoomE3.Decode
/- One start document per line: prints the LiveChecks of its run, the refusal at L = largest - 1, and what was paid by then. -/
open LoomE3 LoomE3.Names
def show1 (l : LiveCheck) : String := s!"{l.site.definition}.{l.site.occurrence} {l.values} {l.calls} {l.growth}"
def main (args : List String) : IO UInt32 := do
  for line in ← IO.FS.lines args.head! do
    match Decode.document line with
    | .error e => IO.println s!"refused {e}"
    | .ok d =>
      match d.start with
      | .error e => IO.println s!"refused {e}"
      | .ok s =>
        if !d.grounds.isEmpty then IO.println "grounds" else
        let cs := liveChecks s.names s.program s.schedule s.input s.allowance
        let top := largest cs
        let last := if top = 0 then "none" else
          match liveRun s.names s.program s.schedule s.input s.allowance (top - 1) with
          | .live l c => let p := total (c.trace.map NEvent.base); s!"live {show1 l} {p.W} {p.C}"
          | .old _ => "old"
        IO.println (";".intercalate (cs.map show1) ++ "|" ++ last ++ "|" ++ toString (largestAlive s.names s.program s.schedule s.input s.allowance (top - 1)))
  return 0
