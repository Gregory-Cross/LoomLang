#!/bin/sh
# Builds the evaluator that DOT-0373 used, from source: the base's sources with program.ml replaced by the delivered postimage.
# usage: build_draft.sh BASE_REPO DELIVERY_DIR EMPTY_WORK_DIR SHARED_DIR   -> WORK/build/ref
set -e
BASE=$1; DEL=$2; W=$3; SH=$4; mkdir -p "$W/src-tree" "$W/build"
cp -r "$BASE/reference/ocaml/src" "$BASE/reference/ocaml/"*.json "$W/src-tree/"
python3 -I - "$DEL" "$W" <<'P'
import base64, hashlib, json, lzma, sys
from pathlib import Path
d, w = map(Path, sys.argv[1:])
for a in json.loads((d/"ARCHIVES.json").read_text()):
    if a["name"] in ("postimage-program.ml", "postimage-run.py"):
        raw = lzma.decompress(base64.b64decode(b"".join((d/p).read_bytes() for p in a["parts"])))
        assert hashlib.sha256(raw).hexdigest() == a["sha256"]
        (w/"src-tree"/("src/program.ml" if a["name"].endswith("ml") else "run.py")).write_bytes(raw)
P
python3 -B - "$W" <<'P'
import hashlib, sys
from pathlib import Path
w = Path(sys.argv[1]); sys.path.insert(0, str(w/"src-tree")); import run
locks = {Path(p.name): dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
         for p in (w/"src-tree/src").iterdir() if p.suffix in (".ml", ".mli")}
print(run.stage_sources(w/"build", False, locks))
P
sed -n "/^cat > compat.ml/,/^ocamlopt -o ref/p" "$SH/build_reference.sh" > "$W/build/b.sh"
cd "$W/build" && sh -e b.sh && sha256sum ref program.ml
