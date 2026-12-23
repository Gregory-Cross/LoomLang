From the card scratch root q0494, with inputs exactly as bound and the earlier workshop prefix, no network required:
1. python -B delivery/stage.py (includes full peer patch application and peer stage checks)
2. python -B delivery/build.py
3. timeout 210 bash inputs/dot-deliveries/*0302*/evaluator/build.sh new-prepared ../loom-workshop-r5/prefix new-build ../loom-workshop-r5/build.lock
4. python -B delivery/compare.py (old reader six-case comparison)
5. timeout 60 python -B delivery/variants.py
6. timeout 40 python -B delivery/extra.py
7. python -B delivery/independent.py
8. timeout 15 python -B delivery/bound.py
During original run, stream_reference.py hunks were applied separately with the exact peer-patch slices; stage.py now applies them directly. Actual executable source and locks otherwise unchanged. Commands require fresh staging directories; patch scripts must never target an existing working checkout.
