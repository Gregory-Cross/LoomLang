"""Is each document of ../docs/b_rows.py seen to fail?   python3 rows_fail.py STARTS.jsonl PART PARTS > ../results/rows-seen.tsv
One fault, planted where program.ml writes a line and pointed by LOOM_FAULT at one shape of line: the event, how it ends, and the row's name where the line has one.
In a line of that shape the visit is one too high. The document must fail, and the first 552 say how many of them see the same fault."""
import json, os, re, sys
import lab
FAULT = '''let spoil record =
  match Sys.getenv_opt "LOOM_FAULT", record with
    | Some f, Json.Dict fields when List.mem_assoc "event" fields ->
      let b = Buffer.create 4096 in Json.add_to_buffer b record; let text = Buffer.contents b in
      let has w = match String.index_opt w '=' with
        | Some i -> (match List.assoc_opt (String.sub w 0 i) fields with Some (Json.Str v) -> v = String.sub w (i + 1) (String.length w - i - 1) | _ -> false)
        | None -> let n = String.length w in let rec go i = i + n <= String.length text && (String.sub text i n = w || go (i + 1)) in go 0 in
      if List.for_all has (String.split_on_char '|' f)
      then Json.Dict (List.map (fun (k, v) -> match k, v with "visit", Json.Num n -> k, Json.Num (Nat.add n Nat.one) | _ -> k, v) fields) else record
    | _ -> record
'''


def shape(line):
    e = json.loads(line); t = [f"event={e['event']}", f"phase={e['phase']}"]
    stop = e["terminal"].get("stop") or {}
    if "after" in stop: t.append(f'"after":"{stop["after"]}"')
    if "axis" in stop: t.append(f'"axis":"{stop["axis"]}"')
    route = [r for r in re.findall(r'"(?:route|price_row)":"([^"]*)"', line) if r != "unreached"]
    return "|".join(t + [f'"{r}"' for r in route[:1]])


def main():
    ev, why = lab.build(lab.WORK / f"rows{sys.argv[2]}", [lab.replaced("program.ml", "let serialize buffer record =\n", FAULT + "let serialize buffer record =\n  let record = spoil record in\n"),
        lab.replaced("program.ml", "let emit out record =\n", "let emit out record =\n  let record = spoil record in\n")])
    if not ev: sys.exit(why)
    assert not lab.seen_by(ev, lab.e4()), "without LOOM_FAULT nothing differs"
    if sys.argv[2] == "0": print("document\tthe line that is spoilt\tit fails\tof the first 552 fail")
    old = {}; bad = 0
    for l in open(sys.argv[1], "rb").read().split(b"\n")[:-1][int(sys.argv[2])::int(sys.argv[3])]:
        n = json.loads(l)["start"]
        if not n.startswith("row-"): continue
        os.environ.pop("LOOM_FAULT", None); right = lab.run(ev, l + b"\n", "ordinary"); lines = [x for x in right[1].decode().splitlines() if '"kind":"private-event"' in x]
        f = shape(lines[-1]); os.environ["LOOM_FAULT"] = f; fails = lab.run(ev, l + b"\n", "ordinary") != right and lab.run(ev, l + b"\n", "linked-exact")[1] != right[1]
        if f not in old: old[f] = len(lab.seen_by(ev, lab.e4()))
        bad += not fails; print(n, f, "yes" if fails else "NO", old[f], sep="\t", flush=True)
    sys.exit(bad > 0)


if __name__ == "__main__": main()
