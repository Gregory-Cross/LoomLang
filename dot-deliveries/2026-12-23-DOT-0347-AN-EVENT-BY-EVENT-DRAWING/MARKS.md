# Record-to-mark table
SOURCE: E3-e and E3-c; exact legacy specimens from 0337 OUTPUT_BINDINGS. INFERENCE: chart layout is a deterministic projection, not an independent run certificate.

| Mark | Exactly which fields | What it does not assert |
|---|---|---|
| Header | batch/start/observer of line 1; edition/provenance caller declarations | edition authenticity (untagged legacy ambiguous) |
| initial W,C | first private-event.initial, cross-check context.grant when present | money, physical memory |
| final W,C | last private-event.settled or private-structure.available | sampled availability on another line |
| W/C lane step | consecutive private-event.settled or private-structure.available, indexed by physical JSONL line | elapsed time, transient holds |
| long scatter point | last balance in exact contiguous bin | no fabricated line/interpolation between endpoints |
| bin range | first/last physical line numbers, count; counts of per-line marks | events absent from source |
| value k formed | Commit fragment.publication.reference=[formed,k], with formation header/digits, next positive k; prefix sequence checked | allocation, freeing, every computation is fresh |
| alias reference | direct formed name without formation header/digits must exist already; no separate formation mark | a new name or new live object |
| call caller→callee | event=call, row.activation and committed publication.activation (when present) | native stack depth; jump vs ordinary call not inferred |
| entry activation | event=entry committed publication.activation | a call stack |
| rule selection | private-structure.transition=rule-selection; rejected[].rule, selection, selected.rule; activation/callee_activation | head tests not explicitly present, discarded substitutions as successful values |
| stop | terminal.stop axis/cause, requested and deficits | returned value, unwritten work |
| end | public-projection.projection result, stop, or failure | semantic correctness |
| selected sample | final projection's selected_debit, available, verified against selected Commit or no selected Commit final | final balance if selection earlier |

PROPOSED: leave out temporary holds, pointer/heap lifetime, physical bytes, reconstructed stack depth, unrecorded rule trials. Historical E3 names advance on committed misses; this supported fresh-name subset rejects interning markers instead of pretending to translate hits. Call nesting is represented only by the recorded activation arrows; it is not a completed nested runtime call graph. Long bin annotations summarize counts; exact detail in title or original rows. In a standalone printed SVG, longer annotations can be clipped; hover or consult lines.
