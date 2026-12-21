# Handoff · 0122 unary resume (author evidence)

Read REPORT.md first, then take the exact bytes in fixtures/A.loom and fixtures/B.loom. RESUME.json includes both full ordered ledgers, continuation annotations, every finite-budget prefix/stop, callback snapshots, and the smallest witnesses of 13 synthetic mutations. PREDICTIONS.json is the pre-check desk ledger. INPUT_BINDINGS.json binds all and only the allowed public inputs. OUTPUT_BINDINGS.json binds the rest of this delivery. No native execution or implementation change.

For review without author scripts, substitute A and B separately, recalculate the B provisional prices, and compare A15/A17/A40/A41 and B11/B19/B25/B26. Distinguish B's outer pending call frame from main's saved tuple frame. If reviewing public observability, do not infer runtime interning deltas or paid event locations from normalized tuple logging.

Lessons: Callee return stores a location, not a caller argument; the waiting tuple frame restores caller state. Canonical reuse does not erase per-occurrence payment or the post-payment callback. Zero balance permits a free return.
New ideas: If evidence later requires counting covered returns or naming paid callback locations, add a distinct source-site-tied internal witness rather than treating the ordinary structural probe as a full trace. Proposal only.
