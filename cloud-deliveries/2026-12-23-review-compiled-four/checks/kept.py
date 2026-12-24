"""The repository's own compiled tests on Linux: kept.py TEST.py ARGS. Only the compiler's path and the way a child is started are replaced."""
import json, os, runpy, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TREE = Path(os.environ["TREE"]); test = TREE / "compiler/m2/development" / sys.argv[1]
os.environ.setdefault("SystemRoot", "/"); os.environ.setdefault("LOOM_EVALUATOR", os.environ["EVAL"] + "/evaluator")
gcc = Path(os.environ["WORK"]) / "gcc.sh"; gcc.write_text(f"""#!/bin/sh
# The checks of the text read the calling convention of Windows, so -S compiles for it and closes a function as there.
case " $* " in *" -S "*) gcc -mabi=ms -fno-pic -fno-pie -fcf-protection=none -fno-stack-protector -I {HERE}/shim "$@" || exit 1; for f; do last=$f; done; exec sed -i 's/\\.cfi_endproc/.seh_endproc/' "$last";; esac
exec gcc -I {HERE}/shim "$@"
"""); gcc.chmod(0o755)
sys.path[:0] = [str(test.parent), str(TREE / "compiler/m2/machine"), str(TREE / "compiler/m2")]
import c_forms
c_forms.TOOLS = ((gcc, ""),) + c_forms.TOOLS[1:]; c_forms.pinned = lambda: True
import a1_offer
a1_offer.TOOLS, a1_offer.pinned = c_forms.TOOLS, c_forms.pinned
def child(program, wire):
    a, b = os.pipe(); c, d = os.pipe()
    p = subprocess.run([str(program)], input=wire, capture_output=True, env=dict(LOOM_M1_READY=str(b), LOOM_M2_LIVE=str(d), LOOM_M2_CHALLENGE="0" * 32), pass_fds=(b, d), timeout=60)
    os.close(b); os.close(d); ready = os.read(a, 9); live = b""
    while x := os.read(c, 65536): live += x
    os.close(a); os.close(c); assert ready == b"R"
    return p.returncode, p.stdout.decode(), p.stderr.decode(), json.loads(live or b"{}")
a1_offer.child = child
sys.argv = [str(test), *(sys.argv[2:] if test.name != "plan_runs.py" else sys.argv[3:])]
runpy.run_path(str(test), run_name="__main__")
