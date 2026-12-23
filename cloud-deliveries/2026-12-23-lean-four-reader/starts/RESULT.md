# The seven later operations: Lean e4run beside the OCaml evaluator

INFERENCE from the runs named here, unless marked. **No difference in 5,468 starts of our own, both observers.**
## The two programs
- OCaml: sources of 1c991f7bdef09df5be6f1f88a443ec2d409f3684, then 1-bitwise, 1-pins, 2-mul-and-divmod, 2-pins (branch cloud-2026-12-23-seven-in-todays-evaluator, 03895b49) and combined-final.patch (branch dot/0472, e32f5a54).
  All five apply without a message. On the stated base f2d9b048 they give the same evaluator sources (only README and a quickstart script differ), so the base makes no difference here.
- Built with that delivery's build.py, unlocked, OCaml 4.14.1 (Ubuntu package 4.14.1-1ubuntu1).
- program.ml after the patches: 7e34f2b1c919e56797321e5db61cd127d0884212000c9811990b117e6fa5c392
- OCaml binary: 33ca98da2af4875ce343ec51c5815f23c7e851eee90d31a72c6554d9b74a0477
- Lean binary, built by the card's giver, not by us: 23e83da496fa203598a6e3db36e0adc6cb43052e48cb102e255f630aef663596
## The starts
- starts.jsonl (here as .gz), 5,468 distinct documents, SHA-256 of the unpacked file: e9d4b97a9ce5c89b4238a5e7102940bcaa181f1abc37af05ac0e361f4b65ad59. gen.py writes the same bytes again.
- Frozen at 2026-12-23T22:05:14Z before the comparison. A first list, frozen at 22:04:18Z (90b095e8...), was dropped after a few single starts had been run: gen.py wrote get in a form that both readers refuse. Only that form was changed.
- Operands were chosen without the author's list; two of its first lines (a shift and an and of 22 and 1) had been seen as examples of the form.
- Allowances come from a price model of our own in gen.py. 926 starts are made to be paid exactly: all 926 end with 0 and 0 left on both sides.
## Compared

Every committed event (place, row, work, construction, balances, operands, names, keys, the two parts of a division), the end with result and reads, refusal axis, phase, request, deficits and bounds of the width, the sample of linked-exact, and the digits read by size pass and emission. cmp.py has its own cut of the records.

| Outcome (events or stops) | and | or | xor | shl | shr | mul | divmod |
|---|---:|---:|---:|---:|---:|---:|---:|
| committed on two numbers | 298 | 252 | 362 | 258 | 370 | 310 | 883 |
| refused for work, with a price | 129 | 137 | 134 | 305 | 238 | 128 | 279 |
| refused without a price | - | - | - | 221 | - | - | - |
| refused for construction | 94 | 105 | 102 | 96 | 154 | 97 | 229 |
| stopped before the quote | 47 | 45 | 54 | 59 | 43 | 55 | 99 |
| stopped at hold | 47 | 45 | 52 | 57 | 56 | 53 | 114 |
| stopped at commit | 62 | 60 | 69 | 62 | 70 | 70 | 138 |
| wrong kind, paid | 66 | 32 | 32 | 47 | 32 | 120 | 32 |
| wrong kind, refused for work | 27 | 27 | 27 | 32 | 27 | 32 | 27 |
| starts refused before entry | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| linked-exact only refused (visit 0) | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
- An event stopped at commit is also counted as committed or paid; the stops include wrong kinds.
- divmod rows committed: 507 funded, 277 short, 99 by zero; 46 of the 99 with no zero in the pool.
- Border of the shift without a price: b = bits(W)+1 with a price 113 times, b = bits(W)+2 without one 116 times.
- 169 more starts are refused at another event (a read, a get, a sum) before or after the operation.
- 29,578 events in all, 3,891 of them with digit ranges; all eight sweeps occur.
- Widest operands: 1,024 digits; shifts by amounts of up to 1,000 digits (refused).

**Differences found: none.** So there is no smallest failing start and no side to weigh against the page.
## Faults planted (each in a copy of the OCaml evaluator, all starts, against the same Lean program)

| Fault | Starts reported | Shortest such start (Lean / OCaml) |
|---|---:|---|
| price: far shr one step dearer | 405 | shr-border-25-none, deficit 26 / 27 |
| price: and, or, xor one step dearer only above 1,000 digits | 66 | and-wide-18-work, deficit 1 / 2 |
| digits: size pass of and starts at the wider operand | 267 | and-border-5-cons, first digit 0 / 1 |
| names: remainder numbered before the quotient | 656 | divmod-border-6-exact, name 1 / 2 |
| bound: greatest width of xor at equal widths, a for a-1 | 37 | xor-border-6-work, deficit 0 / open |
| rule of the shift without a price moved by one | 116 | shl-amount-8, no price / 44 |

6 of 6 reported. plant.py makes them; it expects the folder layout of our scratch.
## NOT RUN
- The gap inside a set of widths (shl and mul with a one-digit operand): e4run prints only the two ends.
- All other parts of a record that e4run does not print (binding lists, headers, step fields such as R, T, gamma).
- The probe build, the locked build (pins), the Windows image, the source gate; the evaluator's limit of 8,000,000 digits.
- Paid shifts above 1,023 places; operands above 1,024 digits on a paid row.
- Several grounds before entry; b8 and older profiles, but for one refusal per operation under a3b-pair.
- Whether e4run is built from the text under review: only the binary's digest was recorded.
- A check against the page's own table by a third side: our price model was read from the author's table of operations, not the page.
