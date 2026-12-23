# Round 1 newcomer programmer simulation

Start 02:59:05 -06:00; finish runs 02:59:55 -06:00 (50 s elapsed; pre-existing toolchain and fast public clone, not human). Role: fresh simulated programmer, no actual human. No parent hint required. No repository implementation source was read. Only helper execution, clone, and document reading.

## Page order
1. Snapshot README.md (02:59:05): Linux quickstart obvious via top link; noted README's Windows route is not fresh install; JSON fragment not whole start.
2. Snapshot LINUX-QUICKSTART.md (02:59:~08): direct commands; copied linked linux-quickstart.py without reading its source. Ran clone and pinned checkout. Tool checks at 02:59:09; clone finished ~02:59:14. Build started 02:59:18, ended 02:59:20.
3. Snapshot SHEET.md and QUICK-ERRORS.md (~02:59:20): sheet supplies complete E3 start, all price rows; quick-errors supplies direct invocation for user document. Helpful.
4. Snapshot EDITION.md (first 100 lines, ~02:59:25): checked full arithmetic price, event ordering, debit, and private/public distinction; dense but not needed for first pass.
5. Linked clone reference/ocaml/README.md (first 150 lines, ~02:59:30): older guide confirms B2 profile, suite status and stdin.
6. Linked clone reference/ocaml/PROGRAM-INPUT.md (targeted grep and lines 1–90, ~02:59:34): clarified B2 profile shape, purchase key, full document, linked-exact output. READ ONLY.

## Frozen goals/results
1. First example 02:59:24: quickstart helper 'one' B2/T03 result 5, empty action/state; prediction file recorded prior to run. Exit 0. First helper prints only projection; not a measured B2 W/C result.
2. Change 02:59:41: I reconstructed first example's parameter-return program, not the exact B2/T03 fixture. Changed input 5→7. B2 profile, same local-return logic, direct complete JSON; 2/0 total, selected 1/0, available 0/0, result 7 as predicted, exit 0. **Friction:** quickstart doesn't give a path to editable B2/T03 document, nor a command to extract it; QUICK-ERRORS references supplied healthy example named newcomer-00 but SHEET gives SheetLocal, different launch key. I chose to construct a complete B2 document following the guide and sheet rather than guess fixture location. This meets conceptual change, not literal editing of original fixture. One obvious improvement: add an editable complete start and same-command mutation immediately after the 'one' run.
3. Own example 02:59:49: constructed distinct E3 add(5,3). Four commits 1/0,1/0,1/0,33/4; total 36/4; result 8; selected 33/4, remaining 4/1. Frozen formula and output matched exactly; exit 0.
4. Intentional resource refusal 02:59:55: lowered construction grant 5→3, result construction stop (exit 0), prefix 3/0, no add payment, attempted 33/4, deficits 0/1, selected debit 0/0, availability 37/3, all as predicted.
5. Three sentences: These runs show that the Linux teaching build executes the selected B2 example and my newly written E3 addition, with observed exact debit and availability agreeing with my independently computed example invoices. The intentionally short construction allowance gives the defined construction stop without paying the failed event, rather than crashing. They do not prove arbitrary programs or semantics correct, an independently reviewed compiler, or the pinned Windows build.

## Guess/stop notes
No stop/hint or unexpected error. The first invocation of own JSON succeeded. K0/H0 used as labels from SHEET and EDITION, not claimed descriptor attestation. The document grammar and price table fit quickly; distinction between public projection and private records learned from program input guide. Quickstart says 13 suites; not run (not among frozen goals; first-example and custom runs only). Name of built executable obtained from directory listing (no contents inspected), the Linux command example in QUICK-ERRORS assumed evaluator path. First change uses reconstructed fixture; no claim literal first fixture edit.

## Commands
Commands issued with cwd q0355-walk-prog1 unless indicated.
```sh
cp ../q0355/round1/linux-quickstart.py .
export PATH=<WORKSPACE>/loom-workshop-r5/prefix/bin:$PATH
git --version; ocamlopt -version; gcc --version; python3 --version
git clone https://github.com/Gregory-Cross/LoomLang LoomLang
git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux build
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux one
flock <WORKSPACE>/loom-workshop-r5/build.lock bash -c 'ulimit -v 1048576; ulimit -f 8000; timeout 12s ./loom-linux/evaluator B2/ChangedLocal linked-exact program-stdin "$(wc -c < changed.json | tr -d "[:space:]")" < changed.json' > 04.log 2>04.err
flock <WORKSPACE>/loom-workshop-r5/build.lock bash -c 'ulimit -v 1048576; ulimit -f 8000; timeout 12s ./loom-linux/evaluator E3/OwnAdd linked-exact program-stdin "$(wc -c < own.json | tr -d "[:space:]")" < own.json' > 05.log 2>05.err
python3 - <<'PY'
import json
d=json.load(open('own.json'));d['start']='OwnAddShort';d['grant']['C']=3
open('refusal.json','w').write(json.dumps(d)+'\n')
PY
flock <WORKSPACE>/loom-workshop-r5/build.lock bash -c 'ulimit -v 1048576; ulimit -f 8000; timeout 12s ./loom-linux/evaluator E3/OwnAddShort linked-exact program-stdin "$(wc -c < refusal.json | tr -d "[:space:]")" < refusal.json' > 06.log 2>06.err
```
Exact JSON inputs and frozen prediction files retained separately. Complete raw records retained 04–06.log; stderr empty. 01–03.log build/version/first-example outputs. Git 2.56.1, OCaml 4.14.1, GCC Debian 14.2.0-19, Python 3.12.16. Own machine Linux teaching run only, read-only public clone, pre-installed tools; no global install or remote write.
