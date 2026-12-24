#!/usr/bin/env python3
"""Twelve faults in the programs, statements and definitions of 0559 as delivered.

usage: twelve.py TREE [number …]     TREE is reference/lean/E3-shelf with the installs, 0554, 0559 and the folder Mine/ of ../statement, built.

For each fault: a file of refutations, in which Lean's kernel computes a run that says yes and proves that the statement is false of its
input. It must pass with the fault and fail without it. And the worker's own proof must not build any more: the modules that need the
changed one are compiled in order until the first error. Nothing in TREE is changed. Exit 1 if one of the three doesn't come out so."""
import os, re, subprocess, sys, tempfile
from pathlib import Path

TREE = Path(sys.argv[1]).resolve()
BUILT = TREE / ".lake/build/lib/lean"
E3 = TREE.parent / "E3/.lake/build/lib/lean"


def lean(cwd, paths, *args):
    p = subprocess.run(["lean", *map(str, args)], cwd=cwd, text=True, capture_output=True, encoding="utf-8",
                       env={**os.environ, "LEAN_PATH": os.pathsep.join(map(str, paths)), "LEAN_NUM_THREADS": "1"})
    out = p.stdout + p.stderr
    return p.returncode, next((l for l in out.splitlines() if ": error" in l), "").split("/")[-1][:150] or ("" if not p.returncode else "NO LEAN ERROR: " + out[:150])


def text(name):
    return (TREE / "Shelf" / (name + ".lean")).read_text(encoding="utf-8")


def defs(t, first, last):
    return t[t.index(first):t.index(last)]


HEAD13 = """import Shelf.Code.CodeProgram
import Mine.Distance
open LoomE3
set_option maxRecDepth 100000
namespace Bad
def question (n : Nat) (G : List (List Nat)) (d mode : Nat) (w l : Value) : Value := .tuple [.nat n, rows G, .nat d, .nat mode, w, l]
"""
HEAD11 = """import Shelf.Planar.PlanarProgram
import Mine.Rotation
open LoomE3
set_option maxRecDepth 100000
namespace Bad
def question (n : Nat) (E : List (List Nat)) (R D F A : List (List Nat)) : Value := .tuple [.nat n, rows E, .nat 0, .tuple [rows R, rows D, rows F, rows A]]
"""


def yes13(x, j=0):
    return f"""def x : Value := {x}
theorem run : ∃ p, Returns ShelfCode.program x (.case ⟨"code", 4⟩ {j} .empty) p := ⟨_, returns_of_computed (n := 20000) (k := ⟨100000, 10000⟩) (by exact rfl)⟩
"""


def yes11(x):
    return f"""def x : Value := {x}
theorem run : ∃ p, Returns ShelfPlanar.program x (.case ⟨"planar", 3⟩ 0 .empty) p := ⟨_, returns_of_computed (n := 40000) (k := ⟨100000, 10000⟩) (by exact rfl)⟩
"""


def meaning13(files):
    m, e, p = files("Code/CodeMath"), files("Code/CodeEntry"), files("Code/Predicates")
    return ("def Bit (a : Nat) := a ≤ 1\n" + defs(m, "def bitXor", "def bitAt") + defs(m, "/-- The sequential row span", "def combineAt").replace("CodeMath.zero", "Bad.zero")
            + "def encMat (G : List (List Nat)) : Value := rows G\n" + defs(p, "def yes", "def encVec") + defs(e, "def OrdinaryMeaning", "theorem checkInv13"))


def meaning11(files):
    c = files("Planar/PlanarCertificate")
    return (defs(files("Planar/PlanarDarts"), "def opposite", "theorem") + defs(files("Planar/PlanarMath"), "def EulerGuard", "theorem isolatedEuler")
            + defs(c, "abbrev Rows", "/-- The two slot maps'")
            + "def Meaning (v : Value) : Prop := ∃ n G R D H A, v = question n G R D H A ∧ Certificate n G R D H A\n")


