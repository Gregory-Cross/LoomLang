"""probe_linux.py TREE NEW-FOLDER : the probe build's sources staged by run.py (each held against its digest there) and compiled with this machine's OCaml, as linux-quickstart.py does it for the regular build. No image of the PC."""
import runpy, subprocess, sys
from pathlib import Path
tree, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); pass
q = (tree/"reference/ocaml/linux-quickstart.py").read_text(encoding="utf-8")
sys.argv = ["linux-quickstart.py", str(out), "build"]
for a, b in (('raw = "probe_switch_regular.ml" if p.name == "probe_switch.ml" else p', 'raw = "probe_switch_probe.ml" if p.name == "probe_switch.ml" else p'), ):
    assert q.count(a) == 1; q = q.replace(a, b)
q = q.replace("(out, False, locks)", "(out, True, locks)").replace("""r["SWITCH_LOCKS"]["regular"]""", """r["SWITCH_LOCKS"]["probe"]""").replace("REGULAR_SOURCES", "PROBE_SOURCES")
exec(compile(q.replace("P(__file__)", "P(%r)" % str(tree/"reference/ocaml/linux-quickstart.py")), "quick", "exec"))
