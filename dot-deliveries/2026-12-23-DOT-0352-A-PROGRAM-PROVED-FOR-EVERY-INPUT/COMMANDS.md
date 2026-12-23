# Commands and bounds
Use the exact named public peer source in a scratch copy with the requested Lean 4.34.0. Set address-space limit 1048576 KiB and LEAN_NUM_THREADS=1; version command lean -j1 --version failed under this cap. The compatibility-only attempt used Lean 4.19.0, also under the cap, and compiled unchanged modules in this order with LEAN_PATH set to the copy root:

    for m in Value Program Price Run Total Allowance Width Refused Rules Admission; do
      timeout 90 lean -j1 -o "LoomE3/$m.olean" "LoomE3/$m.lean" || break
    done

Value/Program/Price/Run succeeded, Total exited1 out of memory; the rest NOT RUN. Each supplementary attempt was timeout 90 lean -j1 ParityArithmetic.lean (then ParityMath.lean and ParityPure.lean), no peer changes. Retry pure with a lower stack limit, single CPU affinity, and output .olean mode also failed; logs contain exact statuses. No axiom output was fabricated.

Under the shared native slot, from the packet directory:

    python3 panel.py freeze unused > forecast.jsonl
    python3 panel.py run fresh-capture --exe /path/to/verified/evaluator --forecasts forecast.jsonl --start 0 --stop 621 > replay.jsonl

Author ran batches [0,30), [30,60), ..., [600,621) under the slot, concatenated in order. panel.py prechecks exact executable SHA and every regenerated forecast. Raw samples are preserved; other streams can be regenerated from exact frozen inputs and checked by hash. ARCHIVE-INDEX.json specifies base64+gzip lossless replay; strip newlines and concatenate chunks in order before decoding. Every per-child run is capped at 1GiB, 12 seconds and 8,000,001 stream bytes. Good actual statuses are distinct from missing, signal or timeout.
