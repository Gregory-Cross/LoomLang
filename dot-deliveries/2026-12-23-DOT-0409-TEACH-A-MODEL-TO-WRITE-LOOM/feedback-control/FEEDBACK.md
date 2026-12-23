# Planted diagnostic control
Start UTC: 2026-12-23T14:23:45Z
Diagnostic supplied: program: literal outside the pool at main.b at /program/definitions/main/sites/b/1
The offending site b uses "literal one", but PLANTED.loom declares no constants. The notation sheet explicitly says "No hidden constant: const one 1". The entire repair is insertion of "const one 1" directly after the entry declaration, before main. No other program text changed. This supplies the declared literal and preserves x+1 for natural x.
This is a distinct planted control rather than a repair to task 04. Neither evaluator nor test inputs were read; no run was performed.