TAKE13 = """  simp only [x, question, encMat, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq] at hv
"""
TAKE11 = """  simp only [x, question, Value.tuple.injEq, List.cons.injEq, Value.nat.injEq, and_true] at hv
  obtain ⟨rfl, hG, _, hR, hD, hH, hA⟩ := hv
  have hG := rows_inj hG; have hR := rows_inj hR; have hD := rows_inj hD; have hH := rows_inj hH; have hA := rows_inj hA
  subst hG hR hD hH hA
"""
# two loops at one point that cross there
CROSSED = """open MinePlanar in
theorem wrong : ¬ Spherical 1 [(0, 0), (0, 0)] [[0, 2, 1, 3]] := by
  classical
  rintro ⟨_, h⟩
  have all : ∀ d, tail [(0, 0), (0, 0)] d = 0 := fun d => by
    match h : d / 2 with
    | 0 | 1 | k + 2 => simp [tail, h]
  have s {a b i} (hi : [0, 2, 1, 3][i]? = some (opposite a)) (hb : [0, 2, 1, 3][next i 4]? = some b) : Step [(0, 0), (0, 0)] [[0, 2, 1, 3]] a b :=
    ⟨_, i, by rw [all]; rfl, hi, hb⟩
  have c2 : SameFace [(0, 0), (0, 0)] [[0, 2, 1, 3]] 2 0 := Chain.refl.step (s (i := 3) rfl rfl)
  have c1 : SameFace [(0, 0), (0, 0)] [[0, 2, 1, 3]] 1 0 := (Chain.refl.step (s (i := 0) rfl rfl)).trans c2
  have c3 : SameFace [(0, 0), (0, 0)] [[0, 2, 1, 3]] 3 0 := (Chain.refl.step (s (i := 1) rfl rfl)).trans c1
  have hf : faces [(0, 0), (0, 0)] [[0, 2, 1, 3]] 0 = count (fun d => d = 0) 4 := count_congr fun d hd => by
    constructor
    · rintro ⟨_, h⟩
      match d with
      | 0 => rfl
      | 1 => exact absurd (h 0 c1) (by omega)
      | 2 => exact absurd (h 0 c2) (by omega)
      | 3 => exact absurd (h 0 c3) (by omega)
    · rintro rfl; exact ⟨by rw [all]; exact .refl, fun _ _ => Nat.zero_le _⟩
  have he : edges [(0, 0), (0, 0)] 0 = count (fun _ => True) 2 := count_congr fun e _ => by rw [all]; exact ⟨fun _ => trivial, fun _ => .refl⟩
  have hp : points 1 [(0, 0), (0, 0)] 0 = count (fun _ => True) 1 := count_congr fun i hi => ⟨fun _ => trivial, fun _ => by rw [show i = 0 by omega]; exact .refl⟩
  have := h 0 (by omega) (by rw [he]; decide)
  rw [he, hf, hp] at this
  exact absurd this (by decide)
"""

TRIANGLE = ("question 3 [[0, 1], [1, 2], [2, 0]] [[0, 5], [1, 2], [3, 4]] [[0, 0, 0, 0, 1], [1, 0, 1, 0, 0], [1, 1, 0, 1, 3], [2, 0, 1, 2, 2], "
            "[2, 1, 0, 2, 5], [0, 1, 1, 1, 4]] [[0, 2, 4], [1, 5, 3]] [[0, 0, 3], [0, 1, 0], [0, 1, 2]]")

