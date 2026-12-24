Assemble own scratch T against explicitly verified public inputs:
bash delivery/ASSEMBLE.sh Q T
Read all input SHA shards before use. No git writes (git apply context
checks and apply to independent copied tree only). Archive E4
SHA256SUMS can be checked in T/compiler/m2/editions/E4/tests.
python -B delivery/shelf-docs.py T T/panel
Shared lock, 4GiB limit, 120 seconds per archive batch:
flock -w 90 LOCK bash -c 'ulimit -v 4194304; exec timeout 120 "$@"' _
python -B Q/delivery/panel.py Q T 4 0 100
repeat 100-document increments E3 434 and E4 843.
Model archive script same arguments, 50-doc batches.
For each shelf 0..69:
flock -w 90 LOCK bash -c 'ulimit -v 4194304; exec timeout 45 "$@"' _
python -B Q/delivery/shelf-one.py Q T INDEX static
repeat mode model. One model step cap50k, projected record128MiB.
No actual emitted C execution, no altered text execution.
The three frozen provenance cases only inspect plan data:
PYTHONPATH=Q/delivery/independent python -B Q/delivery/provenance-controls.py
All results logged locally then reduced to safe digests/lengths/classification.
