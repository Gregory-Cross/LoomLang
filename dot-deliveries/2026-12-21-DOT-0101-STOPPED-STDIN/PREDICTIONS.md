# Frozen predictions: Card 0101

Scope: ordinary unplanted decoded regular return, all external bindings and cleanup/account assumptions fixed, plus one explicitly before-decode contrast. Synthetic predicates only; no launcher invocation or native/evaluator replay.

Sequence for each status: (final=false, EOF=false), (false,true), (true,false), (true,true); within each, exact, short-count-only, wrong-digest-only. The literal wire is fixed. Carrier is bytes; a short-count-only row changes the recorded count and retains the full-wire digest deliberately. A wrong-digest-only row retains the count.

| Status | FF | FT | TF | TT |
|---|---|---|---|---|
| ATTESTED | offer-final, all three | offer-final, all three | offer-EOF, all three | attested-clean / offer-count / offer-digest |
| INCOMPLETE | stopped-clean / stopped-count / stopped-digest | same | same | same |
| CAPPED | stopped-clean / stopped-count / stopped-digest | same | same | same |
| MISMATCH | stopped-clean / stopped-count / stopped-digest | same | same | same |

Prediction for these 48 rows: 11 ATTESTED ValueError('offer'), one attested return with cleanup PASS and row credit, and 36 withheld stopped returns, including 12 cleanup PASS and 24 cleanup FAIL. Every withheld row has comparison=incomplete, conclusion=incomplete, row_pass=false and first=null. Capture-unavailable returns have cleanup UNCHECKED and omitted first; an exception returns no values.

Twelve additional contrasts in order:
1. stopped absent send -> stopped-no-send; cleanup FAIL, withheld.
2. attested absent send -> offer-no-send (TypeError), no result.
3. stopped changed completed process -> stopped-process; cleanup FAIL, withheld.
4. stopped live line without final LF, rebound coherently -> live-framing; cleanup FAIL, withheld, child reason 'live edition keys'.
5. stopped absent failure list -> launcher-failure (ValueError), no result.
6. stopped wrong advertised offered-wire binding -> offered-wire (ValueError), no result.
7. before-decode, independently selected by empty stdout and exact eligible diagnostic, no sender and no loaded/completed copy -> before-clean; cleanup PASS, withheld, child reason 'before-decode'.
8. attested exact send with final missing -> offer-final-missing (KeyError), no result.
9. stopped exact send with final missing -> stopped-clean; cleanup PASS, withheld.
10. no child -> unavailable-child; cleanup UNCHECKED, no row or first difference and no withholding overlay.
11. stopped missing bound expectation -> unavailable-plan; cleanup UNCHECKED, no row or first difference and no withholding overlay.
12. stopped nonfinal stdout capture -> capture-stream-final (ValueError), no result.

Source-shaped producer expectations: ATTESTED needs successful join and exact count, EOF flag, digest and later checks, whereas the snapshot is later; no stock writer can produce these deliberately isolated false count or digest bindings from this fixed wire. A missing send bundle is possible before a sender exists but is not evidence for a decoded offer. A1's stopped predicate reading fewer marker fields is not a claim about the set of feasible native schedules, unlisted APIs, or torn reads. Exact binding with marker false is a comparer separation; explain the independent meanings and do not infer a transport contract change.
