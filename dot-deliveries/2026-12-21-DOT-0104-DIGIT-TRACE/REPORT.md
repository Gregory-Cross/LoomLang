# SEALED: Limb-boundary digit traces, portable author evidence only

**INFERENCE.** All 1,458 labeled Add and truncated Sub cases matched the independent integer/bit-string oracle, including **157,356 exact healthy callbacks** in order. The four separately modeled source changes all distinguish: A1, A2 and A3 change the numerical value with a healthy trace; A17_PAD fails the callback check before arithmetic. No C, compiled instrument, historical captures, existing randomized comparison, or installed evidence ran. No grant, charge-transition, or historical coverage conclusion follows.

## Source map and separate oracles

**SOURCE.** Public pin: LoomLang 928720a550f0a51cc93b88a417163b16562f5a94. The five named blobs are in INPUT_BINDINGS.json; the model executes none. Paths below are relative to compiler/m2. OPEN-ITEM.md is bound context only and supplies no operand, arithmetic or callback evidence to the model.

| Source | Exact relevance |
|---|---|
| runtime/a1_nat.c:49–53 | The bit helper takes the i/32 word and i%32 bit, then calls a1_bit(ctx,pos,i,value), with 1 for left and 2 for right. |
| runtime/a1_nat.c:54–74 | Scan goes up by bit index, left first and then right if in range. Omitted high bits contribute zero to arithmetic but ordinarily produce no read. The plant at 61–63 emits right-zero callbacks beyond the right width. For addition carry changes output width; subtraction tracks the highest set result bit, but final borrow forces a one-bit width. |
| runtime/a1_nat.c:29–47,75–91 | Reserve rounds width up to a zeroed array of 32-bit words. Unavailable high words supply zero, comparison uses count then words high to low, and addition fills result words low to high with carry before trimming high zero words. |
| runtime/a1_nat.c:92–115 | Nonpositive subtraction writes a single zero word unless A3. Otherwise it subtracts low to high, including checking any nonzero word beyond reserved capacity. A2 changes the word subtrahend in an intermediate zero limb, but the next borrow still uses the original right word plus incoming borrow. |
| runtime/a1_nat.h:5–14; development/a1_differential.c:4–29 | Interfaces, callback verifier, scan gate, separate allocation/arithmetic and decimal conversion, and seven printed fields. development/a1_differential.c:31–41 calls the operation-level check Add then Sub for each pair; a failed Add prevents that pair's Sub from running. |
| development/a1_differential.py:7–22,24–46 | Source generator context only: boundary and width-derived pairs then random pairs; expected integer and width plus quote metadata; verify compares seven integers per row. Its generator, check and outputs were not used. |

**INFERENCE.** For this natural carrier (zero is one bit), the integer oracle forms the exact integer result x+y or max(x−y,0); the width is the length of its canonical binary string. A separate ordinal oracle reverses each operand's canonical binary string and walks the columns, emitting each genuine bit left then right. The source-shaped model instead extracts base-B words (B=2³²), selects bits within words, scans bit carry/borrow, then replays the independent arithmetic pass on the word sequence. It reconstructs the word result by Horner evaluation, not by the integer-arithmetic oracle. Its comparisons include exact width, value, callback count, operand, index and bit for every healthy case. The bit scan and word pass are separate: correct scan width does not imply correct word contents. The source reading assumes canonical parsed inputs and valid width results, small successful reserve/decimal conversion whenever the callback gate and explicit arithmetic checks pass; unlisted parsing, width and conversion implementations were not inspected or run.

**INFERENCE.** Carry and borrow are low-to-high invariants, not additional digit callbacks. At bit i, a XOR b XOR incoming carry/borrow gives its bit; the next carry is the high bit of a+b+carry, the next borrow tests a<b+borrow. A natural sum is at least the larger summand, hence can require only its larger operand width or one more (including the all-zero case by convention). The difference-bit scan would represent a negative difference modulo a power of two, so a final borrow selects width 1 for the saturated value zero. At the word scale divmod by B gives the next carry and stored word for addition; subtracting the right word and incoming borrow modulo B gives the next difference word. Removing only high zero words does not change the decoded natural, and always retains at least one word.

**SOURCE.** The printed fields (development/a1_differential.c:27) are **scanned width**, **decimal result**, **quote work w**, **quote R**, **quote lower width lo**, **quote upper width hi**, and **interval flag**. Only width and value are measured arithmetic output in this card. The other five are quote metadata and no price relation is tested here. The line carries no callback count, ordinal, tag, bit, failure cause, limb sequence, or separately measured width of the resulting words. Its existence in a real run is downstream of the in-process callback gate, but the seven values alone do not replay a trace. The model records the first two fields only when the modeled gate and arithmetic permit them; for A17_PAD the displayed limb calculation in DIGITS.json is explicitly counterfactual and no result row is modeled.

## Cases and exact outcomes

**SOURCE — author execution.** The standalone Python 3.12.16 check ran twice (generation and byte-for-byte replay verification), under a 1 GiB virtual address space limit and 30 s per serial invocation. Compact DIGITS.json includes full expected and modeled traces for the selected witnesses, modeled limb steps, classifications, and the ordered-stream digest. The generator enumerates exactly the sorted distinct set {0,1,2} plus 2ᵏ−1, 2ᵏ, 2ᵏ+1 for k = 31, 32, 33, 63, 64, 65, 95, 96. It checks 27²×2 = 1,458 labels, sorts by (max operand width, numerical x, numerical y, Add before Sub), and applies each plant as an overlay to those same labels. The 200-read cap is enforced on each trace; the full population finished, max 194 for healthy and every overlay. There were 664 left-wider, 664 right-wider, and 130 equal-width healthy labels; 351 strictly negative differences and 378 saturated or exactly-zero Sub results. The ceiling was not reached or exceeded by any trace.

