Byte-exact replay-tool copies used in 0393. Actual executions used tools
at delivery root, not the copies in this folder. To repeat from a separate
scratch copy, put common.py and poly-panels.py beside the containing 0360
folder (same layout as 0393/delivery). Run from there under 1GiB.
The model reads existing prior result and input files in 0360.
Create a fresh test destination (copy of 0360 without R1-* generated
output files) so existing outputs are preserved. For native, common.py's
workshop paths are layout-specific; either reproduce the actual bound
Linux workspace or adapt the paths explicitly and re-freeze, checking
the evaluator SHA and source locks shown in NATIVE-BINDINGS.json.
Native reads the frozen R1-NATIVE-PLAN.jsonl and appends unrun keys.
No hidden source files are needed by the graph model. The native binary
itself is not embedded, and old generators still need unbound helpers;
neither is claimed standalone runnable without the specified host.
