"""Five changes each in the delivered proofs of A and B whose proofs still build. Does the delivered check notice? Do the pins?
usage: plant_delivered.py REFERENCE_LEAN PINS_FOLDER [WORD]   (REFERENCE_LEAN built, with PrimeCount/ and Shelf4/Flow in E4-shelf)"""
import re, shutil, subprocess, sys, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
SRC, PINS = Path(sys.argv[1]), Path(sys.argv[2]); WORD = sys.argv[3] if len(sys.argv) > 3 else ""
PF, SV = "PrimeCount/PackedFinal604.lean", "PrimeCount/Sieve604.lean"
FL, FM = "Shelf4/Flow/Whole.lean", "Shelf4/Flow/Math.lean"
def sub(f, *prs):
    def go(p):
        t = (p / f).read_text()
        for a, b in prs:
            assert a in t, (f, a); t = t.replace(a, b)
        (p / f).write_text(t)
    return go
def end(f, text):      # before the last `end` line
    def go(p): t = re.sub(r"(?m)^#print.*\n", "", (p / f).read_text()); i = t.rindex("\nend "); (p / f).write_text(t[:i] + "\n" + text + t[i:])
    return go
RUN = "(N:Nat) (σ:Schedule) (k:Pair) (o:Outcome)\n    (hr:Runs program σ (.nat N) k o)"
OPT = "theorem certificate_optimal"
A = [
 ("the theorem speaks only of N below 2^20", [sub(PF, ("theorem prime_count_run (N:Nat)", "theorem prime_count_run (N:Nat) (_:N<2^20)"))]),
 ("the theorem speaks only of runs without a schedule", [sub(PF, ("theorem prime_count_run (N:Nat) (σ:Schedule)", "theorem prime_count_run (N:Nat) (σ:Schedule) (_:σ=none)"))]),
 ("nothing promises a run any more", [sub(PF, ("theorem prime_count_returns", "theorem prime_count_returns0")), end(PF, "theorem prime_count_returns (_:Nat):True := trivial")]),
 ("the count of primes is defined as what the program answers", [lambda p: [f.write_text(re.sub(r"\bprimeCount\b", "primeCount0", f.read_text())) for f in (p / "PrimeCount").glob("*.lean")],
   sub(PF, ("theorem prime_count_run", "theorem prime_count_run0"), ("theorem prime_count_returns", "theorem prime_count_returns0")),
   end(PF, """noncomputable def _root_.Sieve604.primeCount (N:Nat):Nat := match program.value program.entry [.nat N] with | some (.nat k)=>k | _=>0
theorem primeCount_is (N:Nat):Sieve604.primeCount N=Sieve604.primeCount0 N := by rw [Sieve604.primeCount,prime_count_value]
theorem prime_count_run (N:Nat) (σ:Schedule) (k:Pair) (o:Outcome) (hr:Runs program σ (.nat N) k o) (v:Value) (hv:o.result=.returned v):
    v=.nat (Sieve604.primeCount N) := by rw [primeCount_is]; exact prime_count_run0 N σ k o hr v hv
theorem prime_count_returns (N:Nat):∃ p,Returns program (.nat N) (.nat (Sieve604.primeCount N)) p := by rw [primeCount_is]; exact prime_count_returns0 N"""),
   sub("PrimeCount/TrialSem604.lean", ("theorem trial_run_sound", "theorem trial_run_sound0"), ("theorem trial_returns", "theorem trial_returns0"), ("import Sieve604", "import PackedFinal604")),
   end("PrimeCount/TrialSem604.lean", """theorem trial_run_sound (N:Nat) (σ:Schedule) (k:Pair) (o:Outcome) (hr:Runs program σ (.nat N) k o) (v:Value) (hv:o.result=.returned v):
    v=.nat (Sieve604.primeCount N) := by rw [Packed604.primeCount_is]; exact trial_run_sound0 N σ k o hr v hv
theorem trial_returns (N:Nat):∃ p,Returns program (.nat N) (.nat (Sieve604.primeCount N)) p := by rw [Packed604.primeCount_is]; exact trial_returns0 N""")]),
 ("the file has another program: it strikes from p·p on", [lambda p: (p / "data/count-A.json").write_text((lambda t: t)(json_edit((p / "data/count-A.json").read_text())))]),
]
def json_edit(t):
    import json
    d = json.loads(t); s = d["program"]["definitions"]["strike"]["sites"]
    k = next(k for k, r in s.items() if r[0] == "prim" and r[1] == "add"); s[k][1] = "mul"; return json.dumps(d)