| Overlay | Unchanged | Changed value with same scan width and trace | Trace-only mismatch, adapter refuses | Arithmetic failure |
|---|---:|---:|---:|---:|
| Healthy | 1,458 | 0 | 0 | 0 |
| A1 | 1,197 | 261 | 0 | 0 |
| A2 | 1,390 | 68 | 0 | 0 |
| A3 | 1,184 | 274 | 0 | 0 |
| A17_PAD | 794 | 0 | 664 | 0 |

**INFERENCE.** A trace-only mismatch is also a calculate refusal at differential.c:23, not a failed word calculation at :25. There were no isolated scan-width changes or mixed/unclassified cases. The overlay counts are operation-level counterfactuals on synthetic inputs, not counts of driver runs: where Add rejects first, it would not emit a Sub verdict for that pair.

| Plant | First key (max width; x, y, operation), zero-based index | Expected → modeled result fields or refusal |
|---|---|---|
| A1 | (32; 1, 4294967295, Add), 42 | (33,4294967296) → (33,0); 33 matching callbacks, actual result word width 1. |
| A2 | (65; 18446744073709551616, 1, Sub), 611 | (64,18446744073709551615) → (64,4294967295); 66 matching callbacks, actual result word width 32. |
| A3 | (1; 0, 1, Sub), 3 | (1,0) → (1,4294967295); 2 matching callbacks, actual result word width 32. |
| A17_PAD | (2; 2, 0, Add), 12 | (2,2) → refuses at fourth callback [2,1,0], outside right operand's declared width. 3 callbacks expected. Arithmetic is unchanged in the separate counterfactual, not reached by the modeled adapter. |

**INFERENCE — why these separate.** A1 drops carry after the lowest addition word. The first boundary case has one low-word carry, which would write a one into the next word. Cases without a carry stay unchanged; subtraction isn't in that plant's path. A2 first needs a lower-word borrow, a higher zero word of both inputs, and sufficient still-higher magnitude for x>y. For Sub(2⁶⁴,1) the left words are (0,0,1) and the right words are (1). In the healthy path the low and middle words are B−1 and B−1, borrow persists through both, and the top word is zero. Scan reports 64, so two output words are reserved and the extra computed top zero is discarded. A2's middle output word is zero instead, but its borrow out stays one; high-zero trimming leaves only low word B−1. Without the relevant intermediate zero pair and incoming borrow it changes nothing. A3 uses the low-word wrapped difference only in the nonpositive case: unequal input low words can produce nonzero at expected width 1, but equality and smaller inputs with the same low word still give zero. The healthy unequal-width example (2³²−1)−2³² clamps to zero, rather than returning the modular borrow result. A17_PAD only adds callbacks when width(left)>width(right). In the first witness the genuine trace is [1,0,0], [2,0,0], [1,1,1]; the padded callback [2,1,0] does not name a genuine right bit. With equal widths or a longer right operand there is no insertion. Every earlier row was checked in the declared finite order, so none of these minimality claims is about all possible naturals.

## Same count, different evidence

**SOURCE.** At differential.c:5–15, the position expected of a tag (operand p, index i) is min(i,a)+min(i,b)+(p==2 and i<a). The C check requires the tag's own ordinal, allowed operand, genuine index, binary value and corresponding actual bit, and checks total count a+b at :23. **INFERENCE.** For genuine tags that ordinal formula ranks all left-then-right bits bijectively. A count-preserving reshuffle is therefore not enough. The verifier reads the same underlying parsed operands as the scan, so this is not independence from shared input representation; the separate string-oracle comparison addresses only the constructed inputs here.

| Synthetic negative | Kept fixed | First modeled invalid predicate |
|---|---|---|
| Swap [1,0,0] and [2,0,0] on Add(0,0) | Both bit values and count 2; same width and value | Ordinal at first callback |
| Move the first left read from index 0 to 1 on Sub(2³¹−1,0) | Left bit genuinely one at both indices, count 32; same width and value | Ordinal at first callback despite valid index and value |
| Flip first value on Add(0,0) | Tag and count 2; same width and value | Bit comparison at first callback |

**SOURCE — author execution.** All three refused at those predicted predicates. These are malformed synthetic read traces, not C program failures. Full trace arrays and modeled first-rejection details are in DIGITS.json. The original dry attempt is retained in CHECK-INITIAL.log and FIXTURES-INITIAL.json: it stopped because the requested maximum-scan exemplar's manually written decimal was not 2⁹⁶. The exemplar alone was regenerated as str(2**96), without changing the model, finite population, four minimal-pair predictions or negative controls. The failed log has the temporary scratch path removed; the successful replay is CHECK.log.

**PROPOSED.** A later independent reviewer can hand-check the A2 middle word and the equal-bit operand swap to separate value correctness from trace identity. The report or sealed model is not an installed change or a claim that previous native runs had this coverage. No reviewer was contacted.
