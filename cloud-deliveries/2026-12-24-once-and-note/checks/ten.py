"""Ten changed notes, and more: does the settling command say HOLDS though the note claims something that the record or the program contradicts?
argv: TREE NEW_FOLDER. Each row: what was changed, whether HOLDS may be said, what was said."""
import hashlib, json, os, pathlib, subprocess, sys
S = pathlib.Path(os.environ["S"]); T = S/sys.argv[1]; W = S/sys.argv[2]; W.mkdir(); TOOL = T/"compiler/run-note.py"; EV = S/"ev/evaluator"; bad = 0
def tool(*a): p = subprocess.run([sys.executable, "-B", str(TOOL), *map(str, a)], capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def seal(body): return (body + "end of note     " + hashlib.sha256(body.encode()).hexdigest() + "\n").encode()
def go(what, note, start, may, *more):
    global bad; f = W/"n.note"; f.write_bytes(note); x, said = tool("check", f, start, "--evaluator", EV, *more); holds = "THE NOTE HOLDS" in said; wrong = holds and not may or (x == 0) != holds or (may and not holds); bad += wrong
    print("%-5s %-78s exit %d  %s" % ("WRONG" if wrong else "ok", what, x, said.split("\n")[0][:110]))
d = json.loads((T/"docs/start/first.json").read_bytes()); start = W/"first.json"; start.write_text(json.dumps(d)); x, said = tool("run", start, W/"p", W/"first.note"); assert x in (0, 5), said
note = (W/"first.note").read_text(); body = note.rsplit("end of note", 1)[0]
def ch(a, b): assert body.count(a) == 1, a; return seal(body.replace(a, b))
F = ("--folder", W/"p"); made = next(l for l in body.split("\n") if l.startswith("made by")); lim = next(l for l in body.split("\n") if l.startswith("its limits"))
go("0  the note as it was made", note.encode(), start, True); go("0  the same, with the program at hand", note.encode(), start, True, *F)
go("1  answer and rest exchanged for others that fit each other", seal(body.replace("answer  7", "answer  8").replace("36 work, 3", "35 work, 3").replace("4 work, 2", "5 work, 2")), start, False)
go("2  the limit made larger, the program at hand", ch(lim, "its limits      999999 open calls at most"), start, False, *F)
go("3  the limit in other digits (Arabic-Indic), the program at hand", ch(lim, "its limits      \u0666\u0664 open calls at most"), start, False, *F)
go("4  a second maker beside the right one, the program at hand", ch(made, "made by sha256  " + "0" * 64 + "\n" + made), start, False, *F)
go("5  no maker at all", ch(made + "\n", ""), start, False)
go("6  two limits that contradict each other", ch(lim, lim + "\nits limits      1 open calls at most"), start, False)
go("7  the answer 7.0 for 7", ch("answer  7", "answer  7.0"), start, False)
go("8  a no-break space in the price", ch("36 work", "36\u00a0work"), start, False)
go("9  a carriage return at each line's end", seal(body.replace("\n", "\r\n")), start, False)
go("10 'ordinary' changed to 'linked-exact'; the claims are the same for both", ch("observer        ordinary", "observer        linked-exact"), start, True)
go("11 the claimed lines twice", ch("claimed ending  an answer", "claimed answer  9\nclaimed ending  an answer"), start, False)
go("12 empty lines behind the last sentence", seal(body + "\n\n\n"), start, False)
go("13 NONE hidden in a line that follows a true claim", ch("claimed answer  7", "claimed answer  7\nclaimed ending  NONE"), start, False)
def variant(name, f):
    e = json.loads(json.dumps(d)); f(e); p = W/(name + ".json"); p.write_text(json.dumps(e, ensure_ascii=False)); y, s = tool("run", p, W/name, W/(name + ".note")); return p, y, s
def small(e): e["grant"]["W"] = 5
p, x, s = variant("short", small); go("14 too little work: the note as made", (W/"short.note").read_bytes(), p, True)
b = (W/"short.note").read_text().rsplit("end of note", 1)[0]; import re; m = re.search(r"(\d+) missing", b); go("15 too little work: another missing amount", seal(b.replace(m[0], "%d missing" % (int(m[1]) + 1))), p, False)
go("16 too little work: told as construction", seal(b.replace("work ran out", "construction ran out")), p, False); go("17 too little work: another visit", seal(b.replace("visit 1;", "visit 2;")), p, False)
def odd(e): e["start"] = "claimed ending  NONE"
p, x, s = variant("odd", odd); go("18 a start whose own name is 'claimed ending  NONE'", (W/"odd.note").read_bytes(), p, True)
print("wrong", bad)
