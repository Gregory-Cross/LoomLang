"""Bind the two new images of the evaluator. For step 10 of INSTALL.md, on the PC that built them.
python new_images.py REPOSITORY REGULAR_BUILD PROBE_BUILD          says what would change, and writes nothing
python new_images.py REPOSITORY REGULAR_BUILD PROBE_BUILD --write  writes it

It puts size and SHA-256 of REGULAR_BUILD/evaluator.exe and PROBE_BUILD/evaluator.exe into REFERENCE_IMAGES of reference/ocaml/run.py, and the new SHA-256 of
run.py into RUNNER_SHA256 of compiler/m2/development/stream_reference.py. It refuses builds of other sources: each build.json must name the profile and
the digest of an image that lies beside it, and program.ml of the repository must be the one that the patch brought."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

PROGRAM = "7c9bbac47e706d27"


def main(repository, regular, probe, write):
    runner, pin = repository / "reference/ocaml/run.py", repository / "compiler/m2/development/stream_reference.py"
    if not sha256((repository / "reference/ocaml/src/program.ml").read_bytes()).hexdigest().startswith(PROGRAM):
        raise SystemExit("program.ml isn't that of 9-decisions-and-set.patch")
    text, other = runner.read_bytes().decode("utf-8"), pin.read_bytes().decode("utf-8")
    for profile, folder in (("regular", regular), ("probe", probe)):
        image = (folder / "evaluator.exe").read_bytes()
        digest = sha256(image).hexdigest()
        receipt = json.loads((folder / "build.json").read_text(encoding="utf-8"))
        if receipt.get("profile") != profile or receipt.get("executable", {}).get("sha256") != digest:
            raise SystemExit("%s/build.json isn't the receipt of a %s build of the image beside it" % (folder, profile))
        text, n = re.subn(r'(?m)^(    "%s": )\(\d+, "[0-9a-f]{64}"\),' % profile, lambda m: '%s(%d, "%s"),' % (m[1], len(image), digest), text)
        if n != 1:
            raise SystemExit("run.py has %d rows for the %s image" % (n, profile))
        print(profile, len(image), digest)
    digest = sha256(text.encode("utf-8")).hexdigest()
    other, n = re.subn(r'(?m)^RUNNER_SHA256 = "[0-9a-f]{64}"', 'RUNNER_SHA256 = "%s"' % digest, other)
    if n != 1:
        raise SystemExit("stream_reference.py has %d lines for the runner" % n)
    print("run.py", digest)
    if write:
        runner.write_bytes(text.encode("utf-8"))
        pin.write_bytes(other.encode("utf-8"))
    print("written" if write else "nothing written; add --write")


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5) or sys.argv[4:] not in ([], ["--write"]):
        raise SystemExit(__doc__)
    main(*map(Path, sys.argv[1:4]), len(sys.argv) == 5)
