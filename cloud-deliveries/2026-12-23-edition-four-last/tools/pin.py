"""Writes the two images of the evaluator into the pins of the folder in which it is started: size and SHA-256 into REFERENCE_IMAGES of
reference/ocaml/run.py, and the SHA-256 of run.py into RUNNER_SHA256 of compiler/m2/development/stream_reference.py. Nothing else, and no Git.

    py -3 -B pin.py REGULAR_BUILD PROBE_BUILD

It writes nothing if a build isn't one of just these sources, if an image isn't that of its receipt, or if a row isn't there exactly once."""
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

RUNNER, OTHER = Path("reference/ocaml/run.py"), Path("compiler/m2/development/stream_reference.py")


def main(regular, probe):
    text, other, said = RUNNER.read_bytes().decode("utf-8"), OTHER.read_bytes().decode("utf-8"), []
    here = sha256(RUNNER.read_bytes()).hexdigest()
    for kind, folder in (("regular", regular), ("probe", probe)):
        receipt, image = json.loads((folder / "build.json").read_bytes()), (folder / "evaluator.exe").read_bytes()
        digest = sha256(image).hexdigest()
        if receipt["profile"] != kind or not receipt["matches_reference_sources"] or receipt["runner"]["sha256"] != here:
            raise SystemExit("STOP %s isn't a %s build of the sources that are here now" % (folder, kind))
        if receipt["executable"]["sha256"] != digest:
            raise SystemExit("STOP %s isn't the image of its receipt" % (folder / "evaluator.exe"))
        text, n = re.subn(r'(?m)^(    "%s": )\(\d+, "[0-9a-f]{64}"\),' % kind, lambda m: '%s(%d, "%s"),' % (m[1], len(image), digest), text)
        if n != 1:
            raise SystemExit("STOP run.py has %d rows for the %s image" % (n, kind))
        said.append("%s %d %s" % (kind, len(image), digest))
    digest = sha256(text.encode("utf-8")).hexdigest()
    other, n = re.subn(r'(?m)^RUNNER_SHA256 = "[0-9a-f]{64}"', 'RUNNER_SHA256 = "%s"' % digest, other)
    if n != 1:
        raise SystemExit("STOP stream_reference.py has %d rows for run.py" % n)
    RUNNER.write_bytes(text.encode("utf-8")); OTHER.write_bytes(other.encode("utf-8"))
    print("\n".join(said + ["run.py " + digest, "written"]))


if __name__ == "__main__":
    if len(sys.argv) != 3 or not RUNNER.is_file():
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
