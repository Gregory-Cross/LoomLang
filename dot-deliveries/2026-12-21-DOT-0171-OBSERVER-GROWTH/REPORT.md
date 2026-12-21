# SEALED · Card 0171: the same returned value has two different size laws

**INFERENCE (bounded author evidence).** All 198 finite cases had exact agreement between the source-ordered model and independent counts. The probe repeats a header for **each occurrence**; the driver graph writes each **distinct value** once but still writes each ordered field reference. For width 4, depth 32 and input 1234567890, the exact model gives 33 graph nodes, 128 references and **1,884 graph bytes**. The final probe value alone would have **239,807,672,958,224,171,006 bytes** if written out. That last number is arithmetic only; no such text was generated. All 42 small byte checks and all six altered-rule controls passed. No compiler or host-capacity claim.

## Sources and experimental premise

**SOURCE.** The eight public files listed and verified in [INPUT_BINDINGS.json](INPUT_BINDINGS.json) are at LoomLang commit `0f6015e48b41d4b4fd397a8b2576f6c147934bb1`. Read source and documentation only. These are the relevant pinned passages:

| Source | What it establishes for this reading |
|---|---|
| `compiler/EVALUATOR.md:9–13,17–28` and `compiler/src/eval.ml:39–87,94–100` | An admitted unary call obtains its argument once in the caller, then pays the call and enters its own body. Each tuple field is obtained in order, including each repeated local read. The constructor is passed the ordered fields after payment. Entry is paid, each body return has a meter event. |
| `compiler/src/meter.ml:32–45,64–81,88–104,121–148`; `compiler/VALUES.md:86–100` | Entry, call and variable rows each cost one. Return costs zero. Tuple A is the sum of parts, R is width plus one, T and W are zero; a natural part is exact bit length floored at one, and a tuple part is one. The full invoice is committed before the paid callback. The prices are provisional. |
| `compiler/src/value.ml:23–30,53–86,94–114`; `compiler/VALUES.md:11–15,26–40,55–70` | The local headers end in LF. Tuple fields retain position order. The fresh store starts with builtin none. Stored nodes are retained and looked up by content; candidate numbers do not prove equality. |
| `compiler/src/eval_probe.ml:33–48,63–85,125–136,138–158,176–189` | `value_text` visits all field occurrences left to right and omits the LF on each header. Frame mode logs paid balance, insertion delta and value text; the primitives lane adds a kind prefix. The log is reversed back into callback order; final detail is formatted separately. |
| `compiler/DRIVER.md:13,21,25,41–43`; `compiler/src/run_record.ml:30–36,121–125,127–184` | Graph IDs are decimal strings assigned in depth-first first-encounter order by value equality. Each node appears once, every field reference is emitted. The graph payload size excludes the surrounding report and LF. The renderer has an early node/reference lower-bound check and an exact emitted-byte ceiling. |

**INFERENCE (premise).** For each width `w in {2,3,4}` and depth `d in 0..32`, the first definition is `main` with body `x` nested under exactly `d` unary `dup` calls; the second is `def dup[t]=tuple[t,…,t]` with `w` slots. The fixture is ASCII with LF between definitions and a final LF, with no extra spaces inside the expressions. Select `main` and assume admission. Cross the source with natural inputs 0 and 1234567890. Use a fresh store, frame mode `normal`, preload `none`, no exceptions and enough fuel. The exact log metadata uses the budget chosen to equal that case's full cost. This is a budget for the model, not a new tariff. No real source file was submitted to either executable.

## Derivations

**INFERENCE (paid sequence and storage).** Let $V_0=n$ and $V_i=(V_{i-1},\ldots,V_{i-1})$ in $w$ written positions for $i>0$. The first two one-unit payments are entry and the sole read of main's argument. For each level $i=1,\ldots,d$, on unwinding the nested argument evaluations, there is one caller call payment, $w$ callee local-read payments, one tuple payment, then a free callee return. There is one free main return. Constructing $V_i$ consults the store once, after the payment; all its fields hold the same already obtained $V_{i-1}$, not $w$ evaluations of the argument. The repeated local reads **are** individually paid. $V_i$ differs from every earlier value because its nesting depth is $i$. Therefore every first construction inserts one new tuple and every field refers to the previous stored value. For the normal frame probe with no preload, Raw prepares the natural before the evaluator and Eval's preparation reuses that value; final inventory including unreachable builtin none is $d+2$. The primitives lane does not log its preentry natural; there are no natural-result writes in this panel. The graph includes only reachable content, with $d+1$ nodes and $wd$ references. It is not an interner inventory or a report of store-local identity.