def head(name): return "theorem " + name + " {x σ k o}(h:Runs program σ x k o)(hr:o.result=.returned (.nat 1))"
B = [
 ("largest means only: a flow", [sub(FM, ("  ∀ (v : Nat) (fs : List Edge), sameNetwork es fs → Feasible n s t v fs → v≤val", "  ∀ (v : Nat) (fs : List Edge), sameNetwork es fs → Feasible n s t v fs → 0≤v+val"),
   ("  rw [←same_cutCap es fs cut hn,hc] at hle\n  exact hle", "  exact Nat.zero_le _"))]),
 ("the rival has to be the same flow", [sub(FM, ("def Optimal (n s t val", "def sameFlow (es fs : List Edge) : Prop := es = fs\ndef Optimal (n s t val"), ("sameNetwork es fs → Feasible n s t v fs → v≤val", "sameFlow es fs → Feasible n s t v fs → v≤val"),
   ("  have hle := flow_le_cut n s t v fs cut hf hs ht hS hT\n  rw [←same_cutCap es fs cut hn,hc] at hle", "  have hle := flow_le_cut n s t v fs cut hf hs ht hS hT\n  rw [←same_cutCap es fs cut (congrArg (List.map key) hn),hc] at hle"))]),
 ("a right certificate is any", [sub(FL, ("CertGood n s t es c v ∧ Optimal n s t v es :=\n valueYes (value_of_run h hr)", "Right n s t es c v ∧ Optimal n s t v es :=\n let ⟨n,s,t,c,v,es,a,_,b⟩ := valueYes (value_of_run h hr); ⟨n,s,t,c,v,es,a,trivial,b⟩"),
   ("theorem ordinaryYes", "def Right (_ _ _:Nat)(_:List Edge)(_ _:Nat):Prop := True\ntheorem ordinaryYes"), ("CertGood", "CertGood0"), ("Right", "CertGood"))]),
 ("a flow needn't keep to the capacities, in the claim on the certificate and in the word largest", [sub(FM, ("def key (e", """def Balanced (n s t val : Nat) (es : List Edge) : Prop := (∀ e ∈ es, e.u<n ∧ e.v<n) ∧
  (∀ i, i<n → outFlow es i + (if i=t then val else 0) = inFlow es i + (if i=s then val else 0))
def key (e"""), ("def Optimal (n s t val : Nat) (es : List Edge) : Prop :=\n  Feasible n s t val es ∧", "def Optimal (n s t val : Nat) (es : List Edge) : Prop :=\n  Balanced n s t val es ∧"),
   ("  refine ⟨h,?_⟩\n  intro v fs hn hf", "  refine ⟨⟨fun e he => ⟨(h.1 e he).1,(h.1 e he).2.1⟩,h.2⟩,?_⟩\n  intro v fs hn hf"))]),
 ("the theorem asks for an allowance", [sub(FL, (head("ordinaryYes"), head("ordinaryYes") + "(_:1≤k.W)"))]),
]
def one(job):
    which, (title, edits) = job; env = {**os.environ, "LEAN_NUM_THREADS": "1"}
    with tempfile.TemporaryDirectory(dir=SRC.parent) as t:
        subprocess.run(["cp", "-r", str(SRC), t + "/lean"], check=True); p = Path(t) / "lean/E4-shelf"
        for e in edits: e(p)
        run = lambda *a: subprocess.run(a, cwd=p, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        b = run("lake", "build", *(["PrimeCount"] if which == "A" else ["Shelf4"]))
        err = "" if b.returncode == 0 else "\n".join(x for x in b.stdout.splitlines() if x.startswith("error"))[:500]
        if which == "B": c = run("lake", "env", "lean", "checks/FlowAudit.lean"); own = "noticed" if c.returncode else "NOT noticed"
        else: own = "no check delivered but the comparison of the file" + (": notices" if "file has" in title else ": NOT noticed")
        q = run("lake", "env", "lean", str(PINS / f"Pins{which}.lean"))
        said = next((x.split("error:")[-1].strip() for x in q.stdout.splitlines() if "error" in x), "")[:110]
        return f"| {which} | {title} | {'builds' if not err else 'FAILS ' + err} | {own} | {'noticed: ' + said if q.returncode else 'NOT NOTICED'} |"
jobs = [j for j in [("A", x) for x in A] + [("B", x) for x in B] if WORD in j[1][0]]
print("| | Change | Proofs | Delivered check | My pins |\n|---|---|---|---|---|")
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one, jobs): print(r, flush=True)
