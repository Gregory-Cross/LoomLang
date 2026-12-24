# Reproduce the Linux reference runs
Verify all INPUT shards and the two exact source/executable locks before use. Create private scratch /tmp/loom-q0603. Copy bound base reference/ to stage3 and stage4; apply only reference/ocaml sections of final series patch1 to stage4 using git apply --no-index --include='reference/ocaml/**'. All staged 22+22 source files must match SOURCE-MATCH.txt (0599 bound lock); exact Linux OCaml4.14.1 images eval3 SHA 889ac270d1d52c5831874d59cb5204dbe52cb32e3a1e264b66469600f1b9b919 and eval4 SHA 72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8. This card reused those exact builds rather than recompiling. Stage image bytes to scratch eval4/eval3. No compiler or installed run.

Under 4GiB RLIMIT, one shared slot for each small batch:
- python -B measure.py <card-input-root> <first> <last>, with first=0,2,...12 and last=first+2, baseline (no candidate source yet).
- Freeze FORECAST then python -B rewrite.py <card-input-root> <delivery/programs>. Verify PROGRAMS.sha256.
- python -B draw.py <card-input-root> /tmp/loom-q0603/data, verify DRAW.sha256 and RUN-FREEZE.
- python -B pairs.py <card-input-root> <03|08|10|12> <shelf|larger>, one subpanel at a time. Each program accepts the same public host-adapted input via bound examples/run.py make_start; E4 profile a4-pair.
- python -B draw-fast.py <card-input-root> <03|08|10|12> <first> <last> for first=0,50,...950; rotate all four jobs before next block. Streaming SHA, final complete projection only. Actual measured per pair results contain no raw records.
- Keep raw output only in memory, never persist. 30s per offer, 64MiB stdout, 1MiB stderr/line; per batch shell timeout150s; 180s flock waits. Recheck complete records and caps; no aborted/capped comparison counts as same-answer.
- All 4 programs in programs/ are complete postimages with unchanged host adapter. Do not install automatically, do not edit base.
