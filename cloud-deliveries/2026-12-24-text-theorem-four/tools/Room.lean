import Text.Source
/- Are the four sizes in a text just those that L15 gives, not only large enough? usage, in the folder E3-text, with the documents that `accepts` takes:
lake env lean --run Room.lean LIST. It uses the definitions of Check.lean, which it must be put behind: cat Check.lean without `main`, then this. -/
def main : List String → IO Unit
  | list :: _ => do
    let mut (same, larger, other) := (0, 0, 0)
    for line in ← IO.FS.lines list do
      let [doc, text] := line.splitOn " " | continue
      match sourceOf (← IO.FS.readFile doc), LoomText.read (← IO.FS.readFile text) with
      | .ok p, some t =>
        let l := p.needs 64
        if [l.getD 0 0 + 1, l.getD 1 0, l.getD 2 0, l.getD 3 0] = [t.tickets, t.sets, t.positions, t.subjects] then same := same + 1
        else larger := larger + 1; IO.println s!"{text} {l} {t.tickets} {t.sets} {t.positions} {t.subjects}"
      | _, _ => other := other + 1
    IO.println s!"the same: {same}, not the same: {larger}, not of this kind: {other}"
  | _ => pure ()
