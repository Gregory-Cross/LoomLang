"""Run under run_capped.py with python -B. No compilation or launch.

a1_compare.py loads a1_emit.py from the folder m2/machine, as a package. The
launcher loads M1's machine.py under the same name. Each case is a new process.
"""
from pathlib import Path
import subprocess
import sys
import unittest

M2 = Path(__file__).resolve().parents[1]
M1 = M2.parent / "m1"
ASK = """
rows = [dict(control=c, start="AG01") for c in ("AG01", "A1", "A429", "TP2")]
assert [arm(row) for row in rows] == [None, "A1", "A429", "TP2"]
"""
CASES = {
    "the comparer, then M1's machine.py": ((M2,), """
import a1_compare
from pathlib import Path
import sys
for name in [n for n in sys.modules if n == "machine" or n.startswith("machine.")]:
    del sys.modules[name]
sys.path[:0] = [sys.argv[2], sys.argv[3]]
import machine
assert Path(machine.__file__) == Path(sys.argv[3]) / "machine.py"
arm = a1_compare.arm
"""),
    "a package, a1_emit first": ((M2,), "from machine.a1_emit import arm\n"),
    "a package, call_twins first": ((M2,), "import machine.call_twins\nfrom machine.a1_emit import arm\n"),
    "the comparer writes E2 offers and units, after M1's machine.py": ((M2,), """
import a1_compare
from pathlib import Path
import sys
for name in [n for n in sys.modules if n == "machine" or n.startswith("machine.")]:
    del sys.modules[name]
sys.path.append(sys.argv[3])
import machine
assert Path(machine.__file__) == Path(sys.argv[3]) / "machine.py"
raw = (Path(a1_compare.__file__).parent / "frozen/A1/addenda/E2-A2A/starts/gate-base.json").read_bytes()
offer, units = a1_compare.prepare(raw, "ordinary")[1], a1_compare.emit(raw, "production")
assert offer and units and not {"a1_emit", "a2_subject", "calls"} & set(sys.modules)
arm = a1_compare.arm
"""),
    "the comparer writes an E3 image, after the launcher": ((M2,), """
import a1_compare
from pathlib import Path
import sys
for name in [n for n in sys.modules if n == "machine" or n.startswith("machine.")]:
    del sys.modules[name]
sys.path[:0] = [sys.argv[2], sys.argv[3], str(Path(sys.argv[3]).parent / "integration")]
import launcher, machine
assert Path(machine.__file__) == Path(sys.argv[3]) / "machine.py"
raw = (Path(a1_compare.__file__).parent / "editions/E3/mixed/G28.json").read_bytes()
assert a1_compare.emit(raw, "production")
arm = a1_compare.arm
"""),
    "a package, choices first": ((M2,), "import machine.choices\nfrom machine.a1_emit import arm\n"),
    "a package, shared first": ((M2,), "import machine.shared\nfrom machine.a1_emit import arm\n"),
    "plain modules, choices first": ((M2 / "machine",), "import choices\nfrom a1_emit import arm\n"),
    "plain modules, shared first": ((M2 / "machine",), "import shared\nfrom a1_emit import arm\n"),
    "a package, arms first": ((M2,), """
import machine.arms
import sys
from machine.a1_emit import arm
assert not {"a1_emit", "arms", "calls"} & set(sys.modules)
"""),
    "a package, calls first": ((M2,), "import machine.calls\nfrom machine.a1_emit import arm\n"),
    "plain modules, arms first": ((M2 / "machine",), "import arms\nfrom a1_emit import arm\n"),
    "plain modules, a1_emit first": ((M2 / "machine",), "from a1_emit import arm\n"),
    "plain modules, call_twins first": ((M2 / "machine",), "import call_twins\nfrom a1_emit import arm\n"),
}


class Import(unittest.TestCase):
    def test_orders(self):
        for name, (paths, load) in CASES.items():
            with self.subTest(name):
                code = "import sys\nsys.path.insert(0, sys.argv[1])\n" + load + ASK
                run = subprocess.run([sys.executable, "-B", "-c", code, str(paths[0]), str(M2 / "machine"), str(M1 / "machine")],
                                     capture_output=True, text=True, timeout=60)
                self.assertEqual((run.returncode, run.stdout), (0, ""), run.stderr)


if __name__ == "__main__":
    unittest.main()
