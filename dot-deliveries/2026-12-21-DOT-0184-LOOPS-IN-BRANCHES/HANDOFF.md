# Handoff: card 0184

**SEALED · Author paper evidence and independently cross-checked replay.** No native or compiler implementation result. Await the owner's integration decision. Begin at `REPORT.md`; use `GRAMMAR.md` for exact placement and operand-standing limits, then `HAND-DERIVATIONS.md` for a check without trusting the executable model.

**SOURCE / INFERENCE · Bound inputs.** Use `INPUT_BINDINGS.json` for the 21 reviewed public files and their pins. The two 0176 FORM fixtures are external reproducibility inputs identified by exact path, commit and SHA; the historical evaluator was not executed or imported. The fixture documents bind this packet's `PROFILE.md`; an installed `a3a-pair`/B4/B8 read cannot substitute for it.

**Replay.** From this folder with the 21 public inputs staged next to it at `../inputs/<repository path>`:
```sh
ulimit -v 1048576
python -B run_card.py --action verify
python -B run_card.py --emit-cut T01-else 2 - W-1 > /tmp/loom-0184-cut.json
python -B frame_model.py /tmp/loom-0184-cut.json --trace
```
For standalone new evidence without the two historical files: `python -B run_card.py --action write --skip-old` in a **copy** of the packet. That will rebuild a different, narrower results file; it is not a substitute for the sealed verify command. `--emit-exact T08-arguments 1 bridge` prints a smaller control; change depth to 62 for the first-adjacent, under-cap start. `frame_model.py --frames 64` deliberately truncates at the 65th frame, rather than fabricating an installed stop and projection. Full original paper records used for hand derivations are in `traces/`.

**INFERENCE · Limits.** Serial Python 3.12.16, no dependencies outside the standard library; ulimit virtual-memory bound 1,048,576 KiB. Full-model defaults 220 physical modeled frames, 100,000 event rows, 200,000 reaches and 20,000 active scope slots; observed maxima 194 modeled frames, 34,491 reaches and 3,028 active slots, with 17 separately run forced frame-cap stops. Deterministic final replay rechecked 83 generated files and exited 0. `REPLAY.log` records its command, runtime and UTC times.

**Review roles.** A private modeling worker (Max) built the direct paper implementation, programs, finite mutation matrix and report. A separate private reviewer (Max) derived the two 0176 anchors and wrote an independent evaluator/replay for the graded documents, first cuts and distinctions. Coordination, hashes and delivery binding are separate. The reviewer did not run the author's model to obtain expected results.

**Lessons:** An exact logical call record can stay unchanged when the number of physical frames changes sharply. Check frame classification with a paired boundary witness, and check staging separately with one old-scope read or a duplicate reference in two positions. The same private event shape must not accidentally stand in for all three kinds of evidence.

**New ideas:** Validate the compiled handoff with a three-way paired test: argument cutoff before Quote, refused Call after all arguments with no new bindings, and paid transfer with a new logical activation. Buy the recursive site's second visit separately. External measurement must name the stack/continuation quantity, not recover a frame count from meter totals.

**Timing (UTC).** First authored profile file timestamp: 2026-12-22T03:41:31Z. Verified replay window: 2026-12-22T03:47:37Z to 2026-12-22T03:47:48Z.
