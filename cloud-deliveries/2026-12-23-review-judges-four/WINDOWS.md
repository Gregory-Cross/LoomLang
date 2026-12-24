# What only a Windows PC can judge

NOT RUN here, all of it. `Py`, `$TOOLS`, `$W`, `$N`, `$D`, `$E4`, `$BAD` are those of `edition-four-whole/INSTALL.md`.

| What | Command or test | Why not on Linux |
|---|---|---|
| The two images of the evaluator (regular, probe) and their digests | `Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/regular"` (and `--probe`), `tools/pin.py`, then both builds again: exit 0 | pinned OCaml 5.5.2 and MinGW. Here: OCaml 4.14.1, regular source only |
| The 13 older suites by both images | the loop over `run.SUITES` in INSTALL 3. **Without mend/1 it stops at `b8`** | the regular build passes here, the probe build is NOT RUN |
| The set of E4 and of E3 by both images, also renamed, and with `--probe` | INSTALL 3, `tests/run.py --set large`, `E3/tests/run.py evaluator ... --probe` | the probe image |
| The evaluator's limits in the pinned image | `Py "$D/a4_ends.py" --reference "$W/regular2/evaluator.exe"`, `Py "$D/a4_limit.py" "$W/regular2" "$N/limit"` | stack and heap of that build |
| The number of the source gate | `Py reference/ocaml/tools/source-gate/source_gate.py --sources "$W/probe2" --base "$W/main-probe" --ocaml-root $TOOLS`: exit 0, `in_scope_count` 0, `open_item_count` near 2,800 | it accepts OCaml 5.5.2 alone. My number is an estimate |
| All pins | `Py compiler/check_pins.py` | it reads the toolchain and the images |
| The judges on real receipts | `Py "$D/a4_ends.py" "$N/ends"`, `a4_set.py`, `a4_compared.py`, `a1_deep.py` | launcher, mapped image, exit codes above 2^31 for a crash. My receipts are made up |
| The gate on a real plan | `Py "$D/gate_trial.py" stand-in "$N/trial"`; and one launch of an E4 row without its table: `withheld`, `there is no table of stored starts E4-A4 in this tree` | the launcher needs Windows |
| The rows of the two long starts, and a long run through `stream_compare.py --answer long-row` | `Py "$D/long_rows.py" START.json NEW_DIR "$W/regular2"`, then the plan | `CREATE_NO_WINDOW`, pinned evaluator |
| The account of a long row against a real image | the row test "the row's account exactly" in the receipt of that run | compiled image |
| A compiled program that really runs out of storage at an `add` and at another event, for both observers | a twin of `a4_ends.py` whose allocation fails; its bytes to `run.py`, `a1_compare.py` and `stream_compare.py`: three times "no answer" | this ties the form that the judges expect after a stop to a real image. Here it is tied to the evaluator (2,443 stops) and to the text of `a1_records.c` |
