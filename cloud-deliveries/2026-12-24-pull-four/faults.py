"""Twelve faults for the record writer of contrib/evaluator-rust (pull request 4), none of them among its own 114, and who notices them.

python3 -B faults.py own CRATE                    the pull request's compare/record.py, unchanged but for its list of faults (needs LOOM_REFERENCE; some minutes)
python3 -B faults.py rest CRATE REPO REFERENCE    its unit tests, the frozen set of edition 3 (plain), e3_gaps.py, and draw.py beside this file with 400 programs

Copies are made in a temporary folder; CRATE stays as it is."""
import os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

FAULTS = [
    ("record/ledger.rs", "a refused size gives back the full pair, not the work alone", "phases.release(first);", "phases.release(pair(price));"),
    ("record/run/primitives.rs", "two equal numbers first differ at 0, not nowhere", "first_difference.map_or(Out::Null, number)", "first_difference.map_or(number(0), number)"),
    ("record/run/primitives.rs", "an index as wide as the arity isn't read", "i.bits() <= bits(arity as u64)", "i.bits() < bits(arity as u64)"),
    ("record/run/rules.rs", "only the first two rejected rules are listed", "rejected.push(Out::Object(members));", "if rejected.len() < 2 {\nrejected.push(Out::Object(members));\n}"),
    ("record/run/between.rs", "a branch binder always names the first visit of its analysis", '("analysis_visit", number(analysis.visit)),', '("analysis_visit", number(1)),'),
    ("record/run.rs", "at most eight open frames are listed", "for frame in &self.frames {", "for frame in self.frames.iter().take(8) {"),
    ("record/ledger.rs", "visits are counted up to 100 only", "        self.visits[site] += 1;", "        self.visits[site] = (self.visits[site] + 1).min(100);"),
    ("record/sizing.rs", "the minimum of the evidence is the greatest lack", '("minimum", Out::Number(deficits.lowest.clone()))', '("minimum", Out::Number(deficits.highest.clone()))'),
    ("record.rs", "the schedule is echoed with visit 1", 'triple(start.names(target.event), &target.visit)', 'triple(start.names(target.event), &Nat::Small(1))'),
    ("record/run/between.rs", "a variable below the top of an argument doesn't say that nothing paid for it", "argument.origin.map(origin)", "argument.origin.filter(|_| *depth == 0).map(origin)"),
    ("record/lines.rs", "of a record above three MiB a part is lost", "                self.full.push(std::mem::replace(&mut self.last, next));", "                let part = std::mem::replace(&mut self.last, next);\n                if self.full.len() != 2 {\n                    self.full.push(part);\n                }"),
    ("record/run/primitives.rs", "the place of a digit starts again at 64", '("index", number(index)),', '("index", number(index % 64)),'),
]


def own(crate):
    sys.path.insert(0, str(crate / "compare"))
    import record
    known = {(right, wrong) for _, _, right, wrong in record.BUGS}
    assert len(FAULTS) == 12 and not known & {(r, w) for _, _, r, w in FAULTS}
    record.BUGS[:] = FAULTS
    sys.argv = ["record.py"]
    record.main()


def rest(crate, repo, reference):
    here, digest = Path(__file__).resolve().parent, "-"
    def ask(command, cwd=None):
        p = subprocess.run([str(c) for c in command], cwd=cwd, capture_output=True, text=True)
        return p.returncode, p.stdout, p.stderr
    with tempfile.TemporaryDirectory() as folder:
        def make(i):
            copy = Path(folder) / f"c{i}"
            shutil.copytree(crate, copy, ignore=shutil.ignore_patterns("target", "__pycache__"))
            if i:
                file, _, right, wrong = FAULTS[i - 1]
                text = (copy / "src" / file).read_text()
                assert text.count(right) == 1, (file, right, text.count(right))
                (copy / "src" / file).write_text(text.replace(right, wrong))
            p = subprocess.run(["cargo", "build", "--release", "--offline", "--quiet"], cwd=copy, capture_output=True, text=True, env=os.environ | {"CARGO_PROFILE_RELEASE_LTO": "false"})
            assert p.returncode == 0, p.stderr[-2000:]
            return copy
        with ThreadPoolExecutor(3) as pool:
            copies = list(pool.map(make, range(13)))
        print("fault | cargo test | frozen set, documents failed | e3_gaps, starts failed | draw.py, runs different")
        for i, copy in enumerate(copies):
            program = copy / "target/release/loom-e3"
            unit = ask(["cargo", "test", "--offline", "--quiet"], copy)[0]
            frozen = ask([sys.executable, "-I", "-B", repo / "compiler/m2/editions/E3/tests/run.py", "evaluator", program, digest])[1]
            gaps = ask([sys.executable, "-B", repo / "compiler/m2/development/e3_gaps.py", "--evaluator", program])[1]
            drawn = ask([sys.executable, "-B", here / "draw.py", program, reference, "0", "400", "--quiet"])[1]
            failed = re.search(r'"failed": \[(.*)\]', gaps)
            print(f"{i:2} {FAULTS[i - 1][1] if i else 'no fault'} | {'passes' if unit == 0 else 'FAILS'} | {re.search(r'(\d+) failed', frozen)[1]} | {len(set(re.findall(r'[\w-]{4,}', failed[1]))) if failed else '?'} | {re.search(r'(\d+) different', drawn)[1]}", flush=True)


if __name__ == "__main__":
    own(Path(sys.argv[2]).resolve()) if sys.argv[1] == "own" else rest(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), Path(sys.argv[4]).resolve())
