# Reproduction
SOURCE: all 144 sealed public files are bound by INPUT_BINDINGS.json; 0302 regular reference Linux evaluator reused, exact binary hash c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad, OCaml 4.14.1, GMP 6.3.0, Zarith 1.13, m4 1.4.19; Linux shell/linking adaptations and 0302's stand-in compat.ml for List.find_index and List.filter_mapi. Run on Linux by Dot, not installed or accepted. E4 evaluator NOT RUN because not among this card's sealed inputs. Only standalone mathematical models were changed; no altered Loom programs executed.
In fresh scratch copy of the packet, retain the delivered frozen files, supply paths to the bound eight.txt, regular binary and common build.lock. Move any previous MODEL.jsonl, ACTUAL.jsonl and captures elsewhere in scratch before rerun (the two ledgers append). No writes to a shared checkout.
```sh
ulimit -v 1048576
(cd .. && sha256sum -c delivery/FREEZE.sha256) # parent contains delivery/
sha256sum -c CODE-FREEZE.sha256
python -B experiment.py /absolute/path/to/eight.txt /absolute/path/to/evaluator /absolute/path/to/build.lock
```
The helper replay.py is copied from 0319; only its capture function is used, not its E4 main. Every child has 1GiB AS, 64MiB stream and 4s time cap, shared lock per child. All actual starts built with the unchanged E3 program; PROGRAM-E3.json is the readable exact original graph. The 0319 PriceModel uses 300k-event cap; no host limits reached. Input exact bytes reconstruct using checker.make_start(panel.fromjson(row['input']),row['id'],3) with compact json + LF. Captures are complete for retained cases, all others logged with byte SHA and full paid tally.
