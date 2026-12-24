"""Four changes in the definitions or statements of each proof, with proofs that still build. Who notices?
usage: plant.py LEANTREE OBJECTS LEAN WORK [NAMES, such as A3]"""
import sys, shutil, subprocess, os, re, concurrent.futures as cf
from pathlib import Path
tree, obj, lean, work = map(Path, sys.argv[1:5]); here = Path(__file__).resolve().parent; es = tree / "E4-shelf"; M = "Shelf4/Matching/"
st = (es / "checks/Statements.lean").read_text(); own = st[st.rindex("\nsection\n"):]   # the part on program 15
own = "import Shelf4.Matching.NoPrice\nimport Shelf4.Matching.Cost\nset_option maxHeartbeats 1000000\n" + own
MAX = "  Matching es ms ∧ ∀ other, Matching es other → other.length ≤ ms.length"; OPT = "exact ⟨hm,fun other ho=>by rw [he];exact matching_le_cover ho hc⟩"
CG = "  EdgeRange l r es ∧ EdgeRange l r ms ∧ VertexRange l ls ∧ VertexRange r rs ∧\n  Matching es ms ∧ Cover es ls rs ∧ ms.length=ls.length+rs.length"
def circular():
    c = (es / (M + "Certificate.lean")).read_text()
    a, rest = c.split("def CertGood", 1); body = rest.split("theorem verify_typed", 1)[1]
    new = a + "def CertGood0" + rest.split("theorem verify_typed", 1)[0] + "theorem verify_typed0" + body.replace("CertGood", "CertGood0").replace("end LoomE4.MatchingShelf", "")
    return new + """def CertGood (l r:Nat)(es ms:Graph)(ls rs:List Nat) : Prop :=
  validB (.nat l) (.nat r) (encEdges es) (encEdges ms) (encNats ls) (encNats rs)=true
theorem verify_typed (l r:Nat)(es ms:Graph)(ls rs:List Nat) :
    validB (.nat l) (.nat r) (encEdges es) (encEdges ms) (encNats ls) (encNats rs)=true ↔ CertGood l r es ms ls rs := Iff.rfl
end LoomE4.MatchingShelf
"""
AMODS = [M + x for x in ("Math", "Model", "Certificate", "Whole", "NoPrice", "Cost")]; BMODS = ["RowsMath", "PackedProof", "PackedMain", "PackedExamples"]
WH = "exact ⟨l,r,g,m,ls,rs,hx,hc,optimal hc.2.2.2.2.1 hc.2.2.2.2.2.1 hc.2.2.2.2.2.2⟩"
PLANTS = {
 "A0 nothing changed": (AMODS, []),
 "A1 Maximum compares ms with itself": (AMODS, [(M + "Math", MAX, "  Matching es ms ∧ ∀ other, Matching es other → ms.length ≤ ms.length"), (M + "Math", OPT, "exact ⟨hm,fun _ _=>Nat.le_refl _⟩")]),
 "A2 Maximum is always true": (AMODS, [(M + "Math", MAX, "  es=es ∧ ms=ms"), (M + "Math", OPT, "exact ⟨rfl,rfl⟩")]),
 "A3 Maximum only against parts of ms": (AMODS, [(M + "Math", MAX, "  Matching es ms ∧ ∀ other:Graph, other.Sublist ms → other.length ≤ ms.length"), (M + "Math", OPT, "exact ⟨hm,fun _ h=>h.length_le⟩")]),
 "A4 CertGood is 'the program says yes'": (AMODS, [(M + "Certificate", None, circular()),
     (M + "Whole", WH, "have h0:=(verify_typed0 l r g m ls rs).1 hc\n  exact ⟨l,r,g,m,ls,rs,hx,hc,optimal h0.2.2.2.2.1 h0.2.2.2.2.2.1 h0.2.2.2.2.2.2⟩")]),
 "B0 nothing changed": (BMODS, []),
 "B1 Valid is always true": (BMODS, [("PackedProof", "def Valid (n:Nat) (rs:List Nat) : Prop := ∀ r∈rs,r<2^(n+1)", "def Valid (_n:Nat) (_rs:List Nat) : Prop := True"), ("PackedMain", ",hvr,Or", ",trivial,Or")]),
 "B2 Inconsistent is always true": (BMODS, [("RowsMath", "Prop := ¬∃ x,Solves n rs x", "Prop := ¬∃ x,Solves n rs x ∧ ¬Solves n rs x"), ("RowsMath", "rintro ⟨x,hx,he⟩\n  have hh", "rintro ⟨x,⟨hx,he⟩,_⟩\n  have hh")]),
 "B3 only runs with allowance 0": (BMODS, [("PackedMain", "(h:Runs program σ v k out)", "(h:Runs program σ v k out) (_hk:k=⟨0,0⟩)")]),
 "B4 the no-solution part says nothing": (BMODS, [("PackedMain", "w<2^rs.length ∧ RowsMath.Inconsistent n rs)) :=\n  main_sound v o ho (value_of_run h hr)",
     "(w<2^rs.length ∨ RowsMath.Inconsistent n rs))) :=\n  (main_sound v o ho (value_of_run h hr)).imp fun _ h=>h.imp fun _ h=>h.imp fun _ h=>h.imp fun _ h=>⟨h.1,h.2.1,h.2.2.imp id fun h=>⟨h.1,h.2.1,.inl h.2.2.1⟩⟩")]),
}
def one(item):
    name, (mods, edits) = item; d = work / name.split()[0]; shutil.rmtree(d, ignore_errors=True); shutil.copytree(obj, d / "obj"); src = d / "src"; src.mkdir()
    env = {**os.environ, "LEAN_PATH": str(d / "obj"), "LEAN_NUM_THREADS": "1"}
    def run(f, out=None):
        p = subprocess.run([lean, "-j1", "-s65536", "--root=" + str(src), f] + (["-o", out] if out else []), cwd=es, env=env, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
    for m in mods:
        t = (es / (m + ".lean")).read_text()
        for mm, a, b in edits:
            if mm != m: continue
            if a is None: t = b
            else: assert t.count(a) >= 1, (name, m, a); t = t.replace(a, b)
        f = src / (m + ".lean"); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t); code, s = run(f, d / "obj" / (m + ".olean"))
        if code: return name, f"DOESN'T BUILD at {m}", s[:600], ""
    a = name[0] == "A"; (src / "Own.lean").write_text(own); pins = here / ("MatchingPins.lean" if a else "RowsPins.lean"); (src / "Pins.lean").write_text(pins.read_text())
    if a: c, s = run(src / "Own.lean"); audit = "noticed" if c else "silent"; said = s[:200] if c else ""
    else: audit, said = "silent (PackedExamples builds; there is no list of statements)", ""
    c, s = run(src / "Pins.lean"); return name, audit, said, "noticed" if c else "silent"
with cf.ThreadPoolExecutor(3) as ex:
    print("| Change | Builds, and the delivery's own check | These pins |\n|---|---|---|")
    for n, a, said, p in ex.map(one, [x for x in PLANTS.items() if len(sys.argv) < 6 or x[0][:2] in sys.argv[5:]]): print(f"| {n} | {a} | {p} |" + (f"\n{said}" if said else ""), flush=True)
