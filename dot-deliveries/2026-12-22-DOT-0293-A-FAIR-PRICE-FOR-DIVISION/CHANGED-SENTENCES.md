# Proposed replacements, not applied

**SOURCE.** Locations are lines in the pinned DIVMOD.md, as bound in INPUT_BINDINGS.json. The trial is not an approved edition; proposal must receive independent review.

**Line 13, old:** "Use α=a+b, result R, workspace T=b+1+8p, and work schedule γ=8a(b+1)+2R. Quote w=α+R+T+γ."

**PROPOSED, new:** Use α=a+b, result bound R=3+K+L, B=b+1, workspace T=B+8p, and work schedule γ=2B+2K(3B+1)+2L+3, where K=a−b+1 and L=b on this arm. Quote w=α+R+T+γ. The schedule is defined below; no operand payload is read to form this quote. Leave the remaining sentences, including work check, size pass, exact construction check, full-pair hold, emission, release and atomic publication, unchanged.

**Line 19, old:** "Bring a dividend digit x into a rolling remainder s with 0≤s<d."

**PROPOSED, new:** For this arm a≥b and d>0, the first b−1 dividend digits represent a prefix strictly smaller than d; all preceding quotient digits are zero. Directly initialize the B-digit remainder buffer with those b−1 digits and two high zero positions. Bring each of the K=a−b+1 remaining dividend digits x into the rolling remainder s with 0≤s<d, in order, including the width-one representation of zero. The next sentences on shift, compare, conditional subtract and Euclidean induction remain applicable; the quotient starts at zero for the preloaded prefix. The single buffer and eight fields remain sufficient under the same qualified accessor/cursor assumptions and separate account for quote/grant/record data.

**Line 21, old:** "A pass clears the B-digit buffer, visits a rounds and measures or writes at most L low remainder positions."

**PROPOSED, new:** A pass initializes each of the B buffer positions in one reference digit action, copying the b−1 digit prefix and setting the two high positions to zero, with a qualified bounded digit accessor and cursor. Each of the K rounds shifts all B positions, compares the full B positions with the zero-extended divisor, reserves a B-position subtract sweep (executed only when the comparison requires it), and performs one quotient width or output update. Each pass then measures or writes the L low remainder positions; leading zeros are not published and the width-one zero is emitted in its reserved update. The bit cursor and width updates are included in the qualified action, not assumed to be free native operations. The emission performs three further tuple-header/slot actions. The two passes therefore reserve exactly 2B+2K(3B+1)+2L+3 reference actions, enough on every admitted input. Retain the existing sentences on quotient update, natural headers, scratch-only size pass, no extra quotient sweep and short-arm schedule; remove the former inequality bounding each pass by 4aB+R.

**Line 23, old:** "the funded division arm uses O((a(b+1)+R)p) bit operations"

**PROPOSED, new:** With a proved O(p) digit/cursor step (including prefix initialization and normalized quotient/low-remainder placement), the funded division arm uses O((KB+B+R)p) bit operations and a live output shape bounded by R plus T scratch. Leave the short arm, bounded metadata quote, separate scopes, refused initial work check, construction-refusal size pass and requirement to qualify other cost layouts unchanged. This is a reference action bound, not a machine timing promise.

**Unchanged.** Lines 7, 9, 15, 27, 29: result judgment, exact construction, width enclosures, short-arm terms, symbolic demand, refusal phases and paired settlement. DIVMOD-ZERO.md is untouched. The old positive-division price descriptor must not silently refer to a changed numerical schedule: record a new descriptor revision if the owner selects the price, bind all new expected records to it, and rerun the linked thirty starts before any adoption. No historical record is claimed rechecked.

**Qualification boundary.** Cursor, immutable operand digit access, exact sized metadata, normalized digit output and bounded grant/record handling are named obligations. New price should not ship until they are proved or independently qualified; no source file was changed in this exercise.
