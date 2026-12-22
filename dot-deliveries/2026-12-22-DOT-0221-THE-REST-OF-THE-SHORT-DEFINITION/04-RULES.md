# Stage 4 — first complete head and failure

New: failure terminal with nearest incoming call, ordered vector and empty held.
SOURCE E3 15,41–43,65,69,93–98,106,116,126; MATCH 3,9–19,36,42–44;
UNMATCHED 3–19. On paid call create fresh activation; try heads in written
order, each parameter left-to-right, nested constructor from outer to inner.
Variables bind existing refs; no-subpattern constructor matches only the
empty payload. Compare kind and resolved tag first. Mismatch discards all
tentative bindings, records first failing position and read path. First whole
match installs substitution and body sees no parameter binding. No match
reports nearest definition and incoming call with complete ordered values
(including duplicates), zero extra price. Refused written call records
selection unreached after work refusal; host stop at an event has no matcher.
Failure propagates unchanged, skipping parent quote and later children.
Earlier change: result carries failure as well as cut and returned; caller
retains argument vector even if body fails. On normal return the call site's
paid producer, not last callee event, remains origin. Coverage metadata:
any all-variable head -> all-variable-head; otherwise unestablished.
No coverage assertion for picked finite cases. Pre-entry counts head faults
even in unreachable definitions.
CHOSEN: no separate fee for matcher; metadata records possible unmatched
failure when coverage unestablished, not proof an actual call fails.
A failed second pattern after a successful first variable must discard it
before the next rule; an affordable call with no match pays (1,0).
