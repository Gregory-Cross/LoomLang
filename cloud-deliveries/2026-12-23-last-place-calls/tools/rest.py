"""rest.py TREE OUT NAME : the twins of a1_hand.py or a1_rules.py from the last quarter on, and what follows them, with mingw's GCC for the texts."""
import shutil, sys, runpy
from pathlib import Path
sys.dont_write_bytecode = True
tree, out, name, rest = Path(sys.argv[1]).resolve(), str(Path(sys.argv[2]).resolve()), sys.argv[3], sys.argv[4:]
sys.argv = ["x", str(tree / "compiler/m2/development" / (name + ".py"))]
runpy.run_path(str(Path(__file__).parent / "on_linux.py"), run_name="setup")
import a1_analysis, a1_jumps, a1_offer                                                         # noqa: E402
module = __import__(name)
here = a1_jumps.texts


def texts(*a, **k):
    kept, a1_offer.TOOLS = a1_offer.TOOLS, ((Path(shutil.which("x86_64-w64-mingw32-gcc")), None),)
    try:
        return here(*a, **k)
    finally:
        a1_offer.TOOLS = kept


a1_jumps.texts = texts
sys.argv = ["x", out, "--twins", "--part", rest[0] if rest else "4/4"]
sys.exit(a1_analysis.main(module.TABLE, module.TWINS, module.__doc__, module.after))
