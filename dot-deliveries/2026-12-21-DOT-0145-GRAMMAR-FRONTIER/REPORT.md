**SEALED.** The two standalone reader models agree on all **869 distinct sources** (926 labelled cases): **65 read, 804 refused**. All three unedited seeds read, and 57 single edits still read. The comparison caught all 11 altered models. No cap was reached. This is bounded author evidence, not an installed-reader or compiler verdict.

## SOURCE • premise and exact reader boundary

Public LoomLang pin: `928720a550f0a51cc93b88a417163b16562f5a94`. The four inputs are bound in `INPUT_BINDINGS.json`; `PIN.log` records verification in a separate cloud Git fetch with no checkout. No repository code was executed or imported.

| Public location | Rule used |
|---|---|
| `compiler/READER.md:3,9–21` | A whole program is zero or more ordered definitions. The optional parameter and argument lists can be empty. A word or a natural is one form; a word followed by `[` starts an application. No definition terminator. Contextual use of the word `def` is allowed away from the declaration gate. |
| `compiler/READER.md:25–29,33–40,54–56`; `compiler/src/reader.mli:1–30` | Preserve ordered definitions, parameters and the three form constructors. Use half-open spans, original token spellings, zero-based byte starts, and byte length for EOF. This is not name, sort or other checker admission; no theory, model or carrier is resolved here. |
| `compiler/src/reader.ml:41–45,140–178,185–208` | In this normalized ASCII census lexical validation always passes. The syntax code is `read.syntax`, with expected text and actual token or EOF taken at the current lookahead start, not from the edit position. |
| `compiler/src/reader.ml:210–243` | A word with no opening bracket is a reference. A first argument or a close is allowed just after opening. After a comma an expression is mandatory. After delivering a child, the enclosing frame accepts comma or close. The source reverses its internal accumulated list at close to preserve written order. |
| `compiler/src/reader.ml:245–270` | First parameter expects `word or ]`; after comma it expects `word`; after a parameter it expects `, or ]`. Declaration checks are in written order. Valid EOF is reached only at the top gate. |

**SOURCE, inventory only.** `compiler/fixtures/reader/cases.jsonl:1–93` contains 93 descriptors: 27 advertise success; 24 syntax, 19 character, 10 encoding, 3 noncanonical natural, and 10 tool-fault rows. The last group is 6 source-limit and one each I/O, memory, stack, and internal. In particular lines 29 and 55–77 advertise syntax examples. `DESCRIPTORS.json` records IDs, lines, shape keys and advertised families only. **NOT RUN:** all existing fixture descriptors, including generated depth, I/O and fault selections. None of their payloads were used as test inputs or followed to other resources.

## INFERENCE • exact finite roster

All supplied seeds are split at lexical boundaries and joined by one ASCII space, including punctuation, with no trailing space. S2 ends with exactly two closes. Let `n` be token count and `a` count positions whose token is in the seven-spelling alphabet. Before deduplication the exact counts are `n` deletions, `7n-a` different-spelling replacements, `7(n+1)` insertions, `n` proper prefixes and one seed. The `a` subtraction is only for replacements; insertions at both endpoints are included.

| Seed | n | a | Delete | Replace | Insert | Proper prefix | Seed | Labelled | Unique in seed | Unedited result |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| S1 | 8 | 6 | 8 | 50 | 63 | 8 | 1 | 130 | 123 | C0055: `f[]` with empty `Apply(a, [])` |
| S2 | 23 | 17 | 23 | 144 | 168 | 23 | 1 | 359 | 340 | C0265: `f[x,y]` with `a[x,b[],c[7,y]]` in that order |
| S3 | 28 | 19 | 28 | 177 | 203 | 28 | 1 | 437 | 415 | C0623: `f[x]` then `g[z]`; first body `a[b[c[x]],d[0]]`, second body reference `z` |
| All | 59 | 42 | 59 | 371 | 434 | 59 | 3 | **926** | **869** deduplicated across seeds | **3/3** |

The 57 valid single edits are 4 deletions, 45 replacements and 8 insertions, all retained. The smallest is C0033, `def def [ ] = a [ ]`, L0016 replaces the declaration name `f` with `def`: `def` is a word in the name position. The edited program has zero parameters and an empty application, not a reference. Including seeds and all prefix labels, 67 labelled cases read and 859 refuse. The difference between 67 read labels and 65 read bytes is the empty program, reached by a prefix in all three rosters.

