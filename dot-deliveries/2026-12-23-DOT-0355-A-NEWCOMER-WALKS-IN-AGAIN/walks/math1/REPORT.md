# Simulated first-time mathematician (round 1)

Not a human trial. All runs on Linux by Dot, using the pinned public source and documented teaching helper, no Windows build/acceptance. All four goals completed without a root hint or editing source.

## Path and elapsed time (UTC from terminal)
- 08:59:11 opened snapshot README.md. Clear separation of actual runnable graphs, illustrative syntax, Windows replay and Linux teaching route; I followed Linux route. 
- 08:59:13 opened LINUX-QUICKSTART.md, which prescribed clone, detached pin, helper commands, expected observation, and resource limits.
- 08:59:16–24 checked tools and cloned, detached at 3240bc189346a71dad3962dae1191fb6033a4ff8, built under shared flock. OCaml 4.14.1, GCC 14.2.0, Python 3.12.16, Git 2.56.1. 
- 08:59:19 opened SHEET.md concurrently with build: identified tuple and length quotes and complete E3 template, entry and linked-exact. At 08:59:21 opened QUICK-ERRORS.md, learned launch command and purchase-key caveat.
- 08:59:27 first documented command `python3 linux-quickstart.py LoomLang loom-linux one` under shared lock returned B2/T03 result 5, empty public actions/state, exit 0.
- 08:59:29–35 followed the Quickstart reference guide link to reference/ocaml/README.md and its PROGRAM-INPUT.md, first 57 lines and E3 clauses (112–126). It gave program-stdin and B2 fields. Directory listing of same folder located b2-program-starts.json; loaded T03 from the list at 08:59:37–40. 
- 08:59:40 wrote first-modified.json, also copied complete E3 template to sheet-start.json. Predicted return 8 after changing the offered input value to 8 and matching admission-map label. New start name (T03-mod). 
- 08:59:51 wrote own.json and refusal.json using the template, froze predictions.md and hashes before executing any custom run.
- 08:59:51 ran all three custom launches under flock and limits; exit 0, no stderr in each case. At 08:59:54 inspected private-event quote totals in saved records. Total to verified goals ~43 seconds (accelerated simulated reading; NOT a human timing).
 
## Exact commands / preserved evidence
See walkthrough.log for commands, outcomes, tool versions and argument byte lengths, predictions.md for pre-run paper calculations, and first-modified.json, own.json, refusal.json for exact input bytes. Clone/helper command used the PATH supplied by trial setup, then:
```sh
git clone https://github.com/Gregory-Cross/LoomLang LoomLang
git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux build
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux one
```
Each custom command used `ulimit -v 1048576; ulimit -f 7812` (bash non-POSIX uses 1024-byte blocks, 7,999,488 bytes; cap <=8MB), then same flock and `timeout 12s ./loom-linux/evaluator KEY OBSERVER program-stdin N < FILE > OUT 2>ERR`, replacing KEY/OBSERVER/N/FILE as follows:
- B2/T03-mod ordinary 559 first-modified.json; modified.out reports ordinary result 8.
- E3/MathPairLength linked-exact 750 own.json; own.out reports result 2, selected debit [3,2], available [0,0]. Private request sequence [1,0],[1,0],[1,0],[8,3],[3,2] matches frozen prediction.
- E3/MathPairLengthShort linked-exact 755 refusal.json; refusal.out reports construction stop, selected debit [0,0], available [3,1]. The final length quote was 3/2, following a paid 11/3 prefix; construction deficit 1. This is a benign evaluator resource refusal rather than parser or tool failure.

## Friction, mistaken guesses and stops
- No failed guess, failed execution or genuine stop. Did not try Windows or invented syntax. No full suite run (outside goals).
- Quickstart's first fixture is B2/T03, yet Quickstart does not identify its on-disk file or show how to edit this precise first fixture. Found it by directory listing, after reading program-input docs. The QUICK-ERRORS.md sample says save “the supplied healthy example” as start.json and uses E3/newcomer-00; that does not name the B2 fixture or the SheetLocal example. PROGRAM-INPUT.md clarified key naming. Directly link the B2 fixture and supply a one-line extraction/mutation command or one complete first-example document anchored to the same key.
- SHEET.md's “Bind the exact E3 descriptor independently” is not an executable novice instruction; its sample uses K0/H0 labels. Used the sample labels as demonstration-only, did not assert independent descriptor binding. Program-input says labels supplied by caller. For researcher users, add a short sentence defining labels vs hashes and what independent binding means.

## Three sentences on evidence
This run demonstrates the recorded teaching example and a changed input, and reproduces the hand-computed E3 tuple/length result and selected fuel charge, with a distinct predictable construction refusal on one smaller grant. Those are finite agreements on specific input bytes with one Linux evaluator, not a proof of all E3 semantics, any Loom theorem, or agreement of native compilation. The independent-review, platform qualification, complete language and SkeinLab mathematical-discovery claims remain separate from what these observations establish.
