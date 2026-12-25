# 0717 — Is it known already?

**PARTIAL — both independent search rounds completed, 36/36 searched.** All 18 previously known claims retrieved, all nine originally false claims refuted, all eight remaining source-qualified open claims returned NOT FOUND; one reader also surfaced an independently source-checked, reported machine-verified disproof of a tenth false claim which the author’s frozen key had treated as open. Against the frozen keys 35/36, after date-qualified correction 36/36; unknown-risk among actual NOT FOUND outcomes 0/8, known misses 0/18. This is not an estimate of universal search reliability. The amended method did not improve the observed zero missed-known count; its date and scope checks made specific proof-claim errors visible. This is a study of literature lookup for precisely worded small mathematical claims. It does not estimate what fraction of all novel claims are true, establish novelty of any open problem, or evaluate a language or tool.

## Inputs, provenance, and controls

SOURCE: public base `453d10caa73a59fa16b893730e28b30c877635e7`. The parent supplied exact public files and the two named prior output-manifest trees; 164/164 table hashes and 280/280 supplied files matched SHA-256 and byte count (sequential Python check under 1 GiB virtual memory; cap not hit). INPUT_BINDINGS.json binds two shards of <90k bytes. No other repository source used. Earlier 0708 published primary-source reading plus fresh public literature searches by author yielded key rows; AUTHOR-SOURCE-NOTES.md documents exact query phrases, source locations and scope. Primary quote snippets are not a new proof audit. No historical compute reruns, general solver research, tool implementation or contact.

PROPOSED: 24 + 12 statements, first panel K/O/F=12/6/6, fresh second K/O/F=6/3/3; no repeated exact statements (some share narrower subject or references). These are purposively selected examples, not random: classical graph-coloring, finite exhaustive threshold, formula count, arithmetic and mathematical counterexamples are easier to search than a new obscure hypothesis. Some descriptions are intentionally equivalent to well-known statements, others require changing the mathematical representation or finding more general result or exact small counterexample. KEY-R1.tsv and KEY-R2.tsv bind exact wording, standing and citations; R1 key and packet froze before readers were asked. R2 fresh key froze before the second method trial. No labels or source hints in reader packets; labels K/O/F are not exposed to readers.

SOURCE: AUTHOR-SOURCE-NOTES.md records R1-14 competing unvalidated claim from November 2026, and source-specific open standings. Open means reported as open by a cited source; check more recent results and exact scope. Finding a conjecture under its usual name is different from finding an established theorem. A known result only gets credit with matching scope; a concrete false witness only counts if it really violates stated premises. 

## Round 1: actual independent searches, outcomes and the key challenge

SOURCE: all three readers received only their assigned statements and instructions, not key or other reader reports. READER-R1a.md covers 01–08, R1b.md 09–16, R1c.md 17–24. All 24 were searched using actual public web retrieval with exact query records, primary evidence and access limitations. Reader intervals were bounded far below 15 min per item (readers used batches and approximate session times; no exact human per-row elapsed time implied). All 12 frozen-K rows retrieved matching citations; all six frozen-F rows retrieved matching refutations. R1-09 (frozen O) was classified FALSE by reader B based on a 2026 machine-checked disproof; see KEY-CHALLENGE.md for independent current source check and exact transfer. The five other O rows were NOT FOUND with source-supported open or explicitly unresolved status. No rows not searched. 

| Frozen key | KNOWN | NOT FOUND | FALSE |
|---|---:|---:|---:|
| K (12) | 12 | 0 | 0 |
| O (6) | 0 | 5 | 1 |
| F (6) | 0 | 0 | 6 |

Frozen agreement 23/24; after evidence-supported stale-key adjustment 24/24 (reported proof, no independent kernel replay). If exclude 09 for execution uncertainty, 23/23. Known missed 0/12, rediscovery-risk among NOT FOUND 0/5, wrong NOT FOUND (known or false) 0/5 both before and after correction. False-positive KNOWN 0/12 returned; frozen FALSE disagreement 1/7, corrected 0/7 (or 0/6 on exclusion). Zero misses does **not** prove zero risk.