`EDITS.json` preserves each edit label, seed, old/new spelling where applicable, zero-based token/gap/prefix index, post-edit anchor byte for single edits, and a join to its case ID and unique prediction. `SYNTHETIC.jsonl` supplies the exact ASCII source strings for those IDs. Case IDs sort by token count and then lexicographically by source bytes. All minimum witnesses use that order; the log also gives the two alternate mutant minima if byte *length* is inserted as the second key.

## INFERENCE • modeling and comparison

The first lane is recursive descent over the grammar from `READER.md:11–19`. Its lexical lane uses validated single-space chunks. An expression call returns its completed node to the grammar caller, which then enforces the next list delimiter. The second lane scans the actual bytes independently and uses explicit control states and pending application frames, following `reader.ml:194–270`. An application frame holds its head and the children already delivered to it. It pops only on its own close. These are separately structured author implementations, not independent authors or the OCaml reader.

The control correspondence is: at the next token boundary, the recursive callers of the current expression and the explicit frames name the same enclosing lists with the same ordered, completed children. In a list, first item, item after comma, and delimiter after item are distinct. Finishing a child moves both lanes to the same enclosing delimiter decision; finishing a whole body returns to the declaration gate. Lexically normalized input plus this control correspondence gives the same first impossible lookahead, including EOF, rather than merely the same acceptance status. This argument is for the selected fragment and models; the exhaustive run checks the correspondence on the fixed finite census.

Compared on success: byte EOF, ordered definitions and parameters, exact raw word/natural spellings, full tagged and ordered form trees, and their half-open byte spans. The exact source is joined by case ID, not duplicated in the record. On refusal: code, literal expected-description string, original actual token or distinguished EOF, and zero-based source offset. Internal test-state and designated transition traces also agreed; they are not Loom observations. No interned natural identities, native reader projections or checker results were compared.

**Local separating case.** For C0044, L0043 changes `a` to `7` at byte 12 of `def f [ ] = 7 [ ]`. The digits complete a literal body. The still-unconsumed `[` at byte 14, not the edited token, is the first impossibility: `read.syntax`, expected `def`, actual `[`. There are 183 edit labels whose non-EOF diagnostic lies strictly after the post-edit anchor. A control that labels the edit itself would fail even when its acceptance bit agrees.

### Requested transitions and witnesses

Counts are unique sources, with labelled counts in parentheses. An edge can be reached before a later refusal. “Missing separator” here means the first impossible lookahead is a valid start for the same kind of item, but the separator state requires comma or close. “Extra close” here means a `]` at the program gate after a complete definition. All requested categories occur.

| Category | Unique (labelled) | Smallest case and exact edge or outcome |
|---|---:|---|
| Empty parameter list | 75 (80) | C0005 `def f [ ]`: close at 8 goes directly to equals; then expected `=`, EOF at 9. Smallest full success C0010. |
| Empty application | 162 (172) | C0033 `def def [ ] = a [ ]`: close at 18 yields `Apply(a, [])`; 28 cases that reach the edge read. |
| Parameter comma then close | 6 (6) | C0161: parameter comma followed by `]` at 12; expected `word`. |
| Argument comma then close | 19 (19) | C0170: argument comma followed by `]` at 42; expected `expression`. |
| Parameter missing separator | 23 (25) | C0179: `x y` in the parameter list; first impossible token is `y` at 10; expected `, or ]`. |
| Argument missing separator | 136 (141) | C0168: `c 7` in the argument list; `c` is a reference, then `7` at 36 fails with `, or ]`. |
| Stray equals | 122 (126) | C0014 `def f [ = a [ ]`: `=` at 8 while expecting `word or ]`. Body-specific: C0045 at 12, expected `expression`, 8 unique (12 labelled). |
| Extra closing bracket | 18 (23) | C0017 `def f [ ] = a ]`: read reference `a`, then `]` at 14 fails with expected `def`. |
| Next declaration boundary | 124 (129) | C0059 `def f [ ] = a def ]`: `def` at 14 starts a new declaration, then `]` at 18 fails with expected `word`. 28 boundary cases read; smallest full success C0483, unedited control C0623. |
| Apparent next declaration with application still open | 34 (36) | C0266: `def` at 46 fails with `, or ]` instead of opening a declaration. A completed argument cannot give its open frame a new declaration. |
| Complete proper prefix | 5 (7) | C0001 (empty, zero definitions). Smallest nonempty: C0010 `def f [ ] = a`, one definition with reference body. Four nonempty cases; the other IDs are C0020, C0127 and C0158. |

The 804 unique refusals exercised all 11 distinct control states. Exact expected description counts:

| First failing control state | Exact expected | Unique |
|---|---|---:|
| Declaration gate | `def` | 144 |
| Declaration name | `word` | 53 |
| Parameter opening bracket | `[` | 63 |
| First parameter or close | `word or ]` | 36 |
| Parameter after comma | `word` | 18 |
| Parameter separator or close | `, or ]` | 56 |
| Equals after parameter list | `=` | 64 |
| Definition body | `expression` | 39 |
| First argument or close | `expression or ]` | 63 |
| Argument after comma | `expression` | 57 |
| Argument separator or close | `, or ]` | 211 |

### Altered-model controls

Each altered model was compared on all 869 unique cases. Differences below are result changes, not merely internal instrumentation changes. `RESULTS.json` retains all differing case IDs and full expected and altered records at the minimum.

| Deliberate alteration | Unique differences | Minimum witness and distinguishing result |
|---|---:|---|
| Allow trailing parameter comma | 6 | C0161: expected `word` at `]@12`; altered read |
| Allow trailing argument comma | 19 | C0170: expected `expression` at `]@42`; altered read |
| Omit empty Apply | 28 | C0033: empty `Apply(a, [])` becomes `Reference(a)` |
| Reverse children | 51 | C0158: outer `a` children headed by `b,d` become `d,b` |
| Greedily consume a second close | 175 | C0112: `def f [ ] = a [ ] ]` expected `def` at `]@18`; altered read |
| Premature EOF in last-token lookahead | 154 | C0002: `def` expects `word` at EOF byte 3; altered reads zero definitions |
| Change expected text | 267 | C0006: `def f [ x` expects `, or ]` at EOF byte 9; altered says only `]` |
| Use offending token end instead of start | 745 | C0013: `def [ ] = a [ ]` expected `word` at `[@4`; altered points to byte 5 |
| Drop enclosing application list after reducing a nested frame | 375 | C0144: `def f [ x ] = a [ b [ c [ x ]` expects `, or ]` at EOF byte 29; altered reads as if the inner application were the body |
| Reverse parameters | 23 | C0127: `[x,y]` becomes `[y,x]` |
| Reverse declarations | 28 | C0483: `f,g` becomes `g,f` |

## Execution, standing and limits

- **Observed author runs:** 869 recursive predictions, 869 normal explicit-model comparisons and 9,559 mutant comparisons, serial. Additionally `audit.py` independently recovers all 926 label-to-bytes joins from compact seeds, re-emits all 65 successful forms and positions against the original tokens, and checks all 804 refused actual-token/EOF coordinates and selected state's expected class. It imports neither model; it is not a third first-impossible-token proof or external review.
- **Caps:** 2,400 labelled cases; 64 tokens, 256 bytes, and 256 parser transitions per case and model. Observed maxima: 926 labels, 29 tokens, 63 bytes, 52 recursive transitions, 39 explicit-model transitions, 39 mutant transitions. A recursive transition is a counted grammar control entry or consumption; an explicit transition is a dispatch/progress turn (plus an extra greedy consumption in that mutant). Transition counts are model-local, not engine costs. Every recorded model and audit run used soft and hard RLIMIT_AS of 1,073,741,824 bytes; peak RSS is in `RUN.log`.
- **Pre-check freeze:** `PREDICTIONS.sha256` was written after the recursive run and before starting the explicit lane. The check asserted the same `EDITS.json` digest; shell hash checks verified all frozen members before and after it. `RESULTS.json` is subsequent evidence.
- **Tools and commands:** Python 3.12.16, Git 2.56.1, GNU sha256sum 9.7. `RUN.log` records command lines and UTC markers. Public acquisition used `git -c core.hooksPath=/dev/null init -q public`, `GIT_TERMINAL_PROMPT=0 git -C public -c core.hooksPath=/dev/null fetch --no-tags --depth=1 --filter=blob:none https://github.com/Gregory-Cross/LoomLang.git <pin>`, `git -C public rev-parse FETCH_HEAD`, `git -C public show "<pin>:<allowed-path>"` for each manifest entry, and `sha256sum -c`. To replay, place only the exact manifest inputs under a sibling `inputs` directory and run the commands in `RUN.log` in a writable copy of this delivery.
- **NOT RUN:** OCaml/compiler/native paths, checker, existing fixtures, source-limit variants, whitespace variations, encoding or lexical negatives, interner behavior, larger or deeper sources, and external independent review. A different tokenization regime, repository edition or evidence emitter is outside the claim. No source changes, installations, acceptance or open-item closures are asserted.

**PROPOSED.** No parser edit follows from this agreement. If the census is independently reviewed, derive the label roster without evaluating these scripts, check all 11 first-failure states against the pinned clauses, and use C0044, C0112 and C0144 as discriminators for location, bracket ownership and resuming an enclosing list. Reviewer availability and independence were not verified; no reviewer was contacted.
