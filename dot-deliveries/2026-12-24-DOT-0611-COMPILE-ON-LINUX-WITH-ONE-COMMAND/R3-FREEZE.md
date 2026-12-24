R2 actual max-bytes64 test ended as INCOMPLETE (correct), but counted
one whole buffered read before killing and drained further buffered
bytes, reporting ref16218/C62993 instead of the first excess byte.
R3 only reads up to configured cap+1, closes stdout on that first
excess and kills its owned child, preserving and comparing exactly
that observed prefix. Keeps R1/R2 source and receipts. No extra
promise about OS pipe bytes already queued but unread. No changes
to compiler, source projection, or semantics. Re-run byte cap and
synthetic controls, then all remaining corpus on R3.
