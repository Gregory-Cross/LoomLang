# SEALED — three limits, three different kinds of observation

**INFERENCE (bounded author desk evidence).** Two derivations agree on all **1,024 labelled cells** and **2,304 forward adjacent edges**. A short source allowance reports no complete source identity and prevents a meter attempt. Short fuel preserves the paid prefix and prevents graph rendering. A short graph allowance is different: it reports that evaluation returned, preserves its full payment, and publishes no value. The 16 exact synthetic subjects used no native compiler execution, filesystem fault injection, or deployment qualification.

## Source and scope

**SOURCE.** [The pin](https://github.com/Gregory-Cross/LoomLang/tree/554bea9417426cbcedfb2d0117e2b274058d5a66) and the ten public byte bindings are in `INPUT_BINDINGS.json`.

| Observation | Pinned basis |
|---|---|
| Valid flags are read before source work; limits and budget are separate input fields. | `compiler/src/driver.ml:11–47` |
| Binary source read stops on the first disallowed byte; source byte count is recorded only at EOF and SHA-256 follows. Equal length is admitted into decoding. | `driver.ml:51–83,119–128`; `compiler/src/reader.ml:46–49,276–288`; `compiler/DRIVER.md:17–19` |
| Declaration, local slot and tuple layout: the spans start at tokens; selected `main` resolves to the sole definition (index 0). | `reader.ml:145–181,194–270`; `compiler/src/checker.ml:161–168,175–211,224–244` |
| Entry is marked before entry payment; tuple fields are obtained in written order before the tuple charge; return costs zero. The source expression's start supplies the byte coordinate. | `compiler/src/eval.ml:23–32,39–82,94–100`; `compiler/EVALUATOR.md:13–28` |
| Pay only if the balance covers the whole invoice; a rejected charge preserves the balance. Count every obtained tuple field, even equal ones; arithmetic is unused. | `compiler/src/meter.ml:32–44,64–81,88–104,117–148`; `compiler/METER.md:7–29` |
| Return goes to graph rendering; only a complete graph publishes. Value-limit reports a tool error with evaluation_status returned. Report fields use the retained state. | `driver.ml:130–147`; `compiler/src/run_record.ml:38–75,90–125,136–185`; `DRIVER.md:35–43` |
| Structural equality, not allocation order or a hash match alone, licenses sharing. | `compiler/src/value.ml:58–86,88–114`; `run_record.ml:129–159` |

**INFERENCE.** All declarations are ASCII, finish with one LF, use a valid invocation and the sole declaration as entry, and reach no reader/checker refusal under an adequate source ceiling. Names, account budget, and raw limits from valid invocation are available even before a paid run; source identity fields are not. We assume ordinary successful reporting and file operations, no host fault, and host limits large enough for these tiny exact ceilings. The source digest hashes only these generated fixture bytes. No hash failure, report-envelope cap, refusal recovery, host capacity, settled tariff, or installed-tool behavior is tested.

## Threshold derivation

**INFERENCE.** The source prefix `def main[x]=` is 12 bytes and the LF is one. Write `w=max(1,bit_width(n))` and `d=decimal width(n)`. Entry and each variable/literal pay one; return pays zero. A tuple of size `k` pays the sum of the part sizes plus `k+1`. A natural part is `w`, a tuple part is one, and literal zero contributes one. For example the nested expression charges entry 1, each of two operand sequences `1+(w+2)`, literal 1, then root `(1+1+1)+4=7` and free return: `15+2w`. The exact event sites are:

| Body | Positive sites after the external entry (path @ byte) |
|---|---|
| `x` | variable [] @ 12 |
| `tuple[]` | tuple [] @ 12 |
| `tuple[x,x]` | variable [0] @ 18; variable [1] @ 20; tuple [] @ 12 |
| `tuple[tuple[x],tuple[x],0]` | variable [0,0] @ 24; tuple [0] @ 18; variable [1,0] @ 33; tuple [1] @ 27; literal [2] @ 36; tuple [] @ 12 |

The entry site has definition `"0"` but no path or offset; the covered return is at root [] @ 12. The paid prefix stops before the first unaffordable invoice. Entry at budget zero therefore has started=true, used=0, remaining=0, at definition 0 only, invoice (A,R,T,W)=(0,0,0,1), and failed debit zero. A source failure has started=false, used=0, remaining equal to the specified budget, null location and invoice, and source limit plus its first disallowed count.

**INFERENCE.** The graph envelope costs 23 bytes. Here IDs are one digit; a natural node costs `40+d`, and a tuple node with `k` fields costs `37+3k+max(k−1,0)`. Add one comma between node objects. Depth-first preorder puts the root at 0. The pair's two field references both name natural node 1. In the nested case the root references [1,1,2] for input zero or [1,1,3] otherwise. Node 1 is the singleton with field [2]; node 2 is the input natural. Literal zero is node 2 if input is zero, else the fourth node. The five field **occurrences** in the source result are not five serialized edges: the shared singleton emits its one edge once, leaving four graph references. This wording corrects the frozen prediction's phrase “graph keeps five field positions”; the frozen length formula and all predicted numerical thresholds were correct. Unreachable interned values and the builtin none node are not emitted. Neither the input decimal text nor the enclosing report contributes to the graph byte count outside the graph's own natural nodes.

| Body | S (bytes) | F (fuel formula) | F at n=0,9,10,10⁹ | V (graph length formula) | V at n=0,9,10,10⁹ |
|---|---:|---:|---|---:|---|
| `x` | 14 | 2 | 2, 2, 2, 2 | 63+d | 64, 64, 65, 73 |
| `tuple[]` | 20 | 2 | 2, 2, 2, 2 | 60 | 60, 60, 60, 60 |
| `tuple[x,x]` | 23 | 6+2w | 8, 14, 14, 66 | 108+d | 109, 109, 110, 118 |
| `tuple[tuple[x],tuple[x],0]` | 39 | 15+2w | 17, 23, 23, 75 | 153+d+42[n≠0] | 154, 196, 197, 205 |

**INFERENCE.** The graph prepass counts unique nodes and all references emitted per such node: at most eight counts here, well below `V`. A zero graph allowance fails there; `V−1` fails during emission. Both branches have the same public graph-limit result. At `V` the precise payload fits, regardless of the enclosing report length; at `F` the final positive event can commit and the free return completes, regardless of the later value limit. A reported tool error at `V−1` retains `used=F, remaining=budget−F`, null invoice, null value, and fact `evaluation_status=returned`.

## Executed comparisons

**SOURCE (new author evidence).** `check_limits.py` uses a source-token/offset walk, ordered evaluation, mutable accounting and incremental renderer in one lane. The other uses fixed positional event lists, cumulative costs, a threshold calculation and explicit graph JSON strings, with separate record assembly for every terminal case. They share fixture names, widths and encoding interpretation, not the control-flow algorithms. `audit_limits.py` separately validates all exported graphs, bytes, report fields, conservation and adjacency without importing the generator. `FIXTURES.json` records source and allowance labels; `LIMITS.json` records all exact rows, theory-facing invoice and graph fields, first masks, mutation changes and model-only boundaries. The latter distinguishes unreached later stages from unmetered operations. Byte replay and independent audit passed; first natural cell and edge discrepancy are both null. Maxima 8 events (including covered return), 4 graph nodes and 205 graph bytes against 32/16/4,096. No cap was reached.

| First terminal stage | Exact outcome | Exit | Cells |
|---|---|---:|---:|
| Source read | `tool_error / tool.source_limit` | 4 | 512 |
| Entry payment | `out_of_fuel / fuel.insufficient` | 2 | 128 |
| Body payment | `out_of_fuel / fuel.insufficient` | 2 | 128 |
| Value graph | `tool_error / tool.value_limit` | 4 | 128 |
| Complete return | `returned / value.returned` | 0 | 128 |

**INFERENCE.** In a forward edge vary only one index in the declared order zero, threshold−1, threshold, threshold+1. Project away the varied invocation field itself, not its derived effect. Retain source-limit diagnostic echoes, remaining fuel, invoice, location and value. The other two limits are unchanged. Internal paid-event count, inferred stage and renderer failure pass are separately recorded, not reported public fields in that projection. No adjacent numeric equality is present within one subject on any axis because every threshold is at least two. Numeric limits shared across subjects or axes do not merge labels: the 1,024 labelled cells have 574 distinct numeric triples across subjects. Endpoint direction is label order; no reverse direction was counted.

| Axis | Total | Projected change | Projected equality | Remaining down / up |
|---|---:|---:|---:|---:|
| Source limit | 768 | 512 | 256 | 192 / 0 |
| Fuel budget | 768 | 768 | 0 | 64 / 576 |
| Value limit | 768 | 64 | 704 | 0 / 0 |

**INFERENCE.** At low source limits the availability of parsed budget still lets the remaining field change when budget changes. Raising the value limit before evaluation completes is inert in the projection. Fuel remaining is not monotone: for pair at input 0, source 23 and value 0, budget **7→8** pays a cost-5 tuple after three prior units; remaining **4→0**, and the visible failure moves from the unpaid tuple to graph reporting. The checker does not infer semantic failure from a tool-error code.

### Smallest masking witnesses

**INFERENCE.** Minimal under this panel's order (shortest source, least listed argument, then first labelled coordinates). All use `def main[x]=x` plus LF, input zero, `(S,F,V)=(14,2,64)`. Each witness holds the other two controls fixed. Table lists `(source,budget,value)` with numerical allowances.

| Previously hidden failure | Before → after | Distinction |
|---|---|---|
| Source masks entry fuel | (13,0,0) → (14,0,0) | No identity/start → complete identity and unpaid entry. |
| Source masks body fuel | (13,1,0) → (14,1,0) | No meter → paid entry, then unpaid variable [] @ 12. |
| Source masks value graph | (13,2,0) → (14,2,0) | Same exit 4 but source shortfall becomes a post-return graph fault with used=2. |
| Unpaid entry masks an unpaid body field | (14,0,0) → (14,1,0) | Same fuel code but a different first event, coordinates and used. |
| Unpaid body masks value graph | (14,1,0) → (14,2,0) | First unpaid field → paid return, then graph fault. |
| Unpaid entry masks value graph (nonadjacent endpoint) | (14,0,0) → (14,2,0) | Same graph conclusion if raising budget past the intermediate body failure; not a 2,305th edge. |

**SOURCE (synthetic controls).** Eight single-rule mutations each disagreed with the independent expectation: graph prematurely 512 cases; fuel before source 128; strict instead of inclusive source/fuel/value 256/192/64; debit unpaid 256; discard completed balances 128; publish partial value 128. First witnesses and changed fields are in `LIMITS.json`. A mutation changes only the desk model, not production source.

**PROPOSED.** Keep the single pair case at input zero as a boundary regression: record budget 7 versus 8 with value cap 0, then at budget 8 vary the graph cap 108, 109 and 110. Require the paid tuple at budget 8, a null public value with accounting on the graph-short run, and exact graph bytes at equality. This is a suggested separately controlled test, not an implemented compiler change or evidence of an installed executable.