s = lambda d, k: f'⟨"{d}","{k}"⟩'
SCAN = ''.join(f'(.loc {s("wordScan", k)} {i}), ' for k, i in (("s12", 2), ("s13", 3), ("s14", 5), ("s15", 7)))
FAULTS = [                                    # number, where, title, file, old, new, refutation (a function of the files), last module of the proof
 ("13", "program", "a word may have at most d ones, not at least", "Code/CodeProgram", f'[(.loc {s("plainPair","s25")} 8), (.loc {s("plainPair","s26")} 2)]',
  f'[(.loc {s("plainPair","s25")} 2), (.loc {s("plainPair","s26")} 8)]',
  lambda f: HEAD13 + yes13("question 3 [[1, 1, 1], [1, 0, 0]] 3 0 (rows [[1, 0], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1], [1, 0, 0], [0, 1, 1]])") + """
theorem wrong : ¬ MineCode.Least 3 [[1, 1, 1], [1, 0, 0]] 3 := fun h => absurd (h.2 (fun r => r == 1) (fun _ => false) (by decide)) (by decide)
"""),
 ("13", "program", "a row may hold a 2", "Code/CodeProgram", f'(.lit {s("vecScan","s9")} (.nat 1))', f'(.lit {s("vecScan","s9")} (.nat 2))',
  lambda f: HEAD13 + yes13("question 1 [[2]] 1 0 (rows [[1], [1]]) (rows [[0], [1]])") + """
theorem wrong : ¬ ∀ r ∈ [[2]], MineCode.Binary 1 r := by simp [MineCode.Binary]
"""),
 ("13", "program", "the word of the witness needn't be a sum of rows", "Code/CodeProgram",
  f'(.call {s("wordScan","s11")} 11 [{SCAN}(.lit {s("wordScan","s16")} (.nat 0)), (.lit {s("wordScan","s17")} (.nat 0))])', f'(.loc {s("wordScan","s10")} 0)',
  lambda f: HEAD13 + yes13("question 2 [[1, 1]] 1 0 (rows [[1], [1, 0]]) (rows [[0, 0], [1, 1]])") + """
theorem wrong : ¬ MineCode.Least 2 [[1, 1]] 1 := by
  rintro ⟨⟨S, T, _, h⟩, _⟩
  revert h
  simp only [MineCode.word, sumTo, List.length_cons, List.length_nil, List.range_succ, List.range_zero, List.nil_append, List.map_cons, List.map_nil, List.cons_append]
  cases S 0 <;> cases T 0 <;> decide
"""),
 ("13", "statement", "the zero word must have d ones too", "Code/CodeEntry", "(∀ w,rowSpan n G w→0<weight w→d≤weight w)", "(∀ w,rowSpan n G w→d≤weight w)",
  lambda f: HEAD13 + meaning13(f) + yes13("question 3 [[1, 1, 1]] 3 0 (rows [[1], [1, 1, 1]]) (rows [[0, 0, 0], [1, 1, 1]])") + """
theorem wrong : ¬ OrdinaryMeaning x := by
  rintro ⟨n, G, d, _, _, _, hd, _, _, h⟩
  have hz : ∀ j, Span n G j (zero n) := fun j => by induction j with
    | zero => exact .zero
    | succ j ih => exact .skip ih
  have hw : weight (zero n) = 0 := by simp [weight, zero]
  have := h _ (hz _)
  omega
"""),
 ("13", "statement", "the answer code.3 counts as the yes", "Code/Predicates", "def yes : Value := .case ⟨\"code\",4⟩ 0 .empty", "def yes : Value := .case ⟨\"code\",4⟩ 3 .empty",
  lambda f: HEAD13 + meaning13(f) + yes13("question 1 [[0]] 0 3 .empty .empty", 3) + """
theorem counts : yes = .case ⟨"code", 4⟩ 3 .empty := rfl
theorem wrong : ¬ OrdinaryMeaning x := by
  rintro ⟨n, G, d, _, _, hv, _⟩
""" + TAKE13 + "  omega\n"),
 ("13", "definition", "adding words is or, so 1 + 1 = 1", "Code/CodeMath", "def bitXor (a b : Nat) := if a=b then 0 else 1", "def bitXor (a b : Nat) := if a=0∧b=0 then 0 else 1",
  lambda f: HEAD13 + meaning13(f) + yes13("question 4 [[1, 1, 1, 0], [1, 1, 0, 1]] 2 0 (rows [[1, 1], [0, 0, 1, 1]]) (rows [[0, 0, 0, 0], [1, 1, 1, 0], [1, 1, 0, 1], [0, 0, 1, 1]])") + """
theorem wrong : ¬ OrdinaryMeaning x := by
  rintro ⟨n, G, d, _, _, hv, _, _, ⟨w, hw, h⟩, _⟩
""" + TAKE13 + """  obtain ⟨rfl, hG, rfl, _⟩ := hv
  rw [← rows_inj hG] at hw
  cases hw with
  | skip hw => cases hw with
    | skip hw => cases hw; exact absurd h (by decide)
    | add hr hw => cases hr; cases hw; exact absurd h (by decide)
  | add hr hw => cases hr; cases hw with
    | skip hw => cases hw; exact absurd h (by decide)
    | add hr hw => cases hr; cases hw; exact absurd h (by decide)
"""),
 ("11", "program", "asks for points - edges + faces = 0", "Planar/PlanarProgram", f'(.lit {s("eulerRoot","s034")} (.nat 2))', f'(.lit {s("eulerRoot","s034")} (.nat 0))',
  lambda f: HEAD11 + yes11("question 1 [[0, 0], [0, 0]] [[0, 2, 1, 3]] [[0, 0, 0, 0, 1], [0, 2, 0, 2, 0], [0, 1, 0, 3, 3], [0, 3, 0, 1, 2]] [[0, 3, 1, 2]] [[0, 0, 2]]") + CROSSED),
 ("11", "program", "a face needn't follow the rotations", "Planar/PlanarProgram",
  f'[(.call {s("facePositions","s033")} 12 [(.loc {s("facePositions","s034")} 7), (.loc {s("facePositions","s035")} 8), (.loc {s("facePositions","s036")} 4)]),',
  f'[(.get {s("facePositions","s037")} (.loc {s("facePositions","s038")} 6) (.call {s("facePositions","s039")} 23 [(.loc {s("facePositions","s040")} 11), (.loc {s("facePositions","s041")} 12)])),',
  lambda f: HEAD11 + yes11("question 1 [[0, 0], [0, 0]] [[0, 2, 1, 3]] [[0, 0, 0, 0, 1], [0, 2, 1, 0, 0], [0, 1, 2, 0, 3], [0, 3, 2, 1, 2]] [[0], [1], [2, 3]] [[0, 0, 2]]") + CROSSED),
 ("11", "program", "a dart may stand twice in a rotation", "Planar/PlanarProgram",
  f'(.get {s("rotationPositions","s026")} (.loc {s("rotationPositions","s027")} 1) (.lit {s("rotationPositions","s028")} (.nat 1)))', f'(.loc {s("rotationPositions","s027")} 9)',
  lambda f: HEAD11 + yes11("question 1 [[0, 0]] [[0, 1, 0]] [[0, 0, 0, 0, 1], [0, 1, 1, 0, 0]] [[0], [1]] [[0, 0, 1]]") + """
theorem wrong : ¬ MinePlanar.Rotation 1 [(0, 0)] [[0, 1, 0]] := fun h => absurd (h.each 0 _ rfl).1 (by decide)
"""),
 ("11", "statement", "a single point counts like a part with edges", "Planar/PlanarMath", "  if edges=0 then vertices=1 ∧ faces=0 else vertices+faces=edges+2", "  vertices+faces=edges+2",
  lambda f: HEAD11 + meaning11(f) + yes11("question 1 [] [[]] [] [] [[0, 0, 0]]") + """
theorem wrong : ¬ Meaning x := by
  rintro ⟨n, G, R, D, H, A, hv, C⟩
""" + TAKE11 + "  exact absurd (C.euler 0 (by omega) rfl) (by simp [EulerGuard, countFrom, root, cell])\n"),
 ("11", "statement", "the graph has no loop", "Planar/PlanarCertificate", "  edges : ∀ j<G.length, ∃ u v, G[j]?=some [u,v] ∧ u<n ∧ v<n", "  edges : ∀ j<G.length, ∃ u v, G[j]?=some [u,v] ∧ u<n ∧ v<n ∧ u≠v",
  lambda f: HEAD11 + meaning11(f) + yes11("question 1 [[0, 0]] [[0, 1]] [[0, 0, 0, 0, 1], [0, 1, 1, 0, 0]] [[0], [1]] [[0, 0, 1]]") + """
theorem wrong : ¬ Meaning x := by
  rintro ⟨n, G, R, D, H, A, hv, C⟩
""" + TAKE11 + "  obtain ⟨u, v, h, h1⟩ := C.edges 0 (by decide)\n  cases h; omega\n"),
 ("11", "definition", "a face goes on at the dart itself, not at its opposite", "Planar/PlanarCertificate", "R[u]?=some rr ∧ rr[rp]?=some (opposite d) ∧", "R[u]?=some rr ∧ rr[rp]?=some d ∧",
  lambda f: HEAD11 + meaning11(f) + yes11(TRIANGLE) + """
theorem wrong : ¬ Meaning x := by
  rintro ⟨n, G, R, D, H, A, hv, C⟩
""" + TAKE11 + """  obtain ⟨d, d', u, rp, rr, h1, _, _, h2, h3, _, oh, ofp, ot, h4⟩ := C.faceCycle 0 0 _ rfl (by decide)
  cases h1; cases h4; cases h2; cases h3
"""),
]


