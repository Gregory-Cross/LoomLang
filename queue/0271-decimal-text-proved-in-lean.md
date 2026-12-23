From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-22T19:07:01-06:00

# Dot card 0271 · Loom · Decimal text of a long number, as Lean text

**Why.** Every line of a record contains numbers in decimal. A wrong inner zero in one of them would spoil a comparison without anybody noticing where. Your proof of 0258 passed its review on paper.

**Goal.** One Lean file: the conversion as a function on lists of words, and the theorem that its text denotes the number.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `7bae139e15a710fc57c1136afbb8a795c8b267cc`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/runtime/a1_nat.c` | `a7b07880d2c5f7db76d2a85bab48f07f25325869a2ee5259df676060c84a643f` | LoomLang at the base |
| `compiler/m2/runtime/a1_nat.h` | `381afb5213319da6090d0dc65baa7988ee2bcf5b3c591bef2bfc3575182b323a` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0258-LONG-NUMBERS-TO-DECIMAL-TEXT/PROOF.md` | `432158d47d2ebd8896c911e0561b9d5c61885804f0295b7930d79186561070bf` | your proof of 0258; your branch `dot/0258-long-numbers-to-decimal-text` at `dac04b23f86ae90ccc66041508af6196143fc6af` |
| `dot-deliveries/2026-12-22-DOT-0250-MULTIPLICATION-PROVED-IN-LEAN/HANDOFF.md` | `4f6e29a751cb843004dab9222adaa9abc91083b600bb3f5bbe161e93ac575d92` | the form that this card continues; your branch `dot/0250-multiplication-proved-in-lean` at `7d64f9fc012799f0ab2d03e772e8fae4a374b5e1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Lean 4, core only, no library. You can't compile: short steps, named hypotheses, a second way as a comment wherever you are unsure. Use the definitions of 0250 for words and values, copied so that the file stands alone.
2. Reading a text of decimal digits as a number, and the canonical form: no zero in front, zero as one digit.
3. Division of a list of words by 10^9 with its remainder, the groups of nine digits, the first group.
4. The theorems: the text read back gives the number; the text is canonical; two numbers have the same text only if they are equal; the bound for the number of digits.
5. Two or three sentences for a human beside each theorem, and ten small calculations that Lean checks by computing, among them a power of ten and its two neighbours.
6. The bounds that a C text needs for its 64-bit values, each as a theorem.

**Give.** Branch `dot/0271-decimal-text-proved-in-lean` from the base, holding only `dot-deliveries/2026-12-22-DOT-0271-DECIMAL-TEXT-PROVED-IN-LEAN/`: REPORT.md with the verdict and its limits first, the Lean file, the human reading, the facts taken from the core, the uncertain places, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It compiles the file, repairs notation only, and lists what Lean says the theorems assume.
