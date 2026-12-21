# 0137: PASS for the bounded Natural decimal-group model

**INFERENCE.** On the pinned source model, 42/42 selected inputs agreed with the frozen mathematical predictions on acceptance, exact error branch and message, mathematical value, and canonical bytes as applicable. All 36 accepted cases reparsed to the same normalized limb vector. All six synthetic fault classes were detected. This is **author evidence from two Python paths**, not an OCaml execution result or release decision.

## Premise and scope

**SOURCE.** Public LoomLang commit `928720a550f0a51cc93b88a417163b16562f5a94`; all four listed public blobs matched their specified SHA-256s in a separate shallow filtered public clone. The exact commands and results are in `PUBLIC_VERIFY.log`. Only the listed blobs were read as technical sources; references to other files, runs and helpers were treated as labels.

| Pinned location | What it establishes |
|---|---|
| `compiler/src/natural.mli:1–3,8–13` | Abstract natural carrier; one or more ASCII digits with leading zeroes accepted; canonical decimal output, including `0`. The interface itself does not name different rejection strings. |
| `compiler/src/natural.ml:1–21,25–42` | Little-endian radix $B=2^{30}$, unique empty-vector zero, normalization of high zero limbs, and the 63-bit OCaml host premise. |
| `compiler/src/natural.ml:52–80` | Validate bytes before applying multiply-small with carry; empty input returns `empty decimal natural`, other invalid bytes return `expected only ASCII decimal digits`. |
| `compiler/src/natural.ml:168–195` | Divide from the highest limb by $D=10^9$, normalize the quotient, prepend each remainder, render the highest group without padding and each lower group with nine digits. Zero returns `0` without division. |
| `compiler/NATURALS.md:3–8,45–56,58–70,79–84` | Module boundary and documented finite corpus scope. The described probe collapses rejected parses to `INVALID`; the two messages checked here come from the module source, not that probe. |

No language spelling, reader, evaluator, sort-admission or metering claim is made. The 64-byte/eight-limb/eight-division bounds are properties of this check, not limits on the carrier in Loom's theory.

## Existing corpus coverage (source text only)

**SOURCE.** `compiler/natural_corpus.py:50–56` selects roundtrip and bit rows around $10^9$, $10^{18}$, and $10^{27}$, among other powers. This directly overlaps the nine canonical `below`, `at`, and `above` rows for $k=1,2,3$. Exponent 36 is not in that explicit list. Its padded decimal row is a *different* value (`00000` plus the decimal of the pivot plus 17), not a same-value three-zero pair. Lines 79–86, 117–123, and 155–163 explicitly cover zero, one in operands, and five-zero examples including zero and one. Lines 125–129 already select empty, `-0`, and U+FF11 exactly; `+1`, one leading space before `1`, and `1_0` exercise classes with nearby existing strings (`+0`, ` 0`, `1_000`). Lines 131–136 also select a witness for the theoretical maximum combined division numerator. Lines 226–252 compare the probe answers by exact named text and refuse missing or duplicate names.

**INFERENCE.** This is not the first check of decimal groups or ASCII input. The additional evidence is the uniform canonical/three-zero pairing, the explicit fourth decimal-group boundary, the four members of `7*D^(k+1)+3` isolating internal zero groups, and per-division evidence plus exact errors and a canonical reparse in a single fixed matrix. This is a comparison against explicit selections in source text, not a claim that no pinned seed or unopened smoke row happens to repeat a value. The existing generator, corpus, captures, and native probe were **NOT RUN**.

## Prediction and model

**INFERENCE.** The oracle checks nonemptiness and that all bytes lie in `0x30..0x39`. It computes $n=\sum_i(b_i-48)10^i$ over reversed input bytes, takes the whole-integer canonical decimal bytes, and predicts quotients and remainders with whole-integer division. Its 42 inputs and predictions were written and hashed before the limb check. `CHECK.py` separately implements the pinned byte gate, multiply-and-add carry over 30-bit limbs, and repeated high-to-low long division. It verifies each normalized quotient and remainder against the frozen whole-integer record, then compares the final byte string. For each accepted record, it parses the actual canonical model bytes and checks equality of normalized limb vectors. For rejected records it also checks that the numeric-conversion pass was not entered.

For the mathematical recurrence, each input digit updates the carrier value to $10n+d$ with intermediate $10a_i+c<10B$. In division, after a processed high prefix $P=qD+r$, appending limb $a_i$ gives $PB+a_i=(qB)D+(rB+a_i)$. Since $0\le r<D$, the local numerator is at most $DB-1$, so the next quotient digit is less than $B$. Removing high zero limbs changes no value. For a nonzero input the whole quotient is smaller; the final nonzero remainder is the highest group. This explains why group order and width matter but does not validate the native environment.

### Fixture and result tables

For each $k=1,2,3,4$, the following rows are each exercised in canonical form and with exactly three prefixed zeroes. Bracket repetitions indicate low-first division remainders, not output order.

