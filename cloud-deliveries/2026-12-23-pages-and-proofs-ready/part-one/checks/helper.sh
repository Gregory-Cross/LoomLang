#!/bin/bash
# Plants for linux-quickstart.py. usage: helper.sh CLONE BUILD EMPTY-FOLDER ; each planted fault must be noticed
set -u; cp -r "$1" "$3/c"; cp -r "$2" "$3/b"; cd "$3/c"; Q="python3 reference/ocaml/linux-quickstart.py ../b"
echo "== as it is"; $Q suites | tail -1
echo "== a set's start that must be refused has another message"; cp reference/ocaml/run.py ../run.py; sed -i 's/defines the label H0 only at \/context\/descriptors\/hash",/defines the label H9 only at \/context\/descriptors\/hash",/' reference/ocaml/run.py; $Q suites 2>&1 | tail -1; cp ../run.py reference/ocaml/run.py
echo "== a refused start that isn't expected to be refused"; sed -i 's/"E3\/Another-hash": /"E3\/Another-hush": /' reference/ocaml/run.py; $Q suites 2>&1 | tail -1; cp ../run.py reference/ocaml/run.py
echo "== a changed source file"; sed -i '1s/^/ /' reference/ocaml/src/nat.ml; python3 reference/ocaml/linux-quickstart.py ../b2 build 2>&1 | tail -1; git checkout -q reference/ocaml/src/nat.ml
echo "== an evaluator that breaks off with exit code 4"; mv ../b/evaluator ../b/real; printf '#!/bin/sh\necho storage >&2\nexit 4\n' > ../b/evaluator; chmod +x ../b/evaluator; $Q run docs/start/first.json; echo "exit $?"
echo "== the quickstart of the reviewed pages, which didn't know of refused starts"; mv ../b/real ../b/evaluator; python3 - <<'P'
import pathlib; p=pathlib.Path("reference/ocaml/linux-quickstart.py"); t=p.read_text(); assert "(0 if want is None else 2)" in t; p.write_text(t.replace("(0 if want is None else 2)","0"))
P
$Q suites 2>&1 | tail -1