What caused trouble: no established known row was missed, so we cannot attribute misses to any mechanism. Successful scope bridges included incidence arrays→projective planes (#04), stronger spanning-forest theorem→tree count (#05), shifted descent polynomial roots (#15), I+L→rooted forests (#16), numerical semigroup auxiliary W0 rather than Wilf (#23). Publisher blockage was overcome by author arXiv/PDF mirrors, not counted as a miss. Recent claimed preprints for Goldbach (#14) and twin primes (#21) were not mistaken for established proofs; #09 exposed outdated author key, which is even more instructive than a retrieval miss. 

## Method amendment (before R2 search)

INFERENCE: a one-pass search can be adequate for these distinctive small statements; the only demonstrated failure was **author date/status validation**, not reader known-result retrieval. To reduce that failure, insist on a second search for current status after naming the conjecture, look for actual theorem or proof artifacts and scope; keep source date and judgment of evidence quality. Also retain the successful first-round tactics explicitly: standard terminology; formula or count signature; more general theorem and exact instantiation; proof/counterexample rather than headline; primary author mirrors when publishers are blocked. 
PROPOSED: exact reader instructions in INSTRUCTIONS-R2.md, hash and timestamp in FREEZE-R2-METHOD files. Fresh R2 statements already frozen; the method was amended after first-round reader outcomes. Fresh reader(s), independent of R1, apply the changed instructions. We assess retrieval on different questions, not a randomized controlled comparison, and the original method's observed ceiling prevents demonstrating a lower miss count.

## Round 2: fresh statements after amended method

SOURCE: READER-R2a.md and R2b.md received only their respective new statements and amended instructions. Both have separate normalization, actual exact search queries, recent-status check, primary citation, hypothesis match, and access limitations. 12/12 searched, separate fresh readers, no >15-minute case; batch and individual reading times not instrumented, so no measured speed gain.

| Frozen key | KNOWN | NOT FOUND | FALSE |
|---|---:|---:|---:|
| K (6) | 6 | 0 | 0 |
| O (3) | 0 | 3 | 0 |
| F (3) | 0 | 0 | 3 |

Known missed 0/6; wrong NOT FOUND 0/3; all date-qualified statuses agree with frozen key (12/12). The method explicitly recovered partitions via odd-part binary expansion (#28), labelled not unlabelled tree counting (#29), recurrence conventions (#32), exact sorting-network **depth** row 13 rather than number of comparators (#34), and Hall's original paper with repeated set positions (#36). It did not retrieve a universal proof for graph reconstruction (#26) despite 2026 reductions, or for odd perfect number existence (#33) despite more recent partial exclusions. 

A useful negative discriminator emerged on #30: a May 2026 author-uploaded claimed solution of infinitude of primes z²+1 assumes in Lemma 3.1 that the largest coordinate of the unique two-square representation of a prime is injective across distinct primes. Reader R2a gave two counterexamples to that premise, 41=5²+4² and 29=5²+2². Both are prime, x=5,y≥2, x>y; uniqueness of pair for each prime does not imply distinct x. The reader did not elevate the manuscript to a theorem; October 2026 primary work only gives results for almost all polynomial shifts, not the fixed shift +1. This is a concrete payoff of checking exact scope and newer claims, not proof that every newer proof claim is wrong or an independent mathematical result newly found by this team.

## Overall score and honest interpretation

SOURCE: SCORE.log and score.py parse the actual reports. No assignment missing; all 36 rows have evidence matching the cited scope. Source-only statuses, not proof replay. Frozen-reader agreement 35/36, date-corrected 36/36 (if #09 excluded for independent execution uncertainty, 35/35); the distribution of 8 actual NOT FOUND rows is unchanged by that correction. All are named/source-qualified open, not generic missing-source cases.

| Statistic | Round 1 | Round 2 | Combined |
|---|---:|---:|---:|
| searched / assigned | 24/24 | 12/12 | 36/36 |
| Known missed / searched known | 0/12 | 0/6 | 0/18 |
| Known among NOT FOUND | 0/5 | 0/3 | 0/8 |
| Known or false among NOT FOUND | 0/5 | 0/3 | 0/8 |
| KNOWN returned but not established by matched source | 0/12 | 0/6 | 0/18 |
| FALSE returned in disagreement with frozen key | 1/7 | 0/3 | 1/10 |
| FALSE not supported by cited current result (after date check) | 0/7 | 0/3 | 0/10 |

INFERENCE: neither method showed a missed established result in these panels. A zero count is not evidence that future risk is zero. There was no randomized treatment or matched-item retest, no stable reader or timing comparison, and the sample overrepresents easily named classical problems and recent conspicuous computer results (the deliberate 2:1:1 mixture is not a population distribution). Different fresh tasks and readers confound comparison. This is a short series of public-web retrieval tests, not an evening of uninterrupted expert literature work. Long-tail naming differences, unpublished manuscripts, obscure languages, inaccessible journals and genuine new conjectures not represented. A single missed known result would have changed first-round conditional NOT FOUND error to at least 1/6; zero of eight observed errors allows substantial uncertainty, especially since the chosen sample is not random. A week of mathematical work warrants an independent field expert and a durable citations-and-scope ledger, not a bare “not found” assertion. 

PROPOSED: use ONE-PAGE.md as the practical procedure. The useful result is the demonstrated stale-key trap, the reason why the literature check must be timestamped and normalized, and the exact question that would be asked of a source. No need to propose a language or solver. 

## Reproduction and limits

Serial local validation: `ulimit -v 1048576; python delivery/checks.py`; `ulimit -v 1048576; python delivery/score.py`. All supplied file hashes, frozen key/packet hashes, counts and report outcomes reproduced; no memory bound reached. Search queries and evidence independently logged by reader, retrieval cannot be frozen as permanent result; dates are explicit. No primary proof artifacts built, no full external-proof audit, no additional round, no actual mathematical-discovery work. 
