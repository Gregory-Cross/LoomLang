"""Run the sh blocks of a page literally, in order, in one bash. usage: replay5.py PAGE_FOLDER EMPTY_FOLDER ; the 'sudo apt' line is left out and said so."""
import re, sys, pathlib, subprocess
page, new = (pathlib.Path(x).resolve() for x in sys.argv[1:3])
blocks = re.findall(r"```sh\n(.*?)```", (page/"FIRST-EXAMPLE.md").read_text(), re.S); assert len(blocks) == 4, len(blocks)
own, build, two, scalar = blocks
build = "\n".join(l for l in build.splitlines() if not l.startswith("sudo") or print("NOT RUN:", l))
s = "set -x\ncd '%s'\n%s\ncd '%s'\n%s\n%s\npython3 run.py \"$EVALUATOR\" my.start.json my.record.jsonl linked-exact\n%s\necho cmp $?\n%s" % (new, build, page, own, two, scalar, two)
p = subprocess.run(["bash", "-c", s], capture_output=True, text=True, timeout=280)
print((p.stderr + "\n--- stdout\n" + p.stdout).replace(str(new), "NEW").replace(str(page), "PAGE"))
