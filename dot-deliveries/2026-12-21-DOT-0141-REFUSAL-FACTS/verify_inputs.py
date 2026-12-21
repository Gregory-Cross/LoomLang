#!/usr/bin/env python3
"""Check the six allowed raw blobs of an already fetched public LoomLang pin."""
import hashlib
import resource
import subprocess
import sys

PIN = "928720a550f0a51cc93b88a417163b16562f5a94"
BLOB_CAP = 256 * 1024
MEMORY_CAP = 1024**3
PUBLIC_INPUTS = {
    "compiler/CHECKER.md": "f6fa6df93b8e5073a460316f164f424c0ae893730f7d8d1ebdd2a447e1068c4c",
    "compiler/src/checker.ml": "81205523d6fb9b186c664022faeee53a4d5cf1f89d65edc17a8ffe1577bd1496",
    "compiler/src/checker.mli": "9a8f05938d913ba1fadbd25e56f67a1ec8689fc6f3b1f757b30553ef6ca2aa80",
    "compiler/src/driver.ml": "99cc7c2beeb7f5d9f9821aba7e1ec0345c5451095e4cb9cd253c2374e0a38736",
    "compiler/src/run_record.ml": "6163a41438a379da3501251f8aab523bd4156a083c80f64325cc8007a99919a7",
    "compiler/src/reader.mli": "601b0d7256939eed8369ec9196ef1f97a3cf6431e4fb3d5661a316484187159c",
}


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python3 -B verify_inputs.py PATH_TO_FETCHED_PUBLIC_CLONE")
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    hard = MEMORY_CAP if hard == resource.RLIM_INFINITY else min(hard, MEMORY_CAP)
    soft = hard if soft == resource.RLIM_INFINITY else min(soft, hard)
    resource.setrlimit(resource.RLIMIT_AS, (soft, hard))

    def git(*args):
        return subprocess.check_output(["git", "-C", sys.argv[1], *args])

    try:
        if git("rev-parse", "--verify", "FETCH_HEAD^{commit}").decode().strip() != PIN:
            raise SystemExit("STOP: pin mismatch")
        for path, want in PUBLIC_INPUTS.items():
            ref = f"{PIN}:{path}"
            size = int(git("cat-file", "-s", ref))
            if size > BLOB_CAP:
                raise SystemExit(f"CAPPED: {size} bytes: {path}")
            raw = git("show", ref)
            if len(raw) != size or hashlib.sha256(raw).hexdigest() != want:
                raise SystemExit(f"STOP: raw bytes or digest differ: {path}")
            print(f"{want}  {path}  ({len(raw)} bytes, {len(raw.splitlines())} lines)")
        print(f"Verified {len(PUBLIC_INPUTS)}/{len(PUBLIC_INPUTS)} public blobs, pin {PIN}.")
    except MemoryError:
        raise SystemExit("CAPPED: input check reached memory ceiling")


if __name__ == "__main__":
    main()
