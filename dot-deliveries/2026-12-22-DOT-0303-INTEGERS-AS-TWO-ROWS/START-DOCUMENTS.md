# Full byte-exact start documents

The candidate library is the complete E3 program in PROGRAM.json. Every panel row has a unique ordinary start key and frozen complete document byte length and SHA-256. Nine unmodified full examples are published. To recover any of the remaining full JSON documents without altering a single byte:

    python -B emit_start.py 0039-check > 0039-check.json

The linked-exact controls use exactly the same document bytes on fresh observer purchases. Cut controls have keys cut-OP-W or cut-OP-C and their own frozen bytes. emit_start.py verifies document byte count and SHA before emitting. Generator source, fixed graph, input ledger, and all concrete start document hashes suffice to recover every full start, while avoiding more than 30 MB of repeated identical program trees. The native runner reconstructs each full document with the same function, checks each SHA and supplies it on documented program-stdin. No hidden data dependencies.
