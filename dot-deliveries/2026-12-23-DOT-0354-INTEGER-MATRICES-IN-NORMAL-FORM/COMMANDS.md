# Replay with public bound sources
Use a new scratch copy of card directory with INPUT_BINDINGS exact files under inputs/ (prior 0332 library, integer_base and fraction_base are open inputs). The generator imports those exact bound helpers; no arbitrary network resolution. Shell commands from parent checkout, EVALUATOR is the regular Linux evaluator built at card base and SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. LOCK is shared native lock. All calls serial; 1GiB virtual memory. The native helpers enforce per-child 5s and first 8MB or separately frozen 64MiB file caps.

    python -B CARD/delivery/panel.py CARD > CARD/model.jsonl
    python -B CARD/delivery/frontier.py CARD
    python -B CARD/delivery/native.py CARD EVALUATOR LOCK
    python -B CARD/delivery/native-large.py CARD EVALUATOR LOCK P05 P06 P07 P08 P09 P10 P11 X00-diagonal X00-divisions
    python -B CARD/delivery/native-wrong.py CARD EVALUATOR LOCK

The model is Python execution of the resolved graph with exact tariff; it is not a reference-machine run. Complete input start for a user-supplied JSON certificate:

    python -B CARD/delivery/make-start.py CARD snf CERTIFICATE.json START.json 10000000 10000000

Use ob instead of snf for the congruence obstruction. The generator writes a resolved start with batch DOT0332, start check; supply exact byte count and EOF. Acquire shared lock and apply actual memory/time/output caps (native.py demonstrates this). Run:
    EVALUATOR DOT0332/check ordinary program-stdin "$(wc -c < START.json | tr -d '[:space:]')" < START.json

Positive result is JSON result 1. 0 refuses; no complete projection is no conclusion. All source files are public and hash-bound; this is an author Linux run, not installation acceptance. Reader folder has exact three independent hand-case inputs and logs; native records for main panel are summarized by exact SHA, output bytes, paid totals and projection. R0 source/model and early reader exit2 retained.
