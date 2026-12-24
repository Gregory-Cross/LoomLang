Python 3.12.16, OCaml4.14.1, Linux by Dot. One shared build lock, ulimit -v4194304, per panel chunk timeout120s, compile40s, native/ref child15s and 8MB file cap. Compiler GCC version below. Scope assembly script applies only relevant exact patch files. 
- python -B assemble.py CARDROOT (scratch tree pre-copied from bound compiler/reference/docs)
- use git apply --check on UNMATCHED.patch in assembled tree, then apply in scratch only; PATCH-BINDINGS exact pre/post hashes.
- bound linux-quickstart.py BUILD build using installed OCaml prefix; no external tool install.
- python -B texts.py CARDROOT
- python -B panel.py CARDROOT stored a3b-pair, then a4-pair; fresh chunks0-100,...900-1000 each profile
- python -B kept_records.py CARDROOT stored a3b-pair (preimages staged in work/before)
- python -B check_text_drivers.py CARDROOT stored a3b-pair
- python -B mutants.py CARDROOT stored a3b-pair; one fixture-corrected retest mutant_retest.py
- python -B second.py CARDROOT stored a3b-pair; fresh chunks; E3 exact and E4 semantic projected/rule trace only.
- python -B blind_compare.py CARDROOT stored a3b-pair using reader scratch expected suffix bytes; delivery only hashes.
- python -B escape_probe.py CARDROOT stored a3b-pair
Native source objects cached only per exact bundle/shim bytes; no Git writes. Full Windows recipe, source gate, compiler assembly reader/accepted install NOT RUN.
gcc (Debian 14.2.0-19) 14.2.0
