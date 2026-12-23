# Commands / replay

All input bytes are public commit-pinned blobs listed in INPUT_BINDINGS.json. Before relying on them, independently computed SHA-256 with standard hashlib and compared to that manifest (10/10 match). Before model execution, created FREEZE.md, model.py and arith-width.patch, then ran in the delivery directory:

```sh
sha256sum FREEZE.md model.py arith-width.patch > BEFORE-RUN.sha256
sha256sum -c BEFORE-RUN.sha256
# Use the shared serial check lock. No path for a particular owner's machine is needed.
flock <shared-serial-lock> bash -c 'ulimit -v 1048576; python -B model.py' > MODEL.json
```

The angle-bracketed lock is the serial check slot; replay must substitute its own existing lock path, not execute the notation literally. Under the actual run it was the same shared lock as concurrent queue checks. Could replay independently with an isolated single process and the same virtual memory limit. See CHECK.log. No runtime source executed, no compiler/native build, no project task launched, no repository writes by this author model.

Equivalent input recheck from the card's scratch directory before reading sources:

```python
import json, hashlib, pathlib
p = pathlib.Path(".")
for f in json.loads((p / "public-inputs.json").read_bytes())["files"]:
    b = (p / "inputs" / f["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest() == f["sha256"], f["path"]
```

No source file was changed or applied; the unified diff is a candidate for independent application.
