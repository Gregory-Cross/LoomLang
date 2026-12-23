"""Linux-only ordinary child smoke run. Environment contains only readiness, locale.
No live-channel or Windows launcher provenance asserted."""
import os, subprocess, sys
from pathlib import Path
image, offer, output, error = map(Path,sys.argv[1:])
readfd, writefd = os.pipe()
try:
    with offer.open("rb") as source, output.open("wb") as result, error.open("wb") as diag:
        p = subprocess.Popen([str(image.resolve())],stdin=source,stdout=result,stderr=diag,
            env={"LC_ALL":"C.UTF-8","LOOM_M1_READY":str(writefd)},pass_fds=(writefd,))
        os.close(writefd)
        writefd = None
        try:
            code = p.wait(timeout=15)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            raise SystemExit("child timeout")
    ready = os.read(readfd, 2)
    print(f"ready={ready!r}, exit={code}, stdout bytes={output.stat().st_size}, stderr bytes={error.stat().st_size}")
    if ready != b"R" or code:
        sys.exit(1)
finally:
    os.close(readfd)
    if writefd is not None: os.close(writefd)
