# 0144 · Pre-run predictions

**SOURCE.** Pinned driver lines 145–177 separate the encode handler, the stdout
handler guarded on non-recovery, and the outer terminal handler. Run record
lines 61–73 supply the status/exit mapping. The source paths and input bytes
are bound separately. This file and the hand table are recorded before running
the checker; these are predictions, not observations.

**INFERENCE.** The regular success is one primary encode, one stdout write and
one raw exit. A primary Out_of_memory / Stack_overflow does not attempt the
original stdout write: it first builds and encodes a new tool error and tries
that on stdout with recovering=true. Normal stdout Sys_error instead builds
tool.report_io with the original OS message and no public phase fact; an
ordinary other exception builds tool.internal_error with phase report and
the stipulated printed reason. Both normal-stdout recoveries target stderr.
A failure at any reached detailed operation reaches the same static stderr
attempt then raw exit 4 (even if the static attempt fails). There is never a
third encoding. Failed writes do not imply empty observed streams.

**Predicted counts.** 29 labels per starting outcome; 116 total: 4 normal,
16 detailed successes, 48 terminal write successes, 48 terminal write
failures. Raw exit counts are 1 at 0, 1 at 2, 1 at 3, and 113 at 4. Longest
trace is 7 modeled calls including the nonreturning exit. Maximum 2 encode
attempts and 3 writes including static stderr. Across the correct matrix,
628 modeled calls: 116 primary encodes, 60 primary writes, 112 detail
constructions, 80 detail encodes, 48 detail writes, 96 terminal writes,
and 116 raw exits. Distinct synthetically supplied
OS strings for all four starts must survive on every reached tool.report_io
record; no unrelated setup facts should be copied into detailed facts.
The 16 existing descriptor rows should overlay 10 distinct labeled path
shapes (106 absent), not 16 executions or 10 exact byte witnesses.

**Negative predictions.** Each intentionally wrong model must disagree:
1. Retrying after a recovery-from-encoding stdout failure: first extra attempt
   instead of the terminal write, e.g. returned/encode-stack/write/terminal-ok.
2. Losing OS text: wrong attempt record at detail.build on
   returned/stdout-sys/recover.
3. Writing detailed recovery to the wrong channel: wrong detail.write
   channel on returned/stdout-sys/recover.
4. A third encoding: a premature terminal.encode on
   returned/encode-oom/encode/terminal-ok, where two encodes were attempted.
5. Running exit hooks: extra call before process.exit, e.g.
   returned/encode-oom/build/terminal-ok.
6. Letting terminal stderr failure change exit: wrong exit on
   returned/encode-oom/build/terminal-fail.

**PROPOSED scope.** Count only five report operation sites, the static write,
and raw exit; do not simulate the OCaml prefix, report JSON formatting, byte
transport, signal behavior, or real resource exhaustion. A completed report
write identifies a payload/channel, not measured bytes. Only the static
literal plus LF is exact abstract write content.
