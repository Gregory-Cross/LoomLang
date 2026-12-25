# Reader B — simulated five-minute mathematician response

This is a fictional first-person response constructed solely from the supplied public case summary. It is not an interview with, or an imitation of, any named researcher.

## Response to the letter

In that example we were trying to determine how far the positive integers could be coloured with two colours without producing a monochromatic Pythagorean triple. We had a witness colouring through 7824, and the computation said the problem was unsatisfiable at 7825. Establishing these two statements required different things: the first had a colouring to inspect; the second needed evidence that there was no possible colouring.

The mathematical translation mattered. We used a Boolean variable for each integer and clauses for the forbidden triples. A correct proof about the Boolean formula establishes the arithmetic claim only if that translation is right. For the unsatisfiable instance there was a DRAT proof, which was checked. The summary reports approximately 35,000 CPU hours of solving and 16,000 CPU hours of verification, and about 200 TB of proof data. A solver's assertion of unsatisfiability on its own would not have been enough.

Assuming that correspondence and proof check, the two endpoints justify the exact threshold: a colouring exists through 7824 but not through 7825. Any colouring of a longer initial interval would restrict to a colouring of the shorter interval, so there is no need to compute every longer interval.

What I cannot reconstruct from the available account is how much of our own time went into checking these things, which decisions came before or after the computation, what extra checks we attempted, or whether any evidence had to be repaired before we trusted it.

## Reading notes (not part of the roleplayed answer)

**Established from CASE.md:** one Boolean per integer, clauses for triples; a witness through 7824; checked DRAT proof for unsatisfiability at 7825; reported machine costs and proof size. Cube-and-conquer, symmetry, blocked-clause elimination and look-ahead were part of tractability efforts, but their chronological relationship to deciding what claim was justified is not given.

**Inference:** the restriction argument for all larger prefixes and the need for the encoding to faithfully represent the arithmetic question. These follow from the mathematical setup, rather than from a recorded researcher recollection.

**Unknown / plausible imagined experience:** one might have independently checked clause generation, the reduction's soundness or the witness before accepting the result, but the summary does not say who did this, in what order, how long it took, what discrepancies were found or how much repeated work it required. I have not asserted that these steps happened. Machine verification time cannot stand in for human active time.

**Is the letter leading?** Not strongly. It does not name a tool, propose a problem, or suggest a particular kind of friction. It does assume a fairly clean sequence, from computational answer to mathematical claim. In this example the distinction is meaningful, but trustworthy encoding and proof-producing design may already have been central long before any answer emerged.

**What does the question miss?** It is unlikely on its own to expose the effort spent selecting the Boolean representation, arranging the search so a checkable proof could be produced, or designing verification before the computation. It also does not explicitly elicit false starts, human hours, the most expensive conceptual step, or which work existing tools already handled well. A respondent could give an entirely true procedural summary without revealing the otherwise hidden cost of mathematical correspondence or the actual bottleneck. The single question is suitable for collecting a recollection; it is weaker as a way of measuring where a research tool would help.
