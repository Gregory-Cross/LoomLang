"""Plants one fault at a time in the patched program.ml, builds, and asks which population of starts notices it.
Usage: plant.py STAGED_BUILD E4.mjs STARTS_FOLDER SCRATCH PART/PARTS [WORD]
STAGED_BUILD: the folder of a regular Linux build of the patch (its staged program.ml is edited, the other objects are reused).
STARTS_FOLDER: author.txt pairs.txt edges.txt formed.txt programs.txt long.txt, own.txt from starts.mjs. Order: all populations are asked.
With PATCH=2 in the environment: the faults of the second patch, on a build of it with the stand-in for the names, in mode raw."""
import collections, json, os, re, shutil, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
build, e4, starts, scratch = map(Path, sys.argv[1:5]); part, parts = map(int, sys.argv[5].split("/")); word = sys.argv[6] if len(sys.argv) > 6 else ""
F = [
 ("none (control)", "", ""),
 ("and: R of the wider operand", "let r = match op with And -> min a b | _ -> widest in", "let r = widest in"),
 ("xor: S to a at equal widths", "(n (max 1 (a - 1)))", "(n a)"),
 ("or: S as for xor", "| Xor when a = b ->", "| (Xor | Or) when a = b ->"),
 ("and: S an interval at equal widths", "And -> if a = b then Widths.Set [n a] else", "And ->"),
 ("digitwise: gamma one step short", "(n (2 * (widest + 1)))", "(n (2 * widest + 1))"),
 ("digitwise: gamma by the narrower for and", "(n (2 * (widest + 1)))", "(n (2 * (r + 1)))"),
 ("shr: far row one width later", "let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in", "let wide = Nat.compare (n b) (Nat.add Nat.one (Nat.bits (n a))) > 0 in"),
 ("shr: far row when the amount only may be too great", "let wide = Nat.compare (n b) (Nat.bits (n a)) > 0 in", "let wide = Nat.compare (n b) (Nat.bits (n a)) >= 0 in"),
 ("shr: L = 1 at b = 1", "let least = if wide || b = 1 then 0", "let least = if wide then 0"),
 ("shr: lower end of S not raised to 1", "(n (max 1 (a - (1 lsl b - 1))))", "(n (max 0 (a - (1 lsl b - 1))))"),
 ("shr: gamma of the far row b+1", "(n (if wide then 1 else b + r))", "(n (b + r))"),
 ("shr: no header_size", "if quote.Bits.from_headers\n            then [", "if false\n            then ["),
 ("shr: a SizePass on the far row", "if not from_headers then\n", "if true then\n"),
 ("shl: certificate one later", "(Nat.add (Nat.bits available_work) (n 2)) >= 0", "(Nat.add (Nat.bits available_work) (n 3)) >= 0"),
 ("shl: certificate one earlier", "(Nat.add (Nat.bits available_work) (n 2)) >= 0", "(Nat.add (Nat.bits available_work) (n 1)) >= 0"),
 ("shl: p by a and not by R", "{ price = price r r (plus", "{ price = price r (n a) (plus"),
 ("shl: gamma b+R", "(plus [n (b + 1); r])", "(plus [n b; r])"),
 ("shl: point missing at a = 1", "if a >= 2 || b = 1 then interval low r", "if true then interval low r"),
 ("shl: point also at b = 1", "if a >= 2 || b = 1 then interval low r", "if a >= 2 then interval low r"),
 ("shl: L = 1 at b = 1", "let least = if b = 1 then Nat.zero else", "let least = if false then Nat.zero else"),
 ("certified: power of the lower end b", "plus = n a; power = b - 1 }", "plus = n a; power = b }"),
 ("certified: lower end at C = its value not 0", "(Nat.add (two_to power) plus) minus > 0", "(Nat.add (two_to power) plus) minus >= 0"),
 ("certified: plus forgotten in the comparison", "(Nat.add (two_to power) plus) minus > 0", "(two_to power) minus > 0"),
 ("certified: power bound one looser", "(Nat.of_int power) (Nat.bits minus) >= 0", "(Nat.add Nat.one (Nat.of_int power)) (Nat.bits minus) >= 0"),
 ("D: point and lower end at 0 not joined", "if Nat.equal point Nat.zero && is_zero low then", "if false then"),
 ("D: point at 0 joined with any lower end", "if Nat.equal point Nat.zero && is_zero low then", "if Nat.equal point Nat.zero then"),
 ("minimum of a point and interval is its lower end", "| Point_interval (point, _, _) -> Number point", "| Point_interval (_, low, _) -> low"),
 ("certificate without the width", 'power",i (right_width - 1)', 'power",i right_width'),
 ("size pass of and goes from the wider width", "top ((match op with And -> min a b | _ -> max a b) - 1)", "top (max a b - 1)"),
 ("digitwise: emission stops one early", "for index = 0 to width - 1 do keep index", "for index = 0 to width - 2 do keep index"),
 ("xor computed as or", "Xor -> x lxor y", "Xor -> x lor y"),
 ("shl: no zero test", 'if a = 1 && read "zero-test" 1 0 = 0 then', "if false then"),
 ("shl: zero test for every width", 'if a = 1 && read "zero-test" 1 0 = 0 then', 'if read "zero-test" 1 0 = 0 && a = 1 then'),
 ("shl: zero test before the amount", '      let shift = amount b read in\n      if a = 1 && read "zero-test" 1 0 = 0', '      let zero = a = 1 && read "zero-test" 1 0 = 0 in let shift = amount b read in\n      if zero'),
 ("shr: emission reads from digit 0", "for index = shift to a - 1 do keep (index - shift) (read \"copy\" 1 index) done", "for index = 0 to a - 1 do let d = read \"copy\" 1 index in if index >= shift then keep (index - shift) d done"),
 ("ranges: order by first read and not by operand", "List.sort (fun x y -> compare x.position y.position)", "Fun.id"),
 ("ranges: SizePass ranges kept for the Stage", 'ranges := []; "digit_ranges",shown in', '"digit_ranges",shown in'),
 ("wrong kind: old route name", '?wrong:(match row with `Bits op -> Some (bitwise_name op ^ ".wrong-kind") | _ -> None)', "?wrong:None"),
 ("wrong kind: primitive keeps the old name", "let route = match plan.route, wrong with B8.Wrong_kind, Some name -> name | _ -> B8.name plan.route in", "let route = B8.name plan.route in"),
 ("a stop at hold names the row", "| `Bits _ -> None in\n    let ready", "| `Bits op -> Some (Bits.row op) in\n    let ready"),
 ("price_row is the bare operation", "kind, Bits.row op, Bits.row op in", "kind, Bits.row op, operation in"),
 ("work deficit missing on a plain refusal", "cut_for_work (Some (Nat.sub_trunc work available_work)) false", "cut_for_work None false"),
 ("amount: digits taken from the low end", "down (b - 1) Nat.zero", "let rec up index n = if index = b then n else up (index + 1) (let twice = Nat.add n n in if read \"amount\" 2 index = 1 then Nat.add twice Nat.one else twice) in up 0 Nat.zero"),
 ("compare keeps single digits", 'if e4 s.profile then "digit_ranges",Ranges.json ranges (fun position', 'if false then "digit_ranges",Ranges.json ranges (fun position'),
 ("add and sub keep accesses in Stage", "_loom_ord5_247553_0 = if e4 s.profile then", "_loom_ord5_247553_0 = if (match row with `Bits _ -> true | _ -> false) then"),
 ("operands exchanged for shifts", "let left_digits = digits naturals left in\n    let right_digits = digits naturals right in", "let left_digits = digits naturals left in\n    let right_digits = digits naturals (match row with `Bits Shl when left_width = right_width -> left | _ -> right) in"),
 ("missing manifest without rules", "let e3_rules profile = profile = \"a3b-pair\" || e4 profile", "let e3_rules profile = profile = \"a3b-pair\""),
 ("screen: operations not checked", "| _, (Primitive (_, (l,r)) | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->\n                check l; check r; None", "| _, Primitive (Bitwise _, _) -> None\n            | _, (Primitive (_, (l,r)) | Get (l,r) | Sum (l,r) | Subtract (l,r)) ->\n                check l; check r; None"),
]
MODE = "translate"
if os.environ.get("PATCH") == "2":
    MODE, F = "raw", [("none (control)", "", ""),
 ("mul: gamma without R", "B8.scale 2 (Nat.add (B8.scale a (n b)) r)", "B8.scale 2 (B8.scale a (n b))"),
 ("mul: S for a factor of width 1", "(if min a b = 1 then", "(if false then"),
 ("mul: T = 4p", "let t = B8.scale 8 p in\n    let gamma", "let t = B8.scale 4 p in\n    let gamma"),
 ("mul: emission over all columns", "columns a b count read keep; false", "columns a b (a + b) read keep; false"),
 ("mul: carry lost", "carry := !sum lsr 1", "carry := (!sum lsr 1) land 1"),
 ("divmod: a round less in the price", "scale (2*k) (Nat.add (scale 3 span)", "scale (2*(k-1)) (Nat.add (scale 3 span)"),
 ("divmod: the old price", "if Option.is_none zero_mark then Nat.add (scale 8", "if true then Nat.add (scale 8"),
 ("divmod: zero known by the name", "match zero_mark with Some mark -> Lazy.force mark | None ->", "match None with Some mark -> Lazy.force mark | None ->"),
 ("divmod: load one digit too low", "for place=b-2 downto 0 do buffer.(place) <- read 1 (place+rounds)", "for place=b-2 downto 0 do buffer.(place) <- read 1 (place+rounds-1)"),
 ("divmod: equal is less", "let one = !relation>=0 in", "let one = !relation>0 in"),
 ("divmod: width of the quotient one round late", "qwidth := round+1", "qwidth := max 1 round"),
 ("divmod: S to a+4 at b = 1", "if y = 1 then Widths.Interval (bound (x+4)", "if false then Widths.Interval (bound (x+4)"),
 ("divmod: remainder formed first", "let qr,qs = stage_natural \"quotient\" qbits in let rr,rs = stage_natural \"remainder\" rbits in", "let rr,rs = stage_natural \"remainder\" rbits in let qr,qs = stage_natural \"quotient\" qbits in"),
 ("0/n: the zero is not stored", "if mixed && not (Values.holds (private_root ()).store Canonical_zero) then", "if false then"),
 ("0/n: the dividend's body has no holder", "[|0; (operand_bodies 2).(0)|]", "[|0;0|]"),
 ("divmod: a stop at hold forgets the work hold", "holds := pair q :: reached; releases", "holds := [pair q]; releases"),
 ("divmod: ranges of the size pass kept for the Stage", 'ranges := []; "digit_ranges",shown\n      end', '"digit_ranges",shown\n      end'),
 ("divmod: no position_check", 'if e4 s.profile then ["position_check",str "unreached"] else []', "[]"),
]
folder = scratch / ("%spart%d" % (MODE, part)); shutil.rmtree(folder, ignore_errors=True); shutil.copytree(build, folder)
source = (build / "program.ml").read_text(encoding="utf-8")
objects = "compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx".split()
populations = [p for p in "author pairs edges formed programs long own".split() if (starts / (p + ".txt")).exists()]
for n, (name, old, new) in enumerate(F):
    if n % parts != part or word not in name or new is None: continue
    if old and source.count(old) != 1: print("NOT PLANTED (%d places)\t%s" % (source.count(old), name), flush=True); continue
    (folder / "program.ml").write_text(source.replace(old, new) if old else source, encoding="utf-8")
    for step in (["-c", "program.ml"], ["-c", "admission.ml"], ["-c", "driver.ml"], ["-o", "ref", *objects]):
        c = subprocess.run(["ocamlopt", "-open", "Compat", "-w", "-a", *step] if step[0] == "-c" else ["ocamlopt", *step], cwd=folder, capture_output=True, text=True)
        if c.returncode: print("NOT BUILT\t%s\n%s" % (name, c.stderr[:600]), flush=True); break
    else:
        cells, first = [], ""
        for p in populations:
            out = folder / (p + ".tsv")
            r = subprocess.run(["node", str(here.parent / "compare/compare.mjs"), str(e4), str(folder / "ref"), MODE, str(starts / (p + ".txt")), "--jobs", "1", "--out", str(out)], capture_output=True, text=True)
            m = re.search(r"runs (\d+), DIFFERENCES (\d+)", r.stdout)
            if not m: cells.append(p + " ?"); print(r.stderr[:500]); continue
            cells.append("%s %s/%s" % (p, m[2], m[1]))
            if int(m[2]) and not first:
                line = next(l for l in open(out, encoding="utf-8") if '"start":"' in l); first = "%s: %s at %s" % (p, re.search(r'"start":"([^"]*)"', line)[1], line.split("\t")[0])
        print("%s\t%s\t%s\t%s" % ("noticed" if first else "NOT NOTICED" if old else "silent, as it must be", name, "; ".join(cells), first), flush=True)
