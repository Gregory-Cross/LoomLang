# Fresh simulated newcomer (sceptic), second snapshot
This walk is a simulation, not a blind human participant or independent review. Only README.md, LINUX-QUICKSTART.md, SHEET.md, QUICK-ERRORS.md and linked B2-T03.json, START-E3.json and the named helper were consulted. The preinstalled tool PATH and shared lock were supplied by the test harness (not inferred by a newcomer). No previous task results or repository source examined. The documented helper builds/checks the necessary pinned source. I did not run the optional all-suite comparison; four directly requested starts and the helper's first example are the scope here.

## Timeline UTC from shell
- Start 09:01:29, README already loaded. Read linked Linux quickstart and began version checks 09:01:32.
- Clone plus detached checkout succeeded 09:01:39. Build start/end 09:01:41–09:01:44, 3 seconds with flock, compatible executable built.
- Read SHEET, QUICK-ERRORS, starts while setup proceeded; predictions and all four documents frozen 09:01:51, before running first example.
- Helper plus four direct starts completed 09:01:58, about 29 seconds from shell start. Each direct invocation timestamped in logs (same-second resolution), no nonzero exits or diagnostics.
- Reverified frozen input/price hashes 09:02:01.
- No guess requiring a retry; no stop, blocker or hint needed. Intentional construction refusal was a defined stop, not a blocker.

## Commands
Exact launch script run-walk.sh and input/logs in this folder. Setup from fresh folder:
```sh
export PATH=<WORKSPACE>/loom-workshop-r5/prefix/bin:$PATH
git --version; ocamlopt -version; gcc --version; python3 --version
cp ../q0355/round2/linux-quickstart.py .
git clone https://github.com/Gregory-Cross/LoomLang LoomLang
git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux build
cp ../q0355/round2/B2-T03.json .
cp ../q0355/round2/START-E3.json .
bash run-walk.sh
sha256sum -c frozen.sha256
```
Created changed.json by changing pool.v0 to 7, start to T03-changed, admission_map to i1=nat:7. Created own.json from START-E3.json, changing start and program caller label, v0=3 and sites to tuple with two distinct local reads of d.p; exact grants W=10,C=3. Refusal copy lowered C to 2 and renamed start. PREDICTIONS.md gives the derivation, frozen hashes prove the retained bytes. Commands to create each modified document used Python json loads/dumps with compact separators and final LF. Direct launches use 1 GiB virtual-memory, 8 MiB file and 12-second time limits; helper uses its own limits.

## Actual outcomes vs frozen expectations
- Helper B2/T03 ordinary returned result 5. Literal saved B2-T03.json with direct linked-exact command: result 5, debit [1,0], availability [0,0], total [2,0].
- changed.json returned 7, same debit/availability/total. Key rename and final LF count were clearly documented.
- own.json returned "⟨3,3⟩", selected debit [7,3], availability [0,0], total [10,3]. This is an intentionally aliased tuple with distinct written local reads; s=2+2, j=2, entry and reads work 3, tuple work 7 and construction 3. Private projection references formed,1 and both positions v0.
- refusal.json exited 0, projection stop.axis=construction, available [7,2], selected debit [0,0]; final private tuple event PairCheck requested [7,3], deficits [0,1], committed_pair [3,0], no hold/debit, commit prefix 3. Exact prediction matched.

## Sceptic's findings
The pinned clone and named helper were unambiguous in this simulation; no problem editing and actually invoking the first fixture. The strongest usability improvement is a complete current-edition starter next to the price sheet that lets me change just the sites and grant. I guessed that context.admission_map "MLocal" is a caller label rather than an independent binding of the admitted natural (the starter used 0 and my own used 3); the run did accept it, but a newcomer should be told explicitly what each context label denotes, not infer correctness from acceptance. The README starts with B3 prose example and then runs B2/T03; quickstart says these are distinct but it would help to signal this difference up front. SHEET says how to compute a selected event debit; Quickstart explains the distinction between last-line public projection and earlier private events needed for paid prefix. The untested apt route was not needed because the trial harness already had tools. It would be useful to specify whether the 10 minutes includes downloading the repository and installing dependencies.

## Three sentences on evidence
On this Linux run, the built evaluator reproduced the first example and its one-input edit and returned a predicted exact pair and metered construction stop on two personally created starts.
These observations agree with the stated draft rows for the four documents, but a finite set of author-independent simulated walks is not a theorem, not proof of source-to-graph correspondence, and not full conformance.
Neither this run nor the descriptor labels establish the pinned Windows build, independently bound descriptor, native compiled agreement, the two main Loom theorems or novel mathematical discovery.
