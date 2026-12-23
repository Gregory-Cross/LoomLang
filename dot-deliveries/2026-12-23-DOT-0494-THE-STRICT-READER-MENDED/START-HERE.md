# Strict reader: a small start
This is a Python document gate for A3a, A3b and the A4 draft.
It is not the Loom evaluator or a compiler.
Use Python 3.11+ with no third-party libraries.
Save the following document to start.json on a single line.
```json
{"batch":"demo","start":"demo","context":{"admission":"a","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},"pool":{"zero":0},"admissions":{"h":"zero"},"offered":["h"],"grant":{"W":100,"C":100},"declarations":[],"program":{"entry":"f","definitions":{"f":{"parameters":["x"],"sites":{"s":["local","f.x"]},"root":"s"}}},"selection":["f","s",1],"builtin_pool":[]}
```
Run: python -B reader.py start.json ordinary
Expected: ["taken","zero grounds"]
Change the observer to linked-exact for a selected purchase.
Delete grant.C: a missing-required-grant report.
Delete grant itself: document refusal.
Set selection's visit to zero: linked-exact reports visit-zero.
Ordinary ignores that fault after syntax checking.
Remove admissions.h as well as grant.C: two grounds, no report.
Declare a choice twice using pairs: duplicate-choice-declaration.
See CONDITIONS.md and panel.py for more examples.
A report names the cause and locus; it does not run a purchase.
For multiple grounds it gives the count, not a preferred report.
Malformed input can yield a diagnostic without a fixed word or place.
Unknown profile is outside the reader's stated scope.
Counted text and compiled-image transport have different limits.
The gate does not prove return, payment, runtime success or compiler agreement.
These are draft author tests, not an installed or accepted Loom release.
