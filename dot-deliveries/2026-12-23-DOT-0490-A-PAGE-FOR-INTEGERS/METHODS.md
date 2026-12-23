# Five-step methods for the proposed page
Each transition below is a reference bit-cell transition, not a claim about host instruction counts. Work invoice uses widths before inspecting payload, fixed reserve rather than exact minimum. Reference algorithm visits synthetic extension bits and fixed loops; an actual implementation may avoid some reserved visits, as E4 permits reserved steps. The prototype computes result bits in private Python arrays and normalizes them; it is not a physically bounded Loom implementation.

- fromNat: validate natural; obtain width; read payload; choose P and normalize; emit fresh integer. Two L slots and L+4 emission reservation cover the method.
- toNat: validate integer; read row and payload; normalize positive payload or select Undefined branch; determine shape; emit natural then case, or case only.
- neg: read payload and row; sign extend L bits (negative complement); invert and add one; inspect top sign and complement if negative; emit normalized result.
- add: read both payloads; sign extend; L carry columns; normalize row; emit result.
- sub: same except invert second signed word and initial carry=1 (signed arithmetic, not truncated).
- compare: compare row first; scan payload from low to high retaining latest differing bit; reverse comparison for N/N; choose order tag; emit order.
- mul: L-bit absolute words; for each of L multiplier slots add shifted masked word over L columns; select sign; normalize; emit. L² inner slot transitions, linear reserve for signs and normalization. W not a proved tight minimum.
- divmod: L-bit magnitudes; restoring L turns of shift, compare, subtract; quotient correction if numerator negative and r nonzero; apply quotient sign and preserve nonnegative remainder; emit quotient, remainder, pair, Defined. Three L² slot passes plus linear reserve. d=0 reserve unused, emit Undefined. No division by signed zero is executed.

Page's read range [0,a) covers real operands; Python model reports unions only; a full wire needs pass-specific range and synthetic sign-extension details. Size pass uses privately constructed result arrays, then C checked; the prototype does not simulate scheduled holds/commits, allocation failures, descriptor binding or timed interruption. Work shortage keeps exact W, symbolic construction unknown (page formula interpreted as exact size expression including compound C; not scalar S for pair/choice).
