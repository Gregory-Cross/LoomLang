# DOT-0134 handoff

PASS for the fixed serial author models and byte readback. Review [REPORT.md](REPORT.md) first; [TUPLES.json](TUPLES.json) has all 156 exact quotes and 468 fresh-meters comparisons, with full failed records and callback snapshots. [PREDICTIONS.json](PREDICTIONS.json) predates the fold check.

Lessons: Count ordered positions, not distinct nodes or nested leaves. The minimum-size natural zero, the empty tuple's one-unit header, and opaque nonnatural positions are separate premises. The corpus has no equal-total pair with different components, so check the component values explicitly.

New ideas: A future separate control could hold the total at 63 while varying the components by using [H] and 31 one-part positions. This is a prediction for a larger domain, not a result of this census.

Independent review: NOT RUN; no contact or routing made. A separate reviewer can derive the field-count/H-count histogram from the fixture alone and compare each serialized record, including repeated D. No repository execution, production validation, installation or acceptance was attempted.
