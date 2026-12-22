# Human proof beside the corresponding Lean theorem

INFERENCE: this is the explicit arithmetic argument underlying each theorem. SOURCE for C correspondence is the sealed 0246 mul_annotated.c.txt, referred to by line; no claim about an executed language or physical array is made. Each proposition is unconditional where no premise occurs in the declaration and otherwise only under its stated premises.

| Lean declaration (line) | Human proof |
|---|---|
| B_eq (116) | Evaluate the closed power 2^32; it is 4,294,967,296. This is the declared B. |
| B_pos (117) | B is the positive numeral 4,294,967,296. The comparison with zero is closed. |
| step_value (121) | If v=a*b+d+c, division by B gives v=(v mod B)+B*(v div B). The projections of step are exactly these two quantities, C 43–47. |
| accumulator_lt (128) | Each of the four premises bounds its word by B−1. Monotonicity of multiplication and addition gives (B−1)^2+2(B−1)=B²−1<B². |
| step_words (152) | A remainder modulo positive B is below B. Since v<B², its quotient by B is also below B. |
| accumulator_u64 (160) | The preceding strict bound is v<18,446,744,073,709,551,616. Naturals strictly below this successor are at most 18,446,744,073,709,551,615. |
| row_length (171) | Induct on the number of y words, keeping the equal-length old-window premise. Each pair produces one low word followed by the recursively produced words; the empty remainder of the row returns exactly the carry. |
| row_algebra (191) | Expand the left side, collecting l+B*h before the untouched upper terms. Replace this pair by a*b+d+c (the step identity) and regroup the other terms by distributivity and associativity/commutativity. |
| row_value (204) | At the empty aligned lists, the row is [c] with value c. At a nonempty pair the recursive row contributes a*V(bs)+V(ds)+newCarry, and row_algebra combines that value with the low word, giving a*V(ys)+V(zs)+c. |
| row_words (227) | The last carry is already a bounded word. In a nonempty row step_words bounds the low word and new carry; the recursive hypothesis bounds the remaining words. |
| split_value (251) | In a nonempty low-first list, V is low+B*V(tail) by definition. For the empty list both sides are zero. |
| high_length (257) | A list of length n+1 cannot be empty. Its tail has one fewer position, exactly n. |
| split_words (265) | A nonempty bounded list has a bounded head and bounded tail by conjunction. For empty list the defined head is zero, which is below positive B, and tail is empty. |
| rows_value (277) | At no remaining x words, the old active window comes back unchanged. At a row r, the inductive value of the rest is V(remaining x)*V(ys)+V(high r); adding low r with the upper term multiplied by B reconstructs V(r), and row_value gives the desired product plus old-window value. |
| zeros_length (301) | A zero count contributes no positions. Each successor adds one zero and hence one position. |
| zeros_value (306) | The empty list has value zero. Appending one low zero multiplies the previously zero value by B, so it remains zero. |
| zeros_words (311) | Every new head is zero, strictly below positive B. Induction gives the rest of the bounded list. |
| full_value (318) | Apply rows_value with the aligned zero window of length ny. The window value is zero, leaving V(xs)*V(ys). |
| rows_words (326) | In the base case the old window is bounded by premise. For each nonempty row, row_words bounds r and split_words bounds low r and high r; recurse on high r, which is aligned by high_length. |
| full_words (343) | The selected initial window satisfies both its length and bounded-word conditions. Apply rows_words to the input word premises. |
| rows_length (349) | When x is exhausted, return ny words by alignment. Otherwise low r adds one word, the aligned high r keeps ny words, and the recursive result adds one word per remaining x word. |
| full_length (361) | The zero window has ny words, so rows_length on the full input gives nx+ny. No machine-sized product nx*ny is computed. |
| overwrite_row (370) | With empty aligned row, the next word is the untouched zero and is replaced by the carry, leaving the suffix unchanged. Otherwise the first update is identical to step, and induction says all subsequent active words and their carry are updated while the extra suffix remains as it was. |
| split_append (390) | Nonemptiness means the first list has a head. Appending any suffix leaves its head unchanged and appends those elements to its tail. |
| buffer_rows_agree (400) | The buffer consists of the aligned ny active words and one zero for each remaining row. overwrite_row consumes the first of those zeros as the carry destination; split_append preserves the frozen head and the remaining unmodified suffix, so induction on the rest of x gives exactly rows. |
| zeros_add (421) | With no first zeros, the concatenation is just the second block. Extending the first count by one prepends one zero to both sides. |
| buffer_full_agree (426) | The full initialized buffer of length nx+ny splits, using zeros_add and addition commutativity, into the ny active zeros followed by nx untouched zeros. Apply buffer_rows_agree. |
| buffer_full_value (435) | Replace the C-shaped initialized list by the equal sliding-window result from buffer_full_agree. full_value gives the exact product. |
| buffer_full_words (439) | The same equality transfers every bounded-word statement from full_words. The only extra premises are the two input list digit bounds. |
| buffer_full_length (444) | The same equality transfers full_length. Thus the untrimmed direct buffer has exactly nx+ny entries. |
| trimAux_suffix (453) | Induct on the tail. If its retained prefix is empty and the leading word is zero, add that zero to the removed suffix; if the leading word is nonzero retain it; otherwise retain the leading word and the nonempty retained tail. |
| trimAux_top (477) | When the retained tail is empty, a zero head yields empty and a nonzero head yields a nonzero singleton. When the retained tail is nonempty it already has nonzero top; adding a lower head cannot change that top. |
| trimAux_value (502) | If the recursively trimmed tail is empty then the original tail had value zero. Retaining a nonzero head or dropping a zero head preserves that value; if the trimmed tail is nonempty the inductive equality and Horner decomposition prove preservation. |
| trim_value (521) | When trimAux is empty, replace its zero value by [0], also zero. In any other case the public trim is identical. |
| trimAux_words (529) | A kept leading word was bounded already. The retained tail is bounded by induction; an empty prefix has no elements. |
| trim_words (546) | The only addition of a value by trim is the singleton zero case, whose head is below B. Otherwise use trimAux_words unchanged. |
| trimAux_length_le (557) | If the retained tail is empty, the prefix is empty or singleton, hence no longer than the original nonempty list. Otherwise add one to the inductive inequality for the tail. |
| trim_length (573) | For empty retained internal prefix the public singleton has length one, within the nonempty capacity premise. For a nonempty prefix the lower bound is automatic and the upper bound follows from trimAux_length_le. |
| trim_canonical (588) | The replacement for an empty internal prefix is exactly [0]. For a nonempty internal prefix, trimAux_top gives nonzero top. |
| trim_suffix (604) | trimAux_suffix already supplies the difference between original and retained prefix as a block of zeros. If the retained prefix was empty, the nonempty original was all zeros of positive length, so retain its first zero and remove the remaining suffix. |
| product_value (624) | The result is trim(full xs ys); trim_value preserves V, and full_value equals V(xs)*V(ys). No word-bound premise is needed for this arithmetic equality under the aligned functionalization. |
| product_words (629) | full_words gives the untrimmed digit bounds for the two input bounds. trim_words preserves them. |
| product_length (632) | full_length equals nx+ny, at least one for the given nonempty input premises. Apply trim_length at that capacity and rewrite the length. |
| product_canonical (643) | The result is a trimmed list, so trim_canonical gives the stated disjunction. This is independent of the input contents. |
| cProduct_agree (650) | The two untrimmed functions are equal by buffer_full_agree. Applying the same trim function to equal lists gives equal trimmed lists. |
| cProduct_value (653) | Rewrite the direct-buffer product by cProduct_agree. Apply product_value. |
| cProduct_words (657) | Rewrite by cProduct_agree and apply product_words under the same bounded input premises. No new word premise is introduced. |
| cProduct_length (662) | Rewrite by cProduct_agree and apply product_length under the nonempty input premises. The canonical count is between one and nx+ny. |
| cProduct_canonical (668) | Rewrite by cProduct_agree; product_canonical gives either [0] or nonzero top. Thus the direct list result has the same canonicalization property. |

The ten examples at lines 677–686 are **planned Lean reductions** of cProduct on closed lists, not a Lean replay. Each right-hand list was independently evaluated in Python and compared with a direct integer oracle. More numerical tests do not establish the universal statements; the theorem scripts are the intended proofs and need the separate Lean check.
