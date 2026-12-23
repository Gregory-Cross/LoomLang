# Reproduce
Use fresh scratch with exact hash-bound public input tree under CARD/inputs and this delivery. graph.py imports supplied 0342 fraction_base/integer_base only; no network dependencies. All runs serial under shared lock (argument LOCK) with 1GiB address-space and 5s per native child; first 8MB file cap, separately frozen 64MiB restarts. EVALUATOR pinned base regular Linux binary SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad.
    python -B CARD/delivery/panel.py CARD > CARD/model.jsonl
    python -B CARD/delivery/frontier.py CARD
    python -B CARD/delivery/native.py CARD EVALUATOR LOCK
    python -B CARD/delivery/native-large.py CARD EVALUATOR LOCK P03 P04 P05 P06 P07 P08 P09 P10 P11 X007 X008
    python -B CARD/delivery/native-wrong.py CARD EVALUATOR LOCK
    python -B CARD/delivery/native-remaining.py CARD EVALUATOR LOCK
    python -B CARD/delivery/reducible.py CARD > CARD/delivery/REDUCIBLE-MODEL.jsonl
    python -B CARD/delivery/native-reducible.py CARD EVALUATOR LOCK

All native commands verify executable, generate exact start, record input/output hashes and precise paid work/construction/commit count, complete projection, exit/cap/error. Reader exact eight starts supplied separately. To build a new start:
    python -B CARD/delivery/make-start.py CARD CERT.json START.json 10000000 10000000
CERT low-high signed integer JSON e.g. {"f":[2,0,1],"kind":"eisenstein","p":2,"shift":0}; factor has a,b lists; mod has rows each with p and factors lists. Selector:
    EVALUATOR DOT0360/check ordinary program-stdin "$(wc -c < START.json | tr -d '[:space:]')" < START.json
Use lock/caps as native runner illustrates. The model is mathematical tariff execution of same written graph; no physical price from it alone.