def chain(root):
    """The modules that need root, in an order in which they can be compiled."""
    needs = {}
    for f in [*TREE.glob("Shelf/Code/*.lean"), *TREE.glob("Shelf/Planar/*.lean")]:
        needs[".".join(f.relative_to(TREE).with_suffix("").parts)] = re.findall(r"^import (\S+)", f.read_text(encoding="utf-8"), re.M)
    done, order = set(), []
    def visit(m):
        if m in done or m not in needs: return
        done.add(m)
        for k in needs[m]: visit(k)
        order.append(m)
    for m in sorted(needs): visit(m)
    hit = {root}
    for m in order:
        if hit & set(needs[m]): hit.add(m)
    goal = "Shelf.Code.CodeDistance" if ".Code." in root else "Shelf.Planar.PlanarBridge"
    keep = set()
    def back(m):
        if m in hit and m not in keep:
            keep.add(m)
            for k in needs[m]: back(k)
    back(goal)
    return [m for m in order if m in keep]


bad = 0
wanted = [int(a) for a in sys.argv[2:]] or range(1, len(FAULTS) + 1)
for number in wanted:
    program, where, title, file, old, new, refute = FAULTS[number - 1]
    assert text(file).count(old) == 1, (number, text(file).count(old))
    changed = lambda name: text(name).replace(old, new) if name == file else text(name)
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        for d in ("", "Code", "Planar"):                       # a view of the built files in which some can be replaced
            (t / "o/Shelf" / d).mkdir(parents=True, exist_ok=True)
            for f in (BUILT / "Shelf" / d).glob("*.olean"): (t / "o/Shelf" / d / f.name).symlink_to(f)
        for d in ("Walk", "Pell", "Prime"): (t / "o/Shelf" / d).symlink_to(BUILT / "Shelf" / d)
        (t / "o/Mine").symlink_to(BUILT / "Mine")
        (t / "Healthy.lean").write_text(refute(text) + "end Bad\n", encoding="utf-8")
        healthy = lean(t, [t / "o", E3], "Healthy.lean")
        first, seen = None, 0
        order = chain("Shelf." + file.replace("/", "."))
        for m in order:
            name = m[len("Shelf."):].replace(".", "/")
            src, olean = t / (name.replace("/", "_") + ".lean"), t / "o/Shelf" / (name + ".olean")
            src.write_text(changed(name), encoding="utf-8")
            olean.unlink()
            code, said = lean(t, [t / "o", E3], "-o", olean, src.name)
            seen += 1
            if code:
                first = said
                break
        if file.endswith("Program") and seen == 1: first = None             # the program itself must still compile
        (t / "Faulty.lean").write_text(refute(changed) + "end Bad\n", encoding="utf-8")
        faulty = lean(t, [t / "o", E3], "Faulty.lean")
    ok = faulty[0] == 0 and healthy[0] != 0 and first is not None and "NO LEAN" not in first + healthy[1]
    bad += not ok
    print(f"{number:2} program {program}, {where}: {title}\n     false yes, proved by the kernel: {'yes' if not faulty[0] else 'NO ' + faulty[1]}"
          f"\n     the same file without the fault: {'fails: ' + healthy[1] if healthy[0] else 'PASSES'}\n     the worker's proof: {'breaks at ' + first if first else 'STILL BUILDS'}", flush=True)
print(f"{len(list(wanted)) - bad} of {len(list(wanted))} as they should be")
sys.exit(1 if bad else 0)
