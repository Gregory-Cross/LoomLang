Implementation notes. Every tag is a fixed literal known by its constructor;
each field list starts with its cardinality and colon. Each field is preceded
by its UTF-8 byte length and colon. Name str vs num tags are distinct;
bound-name display text is omitted but binder visibility kept. Expr literals
encode natural decimal or exact strings. REC lines contain JSON transport
only; the hash receives decoded UTF-8 canonical body. Root domain prefix
loom-theorem-deps-v1 plus NUL; root name and digest, then all canonical names
(sorted) and their body SHA-256s, including root again. Counts are independently
reported; parent digest depends on names, kinds, bodies and types and closure.
Lean's own Expr.hash and mixHash are not cryptographic pins. SHA-256 provided by
Python hashlib. A valid stream must have at least one ROOT, unique records and
complete named records for each sorted closure. The pipeline must check Lean
exit and hash consumer exit (bash pipefail); a truncated stream must not be
promoted to kept pins. The compare.py checker rejects missing/extra/moved roots.
