| A limit of the build, seen, with its source | The largest size that was tried |
|---|---|
| 64 simultaneous non-tail frames including root (0493; machine/a1_emit.py DEPTH, runtime/a1_runtime.c:1579-80). Call opening 65 stops with stack guard. | 0493 tried 128-frame chain; exact through 64; 65 and 128 stopped. |
| 4,000,000 bytes per native event record (0493; runtime/a1_records.c:12); depends on identifiers, access positions and observer, not a digit maximum. | 0493 tried equal-width n=20,000 (20,001 bits); n=13,839 fit, n=13,840 crossed, for its particular names and low-bit difference. |
| Finished bundle check refuses measured frame >=4,000 bytes (machine/a1_bundle.py:34,150); Windows recipe sizes unmeasured by Linux. | No pinned Windows frame measurement. |
| No general tuple size cap established. | 0493 tried 200 tuple slots. |
| No general arithmetic digit cap established. | 0493 tried 20,000-bit add/sub. |
