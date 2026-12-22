# Author-only commands and limits

Inputs: individual public git blobs at the immutable pinned commit as recorded in INPUT_BINDINGS.json; all SHA-256 checked by coordinator on Acer1 and again in cloud before the author reads. No private routing input is copied.

From this packet's scratch delivery directory reproduce:
~~~sh
python -B gen_start.py
sha256sum -c PRE-RUN.sha256
flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python --version; python -B gen_start.py && sha256sum -c PRE-RUN.sha256 && python -B desk.py && python -B independent.py'
~~~
Executed shared lock path was the queue-check.lock in the cloud scratch root; from a card's delivery directory it is ../../queue-check.lock. The final serial check redirected stdout/stderr into LOG.txt, and exited 0 as recorded. No repository program/import or native execution. Python 3.12.16. Desk caps: 10,000 written sites, 4,000 reached priced events per run, 128 logical activations per run. Direct calculation exactly 127 residues. No cap reached and none silently treated as a result. Output reproduces two contiguous normalized event files for the ordinary desk run and checks equality with a fresh linked-exact modeled run, as well as the two small controls. Full actual wire record is NOT RUN.
