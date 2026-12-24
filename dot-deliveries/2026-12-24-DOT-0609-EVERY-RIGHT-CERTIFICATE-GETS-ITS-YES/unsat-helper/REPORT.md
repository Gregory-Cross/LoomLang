# UNSAT-lane numeric allowance: kernel PASS

Exact theorem proved warning-free in Lean 4.34.0 on the card's joined source, no changed base sources. All q0609 public-inputs verified previously. This is a new proof referring to same-card exact recurrence UnsatCost.lean and primitive bound TariffBound.lean, bound by DEPENDENCIES.sha256.

Theorem unsatPrice_bound (rs:List Nat) (n y i a:Nat) (hi:i≤rs.length) (hv:Valid n rs) (hy:y<2^rs.length) (ha:a<2^(n+1)) : unsatPrice rs n y i a ≤ scale (rs.length-i+1) ⟨384*(n+rs.length+10),384*(n+rs.length+10)⟩.

The inequality is coordinatewise. Let D=n+m+10, m=length rs. The recurrence includes the final guard, each reached iteration's comparison/band/shift/add and optional row get/XOR, and the terminal shift of literal one with comparison of the accumulator. y>>>1 stays bounded, as does a XOR r by the row-width premise. Existing primitive lemmas bound six comparison/bitwise/add/shift-right slots by ⟨24D+24,D+2⟩ each. The tuple get costs 2+bits(i) W and no C; literal/local/call fees are exact from the tariff. A literal-one shift can reserve more than its actual result: mostOf(bits t)≤2t+1 and bits t≤t+1 imply these reusable lemmas:

- shl_one_slot (D t:Nat) (ht:t+1≤D) (hd:10≤D) : cp .shl 1 t ≤ ⟨32*D+32,D⟩.
- read_row_slot (D:Nat) (rs:List Nat) (i:Nat) (hi:i<rs.length) (hw:bits i≤D) : (getEvent (nrows rs) (.nat i)).1.price ≤ ⟨D+2,0⟩.

Thus each iteration and termination costs at most ⟨384D,384D⟩, even when row selection activates the read and XOR. Induct by m−i, expanding scale and Pair additions and using omega for linear bounds. No result-width-only replacement for the shift invoice was made.

R0 failed only notation and linear-arithmetic normalization (nested local tactic semicolon; distributed scale not normalized the same in induction hypothesis and goal, quote projection not unfolded together). R1 repaired those, no changed theorem or constant, 3.423 s actual joined compile, warning-free. Audit: unsatPrice_bound, shl_one_slot depend only on propext, Classical.choice, Quot.sound; read-row only propext, Quot.sound. Command: lean -j1 -s65536 --root=<joined>/reference/lean/E4-shelf -o <cache>/Shelf4/Rows/UnsatBound.olean <joined>/reference/lean/E4-shelf/Shelf4/Rows/UnsatBound.lean; shared blocking flock 180s, 8 GiB virtual cap, 150s compile limit. R0 diagnostic path shortened to <joined>/; exact diagnostic otherwise retained.

Scope: this is the numeric UNSAT loop bound (any valid row set and width-bounded candidate and accumulator, right or wrong), not the complete checker-entry bound or a claim about malformed inputs, marked schedule, native execution, or host storage. The lead combines it with validated-row and main entry bounds.
