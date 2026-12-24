"""second.py E3-SHELF [NAME ...] : the same wrong files, given only to fingerprints.py of the guards-last-lines branch: a second process that
reads the finished statements as data. E3-SHELF is a built folder with fingerprints-and-guard.patch. w: a fingerprint must move or be missing."""
import subprocess, sys, tempfile
from pathlib import Path
import plants as P
bad = 0
for name in [a for a in sys.argv[2:]] or [n for n in P.A if n[0] == "w"]:
    with tempfile.TemporaryDirectory() as t:
        place = P.C.copy(Path(t), True)
        for file, old, new in P.A[name]:
            f = place / file
            if old == "": f.write_bytes(new.encode()); continue
            body = f.read_text(encoding="utf-8")
            f.write_bytes((body + new if old is None else body.replace(old, new)).encode("utf-8"))
        p = subprocess.run([sys.executable, "-B", "../E3/checks/fingerprints.py"], cwd=place, capture_output=True, text=True)
        said = (p.stdout + p.stderr).strip().splitlines() or [""]
        print(name, "notices" if p.returncode else "says nothing", "|", (said[0] + " | " + said[-1])[:260], flush=True)
