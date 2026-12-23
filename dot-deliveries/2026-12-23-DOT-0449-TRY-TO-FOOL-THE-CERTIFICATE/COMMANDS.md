# Commands and limits
Ran in cloud scratch, Linux by Dot; no installed compiler run, no PC.
- Before use: rechecked all 290 staged public input lengths and SHA-256 against public-inputs.json, copied to INPUT_BINDINGS.json. Frozen FREEZE, CHECKER-FREEZE, CONTROL, BLIND-TRIAL, GCC, DIGEST-AUDIT hashes prior to each respective test.
- From scratch root: (ulimit -v 4194304; timeout 120s flock -w 90 loom-workshop-r5/build.lock python -B q0449/delivery/control.py) > CONTROLS.log 2> CONTROLS.err; exit recorded 0.
- Same cap/time/lock for python -B q0449/delivery/blind_trial.py; exit0. Blind writer separately made concrete texts, did not execute. Four repeat rules no compiled instance.
- (ulimit -v 4194304; timeout 90s flock -w 60 loom-workshop-r5/build.lock python -B q0449/delivery/gcc_control.py): child GCC preprocess, compile and run each under timeout10s, exit0. GCC-VERSION.txt; toy only.
- From delivery: ulimit -v 4194304; timeout 20s python -B digest_audit.py; exit0.
- python -B pack_blind.py reconstructs the independent frozen inputs losslessly; original scratch blind/ is outside delivery. To restore in a fresh directory, verify BLIND-ARCHIVE.json parts SHA/length, concatenate Base64, decode gzip, verify compressed and raw SHA/length, decode each embedded file data and verify per-file SHA before writing its relative path. The archive preserves writer freeze. Replaying paths expects q0449/blind and q0449/inputs under isolated scratch; reader probes similarly expect q0449/reader and q0449/delivery.
- Native source bound hash audit: git object bytes from public-queue-r4/repo.git show 93fdc265e41a1e910689d3c11165d84f41b45463:compiler/m2/runtime/a1.h streamed for SHA only; mismatches earlier named old commit, no read/use of contents. No attempt to compile/link actual Loom C.
- Independent review in reader/ records its commands and bound. No limits were reached in completed static or toy panels.
