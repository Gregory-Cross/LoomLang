# Second-frozen independent retest — previous findings closed; RETURN one remaining terminal contradiction

SOURCE: SECOND.sha256 exact script db5281b5ae752e536f8b185dbdc7ca1f664a8ec1ffd4aaa8fb786ab58ed602b3 and page 6d937590c437b143de293d9d031294523e0f5abbb66b1c053efaf9d9d6acf864. Copied these only, no author test read. Bound E3 start `reference/ocaml/a3b-program-starts.json` first E3/Bare-unmatched reused, not a claim about its actual evaluator output. Independently constructed minimally full-shaped synthetic private-event terminal, matching context and all labels, and projection types. Same shared lock, Linux 1GiB limit, outer 30-second timeout. Fifteen tests completed. No Windows execution or proof.

| Test | Actual sheet ending | Check exit | Disposition |
|---|---|---:|---|
| Synthetic full-shaped healthy terminal | result | 0 | accepts positive control |
| Unpaid WorkCheck stop then result | incomplete | 3 | F1 CLOSED, result conflicts with earlier ending |
| Unpaid stop, later commit then result | incomplete | 3 | F1 CLOSED, event after stop/unmatched |
| Missing private-event terminal | incomplete | 3 | F1 CLOSED, applicable event terminal |
| No last projection | incomplete | 3 | preserved |
| Wrong label | incomplete | 3 | preserved |
| Duplicate key | incomplete | 3 | preserved |
| Missing final LF | incomplete | 3 | preserved |
| CRLF | incomplete | 3 | preserved |
| Recognized diagnostic exit2, empty stdout | document-refusal | 2 | preserved, diagnostic shape only |
| SIGTERM | incomplete | 3 | signed exit−15 preserved |
| Fatal stderr, exit0 and result | incomplete | 3 | earlier diagnostic concern resolved |
| Descendant inherits pipes | incomplete | 3 | F2 CLOSED for this Linux test: timeout .2s, whole run+check .294s, timed_out=true; direct parent exit0 |
| **Paid Commit plus sibling work-axis stop; public cut** | **cut** | **0** | **RETURN, contradictory terminal accepted** |
| Two events with ordinal 1, prefix reset to 0 | result | 0 | structural prefix continuity not checked |

## New F1a: cut wrongly accepted on the same paid Commit
Reproduction: create synthetically canonical entry private-event with phase=Commit, committed_prefix_before=0 and after=1, correctly matching definition/site/visit and commit ordinal1/activation1; include sibling terminal.stop={axis:work}. Then public projection stop={axis:work}, no result or failure. Run writes a sheet `ending=cut`, and check exit0. On this no-interruption bound start, a work exhaustion at that event cannot publish Commit. SOURCE: frozen E3/EDITION.md SHA-256 08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc, lines 142–144, states that sibling stop beside a Commit is the scheduled after-commit interruption, with cause and scheduled_stage=after_commit; unpaid allowance refusal does not commit. This is an impossible observed ending shape, not a claim about arithmetic meaning. Cheap correction: whenever terminal has both commit/stop, require stop with cause, after='commit', scheduled_stage='after_commit', no axis, and match scheduled start. Any axis stop must lack commit and use matching unpaid refusal phase. Test the contradictory paid-cut case against ordinary cut and scheduled after-Commit controls.

## Prefix continuity (additional NIT / structural hardening)
Synthetic entry commit ordinal1, then local commit ordinal1 with prefix_before=0 and after=1 again, then result. Both individual event envelopes conform to new checks and check exits0, but committed_prefix describes the preceding global prefix; two paid events can't both be first. SOURCE E3/EDITION.md line144: committed_prefix counts committed events through boundary. Require initial prefix 0 and each next before equal previous after, including structural prefix fields where applicable. It is not a claim of full event replay or semantic completeness; explicitly disclaimed by page. This is a cheap structural consistency check aligned with the new terminal check.

**Verdict:** old exact F1/F2 tests closed; retain RETURN on new paid-cut edge until repaired, or explicitly narrow the inspected structural contract. F2 only Linux checked, not a claim of Windows subprocess tree containment or malicious same-user isolation. No raw event rows in this review. Reader verified only frozen candidate and bound source/start, did not modify them.
