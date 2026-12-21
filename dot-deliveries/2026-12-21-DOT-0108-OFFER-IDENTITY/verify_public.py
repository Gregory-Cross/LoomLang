"""Verify the six pinned public blobs and the raw E1 descriptor's two pins."""
import hashlib
import json
import re
import resource
import subprocess
import sys
from pathlib import Path


COMMIT = "928720a550f0a51cc93b88a417163b16562f5a94"
EDITION = "compiler/m2/editions/E1/"
START = "compiler/m2/frozen/A1/batch-A/starts/AG01.json"
BLOBS = {
    "compiler/m2/OPEN-ITEM.md":
        "6dd02d0e167de95d2534a2247dbdbd729f95121342b3bd5f02785bde6e9fad0a",
    "compiler/m2/machine/a1_emit.py":
        "1ccec24e65d4abb0526a8de397d1f929039580eca2f97acc455660460418b4c1",
    START: "8555d1a8b7bf5e742f7666ff33a6eb8c36bbce06b113486d2c067b84c6150393",
    EDITION + "descriptor.json":
        "5b8894baa252169b53590f420b4e339d1ddfba96bb7870c6ae7f578bcbfc184b",
    EDITION + "checks.json":
        "9bbca35e745c04aa944ae1cd3604184e150af4df83172eb5718b39d3712e0461",
    EDITION + "EDITION.md":
        "ea9e8dd5f67f603287ecf5ea66e919945d56fbbce65f26cdaae63c6a38441606",
}
MAX_BLOB = 256 * 1024
TIMEOUT = 30


def unique_pairs(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise SystemExit("STOP: duplicate key in pinned edition check")
        result[name] = value
    return result


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: verify_public.py PATH_TO_PUBLIC_LOOMLANG_CLONE")
    cap = resource.getrlimit(resource.RLIMIT_AS)
    if any(x < 0 or x > 1024 ** 3 for x in cap):
        raise SystemExit("STOP: run with ulimit -v 1048576")
    repo = str(Path(sys.argv[1]).resolve())

    def git(*args):
        try:
            return subprocess.run(["git", "--no-pager", "-C", repo, *args],
                                  capture_output=True, timeout=TIMEOUT,
                                  check=True).stdout
        except subprocess.TimeoutExpired:
            raise SystemExit(f"CAPPED: git {args[0]} reached its {TIMEOUT}s request limit")
        except subprocess.CalledProcessError:
            raise SystemExit(f"NOT RUN: git {args[0]} failed; the pinned input is unavailable")

    if git("rev-parse", COMMIT + "^{commit}").strip().decode("ascii") != COMMIT:
        raise SystemExit("STOP: wrong public commit")
    print(f"public commit {COMMIT}; RLIMIT_AS={cap}; {TIMEOUT}s/Git request; "
          f"{MAX_BLOB} bytes/public blob; serial")
    roots = {}
    for path, expected in BLOBS.items():
        ref = COMMIT + ":" + path
        size = int(git("cat-file", "-s", ref))
        if size > MAX_BLOB:
            raise SystemExit(f"CAPPED: {path}, {size} > {MAX_BLOB}")
        raw = git("cat-file", "blob", ref)
        found = hashlib.sha256(raw).hexdigest()
        if len(raw) != size or found != expected:
            raise SystemExit(f"STOP: raw bytes do not agree with the pin for {path}")
        print(f"{found}  {size:6d}  {path}")
        if path != "compiler/m2/machine/a1_emit.py" and path != "compiler/m2/OPEN-ITEM.md":
            roots[path] = raw

    pin = hashlib.sha256(roots[EDITION + "descriptor.json"]).hexdigest()
    from_checks = json.loads(roots[EDITION + "checks.json"],
                             object_pairs_hook=unique_pairs)["descriptor_sha256"]
    from_doc = re.findall(rb"descriptor.json SHA-256 is `([a-f0-9]{64})`",
                          roots[EDITION + "EDITION.md"])
    if from_checks != pin or from_doc != [pin.encode("ascii")]:
        raise SystemExit("STOP: descriptor, checks and edition text do not agree")
    base = Path(__file__).resolve().parent / "fixtures" / "base.json"
    with base.open("rb") as fd:
        shipped = fd.read(8193)
    if len(shipped) > 8192:
        raise SystemExit("CAPPED: packaged AG01 exceeds the fixture byte limit")
    if shipped != roots[START]:
        raise SystemExit("STOP: packaged AG01 differs from the pinned public bytes")
    print(f"PASS 6/6 public blobs; E1 three-way pin {pin}; packaged AG01 byte-for-byte")


if __name__ == "__main__":
    main()
