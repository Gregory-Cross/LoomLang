# Commands, from q0446 scratch
- sha256sum delivery/FREEZE.md
- python -B delivery/stage.py > delivery/STAGE.log (retrieves exact Git object bytes from already staged public read-only bare repository; no network or repository writes)
- Stage exact compiler partial source in created compiler-check/ and apply the corrected reviewer 1-bitwise and author 2-mul-and-divmod using git apply --check then git apply. Stop before patch 3 because independently bound bytes for its two existing files absent.
- PATH="$PWD/../loom-workshop-r5/prefix/bin:$PATH"; OCAMLLIB="$PWD/../loom-workshop-r5/prefix/lib/ocaml"; export PATH OCAMLLIB
- flock -w 120 ../loom-workshop-r5/build.lock sh -c 'ulimit -v 4194304; timeout 120 python -B "$1" "$2" "$3" --locked' _ "$PWD/inputs/cloud-deliveries/2026-12-23-seven-in-todays-evaluator/checks/build.py" "$PWD/source" "$PWD/native-build"
- sha256sum native-build/evaluator
- flock -w 120 ../loom-workshop-r5/build.lock timeout 70 python -B -u delivery/repeat.py > delivery/REPEAT.jsonl
- Independent replay: same command with --reader, separate output file. Selects three of six fixed controls and repeats each once. Compare hashes against sealed prior records; no compiled replay possible without missing dependencies.
- python -B delivery/tables.py
