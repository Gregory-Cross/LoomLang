# Reproduction (standard library, cloud scratch only)

The required public pin and manifest from verified acquisition are external prerequisites. Obtain only named files from the named pin, not additional blobs; copy them into q0223/inputs and the manifest to q0223/public-inputs.json. The original source and local inputs were read-only. This delivery has no dependency on an author/real printer import. Command equivalents for the bounded new model are below, starting in q0223/delivery; shared serial lock is located two levels up in the scratch root. The command group is finite; shell ulimit is in KiB.

```sh
python -B --version
sha256sum -c FREEZE.sha256
sha256sum -c MODEL-FREEZE.sha256
flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B hand_text.py; python -B source_plan.py'
# The two programs write the separate fixture and expectation JSONs.
flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B --version; python -B checks.py' > CHECKS.log
```

The initial comparison of parsed vs expected complete fragment descriptors was also performed before checks.py under the same serial lock and 1 GiB ceiling. INITIAL.log retains that first comparison. INPUT-RECHECK.log retains public blob count and SHA recheck result (all 50 independently hash verified). For input recheck in scratch:

```sh
flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B - <<'"'"'PY'"'"'
import json, hashlib
from pathlib import Path
p = Path("..")
m = json.loads((p / "public-inputs.json").read_text())
assert len(m["files"]) == 50
for x in m["files"]:
    b = (p / "inputs" / x["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest() == x["sha256"], x["path"]
print(len(m["files"]), "public inputs rehashed", m["pin"])
PY'
```

No printer, preprocessor, C runtime, compiler, native build or repository test is invoked. A missing terminator is checked only in the newly authored reader's local string, not passed to a C compiler. The source-text comparison controls are separate ordinary valid fragments.
