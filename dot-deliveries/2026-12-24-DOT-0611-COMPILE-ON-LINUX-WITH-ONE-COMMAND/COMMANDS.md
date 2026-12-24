Reproduce from exact public staged inputs and verified delivery.
Original reader R1 compile-linux.py; main census first100 offers
R1, remaining1586 R3; final message-only script R4.
 
python -B compile-linux-r4.py --inputs INPUTS --work OWN_EMPTY_WORK --lock SHARED_LOCK --ocamlopt OFFICIAL_OCAMLOPT --program INPUTS/examples/03-recursive-sum/program.json --kind value --input INPUTS/examples/03-recursive-sum/input-2.json --compare
python -B compile-linux-r4.py --inputs INPUTS --work OWN_WORK --lock SHARED_LOCK --ocamlopt OFFICIAL_OCAMLOPT --panel --lo 0 --hi 843 --compare --observer both

Main actual command intervals R1 0..50, R3 50..150,150..450,
450..843. One offer per shared slot R3, exact scope source
assembly and fresh regular projection; no raw event stream files.
Exact reference executable SHA in REPORT. Postsource bindings
from eight scoped git apply checks (no Git writes).
 
Fault controls: test-wrapper.py (R1), -r2.py, -r3.py, -r4.py,
each under same shared lock, 4GiB cap,10s outer bound, no altered
native C. Actual missing gcc via --gcc nonexisting path;
old-version-only executable prints 7.5.0 and never compiles;
--max-bytes64 on shelf03 healthy pair proves byte cap
(R3 exact65 first excess); unmatched public start no-text.
Quote width neighbor generated from public far-shl fixture
with middle operand binary width62/63, W2^62; see frozen plan
and report, no actual giant value construction possible.
 
Only final R4 installed by proposed new-file patches. Apply
checks in own scratch: python -B make-patches.py Q EMPTY_DEST,
exact postimage compare. No original checkout changes. Reader
own program/start receipts safe public digest only.