**INFERENCE (invoice proof).** Put $p=\max(1,\operatorname{bitlength}(n))$. Here the parts are 1 and 31. Level 1 pays tuple invoice $(wp,w+1,0,0)$; each later tuple pays $(w,w+1,0,0)$. Thus the aggregate invoice vector for $d\ge1$ is $(w(p+d-1),(w+1)d,0,2+d(w+1))$, and for $d=0$ it is $(0,0,0,2)$. Write $P_i$ for the accumulated full debit just after the tuple at level $i$, with $P_0=2$. The first increment is $2w+2+wp$, later increments are $3w+2$; equivalently $P_i=2+i(3w+2)+w(p-1)$ for positive $i$. The total is $P_d$, while the W component alone is $2+d(w+1)$. The reached-event count is $3+d(w+3)$, including the free returns. Observer rendering adds no execution invoice. Neither this cost nor the rendered-byte count measures host work or physical construction.

**INFERENCE (expanded text proof).** Write $\ell$ for the number of decimal digits of $n$, including one for zero. Let $O_i$ count expanded root and descendants, and $L_i$ count final `value_text` bytes. Then
$$
O_0=1,\quad O_i=1+wO_{i-1};\qquad
L_0=1+\ell,\quad L_i=wL_{i-1}+w+2.
$$
The internal prefix `T<w>` is two ASCII bytes here, and plugging in $w$ child texts adds one separating comma per child. Each of the $w^i$ leaf occurrences contributes an `N` plus its decimal digits. There are $O_i-w^i$ internal header occurrences and $O_i-1$ commas. Hence an independent count is $2(O_i-w^i)+(1+\ell)w^i+(O_i-1)$, where $O_i=(w^{i+1}-1)/(w-1)$. The probe is **not** repeating the original evaluation: expansion happens when observing a shared value.

**INFERENCE (log versus answer).** Let $Q_d=\sum_{i=1}^d L_i$. The constructor log's value fragments alone total $Q_d$, while those fragments **plus** the separate final answer total $Q_d+L_d$. For $d>0$ the last tuple therefore contributes two independently rendered fragments. With $D(z)$ denoting decimal digit length, the full frame log field is $Q_d+(d-1)+\sum_{i=1}^d[D(P_i)+D(P_d-P_i)+4]$ bytes; 4 is one comma, two colons and the digit for insertion delta 1. The $d-1$ counts semicolons. The full primitives log field adds $2d$ bytes for its `t:` prefixes. At depth zero both log fields are the single byte `-`, while $Q_0=0$; the natural final detail is still present. These are log-field lengths, not the tabular row, status fields, release/start fields, stdout marker, or the surrounding probe stream.

**INFERENCE (graph proof).** With IDs `0..d`, the preorder root is ID 0 and the natural is ID $d$. For $0\le j<d$, tuple ID $j$ has exactly $w$ references to ID $j+1$. Source-derived byte counts are 21 for the opening object/array prefix, 2 for the closing suffix, $d$ node-separating commas, $39+D(d)+\ell$ for the natural record, and $35+D(j)+w(3+D(j+1))$ for a tuple record (object punctuation, quoted IDs, field commas, brackets). Adding gives
$$
G_d=63+\ell+d(36+3w)+(w+1)\sum_{j=1}^d D(j).
$$
For $d=0..32$, the digit sum is $d+\max(0,d-9)$. The ID at 10 adds one digit for its declaration and one byte per reference to it, first totaling $w+1$ extra bytes. The graph ceiling is on $G_d$, not $L_d$, nor the sum of the surrounding report bytes. No configured threshold was exercised. In this family $L_d$ grows exponentially and the compact count is linear in $d$ plus ID-digit growth (at growing $d$, on the order of $d\log(d+1)$ for fixed $w$).

## Executed checks and results

**SOURCE (new author evidence).** [GROWTH.json](GROWTH.json) contains 198 exact rows with invoices, lengths, counts, source and graph digests and model-control witnesses. [FIXTURES.json](FIXTURES.json) records every synthetic source and input. The source-ordered tree evaluator in [check_growth.py](check_growth.py) maintains a tiny interned graph and a payment trace; the independent formulas derive counts by level. At every depth the manual DFS graph writer equals an independent level-ordered JSON serialization byte for byte; expanded lengths compare a bottom-up per-node fold against sums over levels. For the 42 labels through $d=6$, left-to-right stack traversal byte-checks the final detail and each of 126 chronological log fragments against a separately expanded mathematical layer. Full bounded answer lengths agree with the logged-fragment equations. The independent artifact audit reconstructs all 198 source/row keys, tiny graph digests and 108 threshold outcomes from fixture data without importing the producer. Commands, exact Python version, actual UTC times, memory cap and results are in [RUN_LOG.txt](RUN_LOG.txt).

