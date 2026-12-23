# Run the reference evaluator on Linux
This ten-minute *teaching route* is **not** the pinned Windows/OCaml 5.5.2 build.
It needs a public clone, Python 3.10+, OCaml native compiler 4.14+, GCC and ordinary Linux tools.
Zarith may be installed alongside OCaml; these reference sources do not actually link it.
On a Debian-family machine, if packages are missing and you permit system installs: `sudo apt-get install git python3 ocaml gcc libzarith-ocaml-dev` (not trialled here).
Check `git --version`, `ocamlopt -version`, `gcc --version` and `python3 --version`.
Open a terminal in a folder where you can create new directories.
Download [linux-quickstart.py](linux-quickstart.py) and save it in this terminal’s current directory, beside the future clone.
```sh
git clone https://github.com/Gregory-Cross/LoomLang LoomLang
git -C LoomLang checkout --detach 3240bc189346a71dad3962dae1191fb6033a4ff8
python3 linux-quickstart.py LoomLang loom-linux build
```
The script creates the new sibling directory `loom-linux`; choose a different fresh name if it already exists, and use that same name in all three commands.
It checks raw and staged source locks, selects regular (non-probe) OCaml expressions, and adds only two missing List helpers.
Nothing is written in the clone. No pinned Windows tool or compiler installation is claimed.
Run one of the repository's resolved-program examples:
```sh
python3 linux-quickstart.py LoomLang loom-linux one
```
Expect B2/T03: the evaluator returned 5 (the displayed JSON also has empty public actions and later-readable state).
The fixture has a local parameter return, not yet a source-language parser session.

## Edit the first example
Save [B2-T03.json](B2-T03.json) beside the clone. This is that exact fixture's document, extracted from the hash-bound list; the helper above runs the same logical start.
Run the document itself (standard input is counted in **bytes**, including its final LF):
```sh
./loom-linux/evaluator B2/T03 linked-exact program-stdin "$(wc -c < B2-T03.json)" < B2-T03.json > first.jsonl
tail -n 1 first.jsonl
```
The full file contains private events; the last line is the terminal projection, not the complete proof. Expected result 5, selected debit [1,0], available [0,0]. The last paid private event records cumulative committed_pair [2,0]; it is not in the public projection.
Copy B2-T03.json to changed.json; change pool.v0 to 7, start to T03-changed, and context.admission_map label to i1=nat:7. Invoke with key B2/T03-changed and changed.json in both places. Expect 7, same debit.
For your own current-edition program begin with [START-E3.json](START-E3.json) and [Edition 3 on one page](SHEET.md). Use key E3/SheetLocal until you rename start; thereafter use its new batch/start. The complete first E3 example returns 0 with total [2,0].
For a refusal, lower grant.W to 1 in a copy (keep C=0); predict the paid prefix before you run. A refusal may exit 0: inspect the projection, not just exit status.
Read [common error messages](QUICK-ERRORS.md) for exact input faults. Ordinary shows only terminal observation; linked-exact adds selected debit and availability (when linked event never commits, debit zero and final availability).
K0 and H0 and context.admission_map are caller labels in this teaching example, not verified hashes. Preserve the shape and use a descriptive new label when editing an input. The edition's independently bound descriptor and exact source-to-graph evidence are separate obligations; a successful teaching run does not establish them.

Now compare every regular fixture suite to the byte counts and SHA-256 values in the repository runner:
```sh
python3 linux-quickstart.py LoomLang loom-linux suites
```
Expect 13 PASS lines, 904 observer runs in total.
A PASS is exact equality of that suite's record length and digest; it is not a Windows installation or independent review.
A nonzero evaluator exit, diagnostic, timeout, missing tool, lock mismatch or unequal digest is a failure, not a pass.
A compile command times out after 120 s; a fixture run after 12 s; each process has a 1 GiB address-space/8 MB file limit.
Do not overwrite a failed build. Read the error and retry with a new sibling directory after resolving it.
For authoritative pinned Windows commands and more fixture protocol detail see `reference/ocaml/README.md`.
Author trial: Debian 13, OCaml 4.14.1 and 5.2.1, GCC 14.2 and Python 3.12; both passed all 13 suites. No second distribution or empty-machine trial.
