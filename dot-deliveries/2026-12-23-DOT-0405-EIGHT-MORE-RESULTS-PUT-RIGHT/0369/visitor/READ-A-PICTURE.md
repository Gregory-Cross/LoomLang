# Read one run's picture
These two actual older Linux reference runs add 5 and 2, with the same program and input, not a simulation of a successful computation.
1. Open visitor-return.svg. The entry and two reads cost 1 work each. The addition costs 33 work and builds three logical cells. At grant 40 work and 5 construction, it returns 7. The long drop in the work line is the addition.
2. Open visitor-stop.svg. Only the work allowance changed, from 40 to 35. The entry and two reads paid 3, leaving 32. The addition requests 33 and is short by one work, pays nothing, and returns no value; all possible construction widths would fit, even though the exact width has not been measured. The cross marks the known shortage, not paid work. 
3. The SVG copies a recorded result; a forged result or omitted final step may still pass its order and sum checks. Verify the evaluator/bytes independently if the result matters. Work is reference tariff, not seconds; construction counts logical cells, not physical memory.

To redraw supplied captured bytes:
    python -B ../draw.py visitor-return.jsonl --edition E3 --names current --provenance external-unverified > copy-return.svg
    python -B ../draw.py visitor-stop.jsonl --edition E3 --names current --provenance external-unverified > copy-stop.svg
The provenance word is the caller's label, not verified. The older reference records have content-based interned names; current draft E3 fresh formation names not run here. This pair reproduces the mathematical example identified by reviewer, not the unbound exact newcomer's first.json file. No need to know compiler internals to read these drawings.
