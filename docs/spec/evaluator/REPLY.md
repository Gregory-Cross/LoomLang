# Reply: check, refusal, retry and waiting

**Words.** A *request* and the *asked state* are as in [ASK.md](ASK.md). An *offer* is one reply the host presents for a request: a port tag and an ordered list of field references. An *attempt* is one offer checked while the request is asked; attempts of one request carry ordinals 1, 2, … in offer order. To *check* an offer is to decide, without changing the run, whether it is an admissible reply. To *commit* a reply is the atomic step that transfers its values and resumes the run ([RESUME.md](RESUME.md)). The *held account* H is the set of names the run has and has not consumed (S13). A *comparison* relates a compiled run to the reference run on one input and concludes agreement, established mismatch or incomplete (S23). Labels: SOURCE, INFERENCE, PROPOSED.

Use the abstract output port and saved formed continuation of [ASK.md](ASK.md). Per-request ordinals count checked offers.

Local labels S followed by digits identify governing clauses.

## Governing text

**SOURCE.** "Check. Checking $w$ transfers no ownership of what it carries. Until $w$ is committed its use-once values remain the host's and are not added to $H$." (S14, decided). "Refusal. A $w$ that fails admission cannot resume the run. The run remains $\mathsf{asked}(\mathit{rq}, E)$, same request and continuation; the refused attempt is recorded; the host may answer again or end the run. Refusal neither consumes nor drops the values. It adds no outcome to §8.8 and no Loom-observed failure." (S15, decided). "A host reply is admitted as §7.2 and §7.5 admit any value, before the run resumes, and one request takes one admitted reply." (S12, decided). "Refusing a host reply leaves the already asked run as §8.9 says." (S11). "The one output sends bytes and receives an empty `done` reply per invocation. A bad reply is refused and may be retried, an unanswered request waits" (S36, decided). "Slice 1: a request the host never answers remains recorded as $\mathsf{asked}(\mathit{rq}, E)$, waiting; for comparison it shows neither agreement nor disagreement, and never erases a mismatch already seen." (S25, decided). "A mismatch is established when no continuation of the cut run could remove it: a request in the compared prefix that differs in order, in operation or in an observed argument" (S22, decided). "Unlimited uncharged retry records do not meet the hypotheses." (S35, proposed). Open: "the exact request and reply records … reply provenance" (S18).

## Rule

**Rule Y1 · Offers.** Take offers in schedule order while their addressed request is asked. Use the schedule’s address as the local association with that request. This abstract premise supplies no authenticated host completion. An offer becomes an attempt only on delivery for checking.

**Rule Y2 · Check.** Each request has a separately supplied finite allowance L for delivered checks. Each check consumes one unit of L, including a refusal. When L is exhausted keep subsequent offers undelivered in the runner diagnostic. They have no ordinal, verdict or W/C debit. If the request is still outstanding it stays asked with the same E and holdings. While an allowance unit is available, inspect only the tag and field count. Accept exactly done with zero fields (S02, S36). The check consumes no W or C and transfers no value to the run (S14). If a start omits L, report the branches indexed by L. Schedule length supplies no allowance by itself.

**Rule Y3 · Refusal.** Record ⟨request id, ordinal, port, ordered uninspected field references, reason⟩. Use port for another tag and fields for a done carrying fields. The run stays asked with the same E, W/C and name account. The refusal creates no activation, transfer or Loom failure. A retry needs another attempt unit.

**Rule Y4 · Accepted.** An admissible attempt is accepted and goes to preparation and commitment ([RESUME.md](RESUME.md)). It becomes the request’s one admitted reply only at commitment (S17, S12). Ownership stays with the host until that commitment (S14, S16).

**Rule Y5 · Waiting.** An outstanding request with no accepted offer stays asked with the same E when offers end or the check allowance runs out. Recorded refusals remain, and each live name is held (asked) by its current holder. Waiting adds no debit. An accepted offer whose preparation cannot be paid is governed by R4 in [RESUME.md](RESUME.md).

**Rule Y6 · After commitment.** Closing the request ends its attempt list (S12). Keep later traffic for that address undelivered in the runner diagnostic. It consumes no check unit and supplies neither a run attempt nor another reply.

**Rule Y7 · Comparison at a wait.** Compare the recorded request prefix with a paired observation by S20: same requests, in order, with equal observed arguments. A differing observed argument in the compared prefix is an established mismatch (S22). Otherwise a waiting run is *incomplete (host wait)* (S24). Waiting never withdraws an established mismatch (S25).

## Observers

**PROPOSED.**

- *Reply attempts* record per request the ordinal, port, fields and verdict. Mark an accepted attempt committed only at the funded resumption Commit. If preparation is known to be unpaid, record that it did not commit. [RESUME.md](RESUME.md) gives the boundary of that judgment.
- *Comparison*: the compared prefix length, the first difference by request position, field and argument position, and the conclusion.
- The request prefix and account are as in [ASK.md](ASK.md).
