# Frozen predictions, card 0167

Frozen before writing or running either modeled comparator at 2026-12-21T23:39:30.776132233Z

**SOURCE:** `boundary_checks.py:20,90–97,140–164`, `protocol.json` and
`protocol_probe.ml:236–259` at the pinned public blobs. No repository module or
native program is loaded or executed.

**INFERENCE (pre-run):** The row transform selects five graph cases for A-T1,
one each for A-T3, A-T4, and A-T6, and two for tuple-payment; the other seven ROWS
values select no protocol objects. The ten cases match the dispatch exactly.
Retain two additional negative controls in the native source's own serialization
style, but model them only.

**INFERENCE (pre-run):** Manual tally, after adding two synthetic identifier
values, is 131 scalar leaves; 917 scalar substitution labels (36 unchanged);
152 object-member removals; five adjacent array swaps; and one reversal at each
of 31 objects with more than one key. Six generic controls per case plus one
alternative quotation and the two explicit controls give 1,168 altered labels,
plus ten baselines. Expect 77 accepted altered labels: 36 equal substitutions,
31 key permutations and ten internal spaces. Other decoded-equal cases can still
fail line, quote, exit, or stderr gates. Do not collapse labels with equal values
or bytes. Reverse one object at one path (not all key permutations). Try
substitutions in the requested order and traverse file/member/array order.

**INFERENCE (pre-run):** Use `b'{"case":...}\n'` compact UTF-8 with one real
trailing LF (no CR). Retain the prescribed quote bytes for at3's unchanged
rendered field. In the alternate spelling only change escaped U+FFFD to its
literal UTF-8 spelling, so it decodes to the same value but fails the raw
byte criterion. Predict plain Python equality misses the two supplied
bool/int category controls. Expect rejecting witnesses also for ignoring
object keys, array order, final LF, multiple LF, at3 exact spelling, exit,
or stderr. No duplicate-key, float, nonstandard numeric, imported-helper,
native process, actual report identity or driver behaviour is predicted.
