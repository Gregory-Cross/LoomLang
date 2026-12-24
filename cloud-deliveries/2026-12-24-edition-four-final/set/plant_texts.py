"""Faults in the evaluator's reader against compiler/m2/development/a4_texts.py: each must be seen.   python3 plant_texts.py A4_TEXTS.py
LOOM_EV, LOOM_TREE, LOOM_WORK: see lab.py. LOOM_TREE has the set for the last column, A4_TEXTS.py can be that of another tree."""
import subprocess, sys
import lab
J = "json_in.ml"
FAULTS = [("a leading zero is taken (two places refuse it, so both are planted)", ("if text.[start] = '0' && !pos < n &&", "if false && !pos < n &&"), ("n > 1 && s.[0] = '0' && is_digit s.[1]", "false")),
 ("a form feed is white space", "' ' | '\\t' | '\\n' | '\\r' -> true", "' ' | '\\t' | '\\n' | '\\r' | '\\012' -> true"), ("LF is no white space", "' ' | '\\t' | '\\n' | '\\r' -> true", "' ' | '\\t' | '\\r' -> true"),
 ("a control byte in a string", "if byte < 0x20 then", "if byte < 0x10 then"), ("overlong characters of three bytes", "if lead = 0xe0 then 0xa0 else 0x80", "0x80"), ("halves of a pair", "if lead = 0xed then 0x9f else 0xbf", "0xbf"),
 ("characters above U+10FFFF", "if lead = 0xf4 then 0x8f else 0xbf", "0xbf"), ("bytes after the document", 'if !pos <> n then fail [] "trailing bytes";', "")]
bad = 0
for what, *change in FAULTS:
    ev, why = lab.build(lab.WORK / "texts", [lab.replaced(J, *change)] if type(change[0]) is str else [lab.replaced(J, *change[0]), lab.replaced("nat.ml", *change[1])])
    if not ev: print(what, "DOESN'T COMPILE", why[:300]); bad += 1; continue
    p = subprocess.run([sys.executable, "-B", sys.argv[1], "--cmd", f"{ev} {{key}} {{observer}} program-stdin {{bytes}}"], capture_output=True, text=True)
    seen = sorted({l.split(": ")[1].rsplit(",", 1)[0] for l in p.stdout.splitlines()[:-1]}); bad += p.returncode != 1 or not seen
    print(what, "| seen by:" if p.returncode == 1 else f"| NOT SEEN {p.stderr[-300:]}", "; ".join(seen), "| of the set:", len(lab.seen_by(ev, lab.e4())))
sys.exit(bad > 0)