| Check | Result |
|---|---:|
| Exact source-ordered and formula cases; byte-identical compact graphs | 198 / 198 |
| In-model meter events in those cases, including free returns | 19,602 |
| Bounded final detail and chronological log-fragment byte comparisons | 42 final + 126 logged |
| Maximum reached expanded traversal / rendered sample | 5,461 occurrences / 124,308 bytes |
| Maximum compact graph | 33 nodes, 128 references, 1,884 bytes |
| Mutant comparisons | 1,188 (6 × 198), all six detectable |
| Reached caps, native executions and real capacity tests | 0 / 0 / 0 |

The bounds were 10,000 expanded occurrences per root, 200,000 bytes per rendered sample, 128 graph nodes and 1 GiB per serial Python check. Above depth 6 expanded text and log lengths are **computed but not rendered**; all compact graphs were rendered in the model.

**SOURCE (new author evidence).** The entries below are the first depths with **more** than 1,024 / 65,536 / 1,048,576 bytes, not equality and not operating limits. A dash means no crossing through depth 32. The full frame log, full primitives log and log-fragments-only first-crossing triples happen to agree here despite their unequal byte totals at every positive depth. All primary threshold predictions were confirmed.

| Width | Input | Final text | Log fragments + final text | Compact graph | Full log, either mode |
|---:|---:|---|---|---|---|
| 2 | 0 | 8 / 14 / 18 | 6 / 12 / 16 | 21 / — / — | 7 / 13 / 17 |
| 2 | 1234567890 | 7 / 13 / 17 | 5 / 11 / 15 | 21 / — / — | 6 / 12 / 16 |
| 3 | 0 | 5 / 9 / 12 | 5 / 8 / 11 | 19 / — / — | 5 / 9 / 11 |
| 3 | 1234567890 | 4 / 8 / 11 | 4 / 7 / 10 | 19 / — / — | 4 / 8 / 10 |
| 4 | 0 | 5 / 8 / 10 | 4 / 7 / 9 | 18 / — / — | 4 / 7 / 9 |
| 4 | 1234567890 | 4 / 7 / 9 | 3 / 6 / 8 | 18 / — / — | 3 / 6 / 8 |

**SOURCE (new author evidence).** A small exact witness is $(w,d,n)=(2,1,0)$. The final text is `T2,N0,N0` (8 bytes); the frame log is `10,0:1:T2,N0,N0`. Its graph is 109 bytes:

```json
{"root":"0","nodes":[{"id":"0","kind":"tuple","fields":["1","1"]},{"id":"1","kind":"natural","decimal":"0"}]}
```

In the frame answer, the final text and the log fragment each have their own occurrence. For $(2,2,0)$, the final text is 20 bytes and the log fragments total 28 (8 then 20), so the sum is 48 rather than 40. With $(4,4,0)$, the final text is 1,022 bytes and is still below the first threshold; adding log fragments gives 2,374, which already exceeds it. [WITNESSES.json](WITNESSES.json) gives five small exact byte pairs, answer/log fields and payment traces, plus the $d=9\to10$ graph boundary.

| Planted change | First ((w,d,n)) | Correct → altered observable | Different / 198 |
|---|---|---:|---:|
| Write a shared field just once in text | (2,1,0) | 8 → 5 final bytes | 192 |
| Serialize expanded nodes in graph | (2,1,0) | 2 → 3 graph nodes | 192 |
| Omit commas in text | (2,1,0) | 8 → 6 final bytes | 192 |
| Use one-digit IDs throughout | (2,10,0) | 517 → 514 graph bytes | 138 |
| Charge recomputing argument $w$ times | (2,1,0) | 10 → 11 used | 192 |
| Ignore log entries earlier than the last | (2,2,0) | 48 → 40 log-plus-final bytes | 186 |

**PROPOSED.** If this gets a later native review, keep a tiny shared-value witness, a depth-10 ID-width check and explicit separation of compact value bytes, final text, and the complete probe log. Prefer a compact content graph for an observer that needs predictable record size. Do not treat these counts as evidence of elapsed speed, physical allocation, capacity failure, release qualification, adopted prices, or a prescribed change to either observer.
