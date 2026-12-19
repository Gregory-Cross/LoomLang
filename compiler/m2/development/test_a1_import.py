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
