# Commands and execution scope
Root acquired only the listed, hash-verified public input blobs from exact public pinned bare fetch. FETCH_HEAD and each source blob SHA-256 checked; Acer verified read only before work. No actual repository source executed. 
Local start UTC: START.txt. Freeze before file inspection: sha256sum FREEZE.md OBLIGATIONS.tsv, followed by date -u +%FT%TZ (in FREEZE.sha256). 
Reverified 24 listed source blobs by Python hashlib.sha256, compared against public-inputs manifest, under the serial check lock and 1GiB virtual memory cap. INPUT-CHECK.log records file byte/line counts. Read source with nl -ba, sed -n, grep -n, and awk literal column selections; no unlisted source opened.
Exact source inventory commands from assigned cloud scratch root:
```
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B q0213/delivery/inspect_source.py' > q0213/delivery/INVENTORY.log
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B q0213/delivery/check_sites.py' > q0213/delivery/CHECK-SITES.log
```
Python AST only; no repository module imported. Additional small stdlib AST inspection counted explicit list entries vs starred expansions without evaluating code. Source count arithmetic in BUILD-COUNTS.md. 
Python 3.12.16, Git 2.56.1, tool commands obtained from python -V and git --version. No actual test, compiler, native process, stand-in launcher, archived mutation or external capture. No resource stress. 1,048,576 KiB virtual memory ceiling for the serial static check scripts; finite set of 24 named files. 
Final bounded packet check (no project execution):
```
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B q0213/delivery/check_packet.py' > q0213/delivery/PACKET-CHECK.log
```
24 listed blob rehashes, freeze unchanged, all 72 obligation rows match frozen IDs, statuses and group references, 192 coarse source line spans are within listed file bounds. Counts/links are internal packet consistency, not content verification or test outcome.