| Family | Low-first remainders | Divisions per spelling |
|---|---|---:|
| $D^k-1$ | $[D-1]^k$ | $k$ |
| $D^k$ | $[0]^k+[1]$ | $k+1$ |
| $D^k+1$ | $[1]+[0]^{k-1}+[1]$ | $k+1$ |
| $7D^{k+1}+3$ | $[3]+[0]^k+[7]$ | $k+2$ |
| 0 (once, two spellings) | Empty trace; zero prints `0` | 0 |
| 1 (once, two spellings) | $[1]$ | 1 |

For example, the smallest sparse member, $7D^2+3$, divides to quotient $7D$ with remainder 3, then quotient 7 with remainder 0, then empty quotient with remainder 7. In little-endian limbs those quotients are `[557549056, 6]`, `[7]`, and `[]`. The printer must emit `7|000000000|000000003` with the bars removed. `GROUPS.json` preserves each actual model dividend, remainder, normalized quotient (as limbs and an exact decimal string), output groups, exact input/output byte hex and canonical-reparse limbs.

| Rejected input | UTF-8 hex | Agreed error branch |
|---|---|---|
| Empty | empty | `empty` |
| `+1` | `2b31` | `not-ascii-decimal` |
| `-0` | `2d30` | `not-ascii-decimal` |
| `" 1"` (one leading space) | `2031` | `not-ascii-decimal` |
| `1_0` | `315f30` | `not-ascii-decimal` |
| U+FF11 | `efbc91` | `not-ascii-decimal` |

| Measure | Actual |
|---|---:|
| Synthetic rows, compared, passed | 42 / 42 / 42 |
| Accepted / empty rejected / other rejected | 36 / 1 / 5 |
| Canonical reparses equal | 36 / 36 |
| Primary model divisions / limb steps in those divisions | 114 / 242 |
| Maximum input bytes / canonical output bytes | 49 / 46 |
| Maximum normalized limbs / parser work-vector limbs / divisions in one print | 6 / 6 / 6 |
| Primary plus reparse passes / validated bytes / digit updates / parse limb steps | 78 / 1,706 / 1,694 / 3,296 |
| Largest combined division numerator observed | 1,061,290,227,625,000,000 |
| Cases capped | 0 |

The count $2(8+12+16+20+1)=114$ independently checks trace liveness across the selected positive families. The bounds were 64 bytes, eight limbs including parser scratch, eight divisions per print, and a one-GiB address-space ceiling enforced by `prlimit` and checked by both Python programs.

### Fault controls (synthetic, one mutation at a time)

All six alternative behaviors were applied separately to the 42 fixtures: 252 variant replays, with 83 expected differences. The healthy observation matched the independent oracle first. These are not mutations of repository code.

| Alternative behavior | Discriminating input | Healthy → mutated observation | Rows that differ |
|---|---|---|---:|
| Reject leading zeroes | `0000` | accept, output `0` → reject | 18 |
| Accept non-ASCII Unicode decimal digits | U+FF11 | ASCII error → accept, output `1` | 1 |
| Drop zero-valued groups | $D$; $7D^2+3$ | `1000000000` → `1`; `7\|000000000\|000000003` → `7\|000000003` | 22 |
| Do not pad the final lower group | $D+1$ | `1000000001` → `11` | 24 |
| Reverse group order | $D$; $7D^2+3$ | `1000000000` → `0000000001`; `7\|000000000\|000000003` → `3\|000000000\|000000007` | 16 |
| Emit empty text for zero | `0` | `0` → empty bytes | 2 |

As above, bars in examples mark printed group boundaries, not returned bytes. $D+1$ alone does not catch reversed order, since its two groups are both 1.

## Commands and limitations

From a fresh scratch directory, `prlimit --as=1073741824 -- bash VERIFY_PUBLIC.sh` verifies the public sources. From a fresh replay copy containing `PREDICT.py` and `CHECK.py`, run serially:

```bash
prlimit --as=1073741824 -- python3 -B PREDICT.py
sha256sum FIXTURES.json PREDICTIONS.json
prlimit --as=1073741824 -- python3 -B CHECK.py
sha256sum GROUPS.json
```

`PREDICTIONS.log` (21:18:12 UTC) and `CHECK.log` (21:18:52 UTC), both December 21, 2026, give the exact executed commands, hashes, and results. The checker execution checked the two hashes against the earlier prediction log before running. Tool versions: Python 3.12.16, util-linux `prlimit` 2.41.5, Git 2.56.1, GNU `sha256sum` 9.7. Both Python files use the standard library only and do not import compiler or corpus code. The checked JSON expected and actual decimal values are strings to preserve precision across JSON parsers; limb and remainder entries are small exact integers.

**INFERENCE.** The finite comparison does not prove coverage of all byte strings or all naturals, fidelity of every step of the Python transcription to a compiled OCaml executable, runtime behavior on the required OCaml host, host allocation/capacity or exception behavior, or native formatting interoperability. It does not reach the maximum combined numerator. It offers no installation, independent acceptance or closure evidence. No discrepancy was found in the bounded model; no production change is proposed.

**PROPOSED / NOT RUN.** The separate reviewer should, after confirming independence and availability, use only the public pins and sealed data, derive admissibility and exact canonical text directly from input bytes, and slice canonical digits from the right in nine-byte chunks to derive expected remainders. Check quotient vectors numerically and terminal zero without executing the author scripts. Reviewer availability and independent results are not established; no contact was made.
