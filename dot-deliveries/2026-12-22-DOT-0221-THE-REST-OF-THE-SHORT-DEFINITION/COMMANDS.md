# Reproduction
Run in delivery beside inputs matching INPUT_BINDINGS.json. Python 3.12.16,
standard library only; no repository runtime imports. One finite job at a
time with common queue lock and 1 GiB address cap:
 
    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B run.py' > R2.log 2>&1
    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B audit.py' > AUDIT.log 2>&1

Initial and R1 used same command with then-current run.py; historical harness
files are now run-initial.py and run-r1.py. Initial failed hand control;
R1 produced 300 unsupported malformed starts. For exact rerun, copy
historical harness into separate scratch delivery as run.py, retaining
adjacent inputs and frozen support/recursive/machine. Keep outputs separate;
R1-output-hashes.txt lists original R1 output bytes.

    sha256sum *.py
    date -u +%Y-%m-%dT%H:%M:%SZ

Freeze files generated using sha256sum and UTC date before execution;
historical manifest names run.py corresponding to run-initial.py.
HARNESS-R1 and HARNESS-R2 SHA lines similarly refer to saved R1 or final
run.py. Sequential stage files and freeze records are authoritative for
pre-reveal commitments. Integrated/proof summaries and audit postdate reveal.
Packet includes human-readable ledgers, full model A frozen normalized
record (both observer invocations), A/B digests and historical harnesses.
Model B records recomputed by independent machine in run.py, not repeated
after successful exact equality. R1 failure reasons and R2 all program
records preserved.
