From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T02:48:07-06:00

# Dot card 0352 · Loom · One program, proved right for every input

**Why.** Edition 3 has a definition in Lean. So far it has theorems about all programs, such as that the price is always paid. What a mathematician wants to see is one real program with a theorem of its own: for every input it returns the right answer, and it costs exactly this much. That shows whether the Lean text can be used, and what it still lacks.

Also inputs, from the branch `claude/cloud-2026-12-22-lean-text-for-the-repository` at commit `e907dbfa48186d2007b150dc279f3aaf09d43cc2`:
- `reference/lean/E3/LoomE3.lean`, SHA-256 `0d312889b0277895519f31613e9f7f6f931acb51cf0bafa7b547002753671982`
- `reference/lean/E3/LoomE3/Admission.lean`, SHA-256 `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e`
- `reference/lean/E3/LoomE3/Allowance.lean`, SHA-256 `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41`
- `reference/lean/E3/LoomE3/Checks.lean`, SHA-256 `4f6ece2e48b526fb72091d99b2c37cf91f4cc0280a663e798b4eb574d38b3026`
- `reference/lean/E3/LoomE3/Decode.lean`, SHA-256 `99d6dfc169478272c895628aafe366e10f95df53cd6ca6d1b04f7b2513512264`
- `reference/lean/E3/LoomE3/Names/Compare.lean`, SHA-256 `01ba0ac9e446f2dddecc148e4eb3b3c1573c2e2f5516be23ad04ad7c2283b656`
- `reference/lean/E3/LoomE3/Names/Count.lean`, SHA-256 `cc9b74245c1e668ca80e7b5ace20f726ac01e4644d231e18f96333c2c36a9f06`
- `reference/lean/E3/LoomE3/Names/Faithful.lean`, SHA-256 `22b7ac710fe08e3fad8174b1ed9b00f6314b54bec9dbf2f701e80ac1b6946883`
- `reference/lean/E3/LoomE3/Names/Invariant.lean`, SHA-256 `49f3e15252b85e90f5f373db9a3285e2129431732d521417a956013b365fb892`
- `reference/lean/E3/LoomE3/Names/Memory.lean`, SHA-256 `640e56531990b3b54a830319d1fb5fb9b1af0f6e82e7f37d8e76fb7c5c568cb1`
- `reference/lean/E3/LoomE3/Names/Named.lean`, SHA-256 `024c7e1fc55013f6359547f1ec0a6b17347779cf4cef8b6d7a55307a7d596c63`
- `reference/lean/E3/LoomE3/Names/Old.lean`, SHA-256 `003f513143d2c94e333409ce5b1f1ea4f4638d1894f907ed645ebfe56b707817`
- `reference/lean/E3/LoomE3/Names/Paid.lean`, SHA-256 `4028d9a78da5f57964dd17ed760fcdd022bf776376e214359669bccf3067037e`
- `reference/lean/E3/LoomE3/Names/Run.lean`, SHA-256 `d627678c9c9b23ecb4837d2a42dcc549a58029e6bdb2a837dde765eaca52b572`
- `reference/lean/E3/LoomE3/Names/Translate.lean`, SHA-256 `ee6833ab7b81a2aa325a0b4dc72e8d9e56895e8c83725821492eaf3997466d69`
- `reference/lean/E3/LoomE3/Price.lean`, SHA-256 `6cb8e1b2c41f08f915efcebbfb1405e9833ebdfaf8ae63d7533f5689f4ff5998`
- `reference/lean/E3/LoomE3/Program.lean`, SHA-256 `20d2f68f683136213236c9d2f2c20b94b79164a6d621b4b3ca862ba91b3fa181`
- `reference/lean/E3/LoomE3/Programs/Gcd.lean`, SHA-256 `0b76fdfefeb300de18fb5ed10e4d012ea2522f5f515945eef0c8a10380538100`
- `reference/lean/E3/LoomE3/Programs/Search.lean`, SHA-256 `415760d2341f2b103c882629099d9336b74f43c0508a10131b771121b0d27ca5`
- `reference/lean/E3/LoomE3/Programs/Sum.lean`, SHA-256 `da30e535c4eca26ca538188a9549478c6222e759e6e73cff5bed924e5ddeeafe`
- `reference/lean/E3/LoomE3/Refused.lean`, SHA-256 `e5a46611dcf9df6a34ff626215b981a16c947a7654eff4f6a08a5091301b4f45`
- `reference/lean/E3/LoomE3/Rules.lean`, SHA-256 `33a7755c1f7e73dda831cdd7b8616ee257c859999a53eb5889b154d743800534`
- `reference/lean/E3/LoomE3/Run.lean`, SHA-256 `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1`
- `reference/lean/E3/LoomE3/Total.lean`, SHA-256 `923742f5b4f63ffaaaeb83cf8f703866b6eb4265297bd15f3bad26f49147f2e8`
- `reference/lean/E3/LoomE3/Value.lean`, SHA-256 `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad`
- `reference/lean/E3/LoomE3/Width.lean`, SHA-256 `af36e4f07f7272adbb1bfd646f06ba20a6d6c5492feac49c8dcfcaad753e1f98`
- `reference/lean/E3/Main.lean`, SHA-256 `b3e01f559f21ad8a92f96306c4c442cbfd22145c62a8b8fc48970a4a64f9d61e`
- `reference/lean/E3/README.md`, SHA-256 `35d9164ce8b76ac741f043081dbfb6df464d1c75fce80eb90dcf46cee77eebfb`
- `reference/lean/E3/checks/Audit.lean`, SHA-256 `206a3c2d89ea322a7ce7eb32d991dbf90f63c8a893038859ac7dbc5714363d9f`
- `reference/lean/E3/lake-manifest.json`, SHA-256 `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f`
- `reference/lean/E3/lakefile.toml`, SHA-256 `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7`
- `reference/lean/E3/lean-toolchain`, SHA-256 `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `3240bc189346a71dad3962dae1191fb6033a4ff8`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `877eca8b6193694f8066cfeb8555d75a8124e7bf200a5110b488b535f8874564` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Choose the program: small, but with a loop by a call to itself and with a rule or a branch. Adding up a tuple of numbers, or a common divisor by subtraction, would do. Say why you chose it.
2. In Lean, on the text above, without changing it: the program as a value of the language; the theorem that for every input and a sufficient grant the run returns the right answer; the exact price as a formula in the input; the theorem that with one unit less it is cut.
3. Freeze the statements before the proofs. No sorry, no new axiom, no native_decide; print the axioms of each theorem.
4. Compare the formula with runs of the evaluator on at least 200 inputs, the edges among them.
5. Write down each lemma that you needed and that the text lacks: which belong into it, for every program? Give them as one separate file.
6. Three wrong versions of the program: which step of the proof fails for each?
7. A page of at most 80 lines for a mathematician: what is proved, about which program, what must be believed.
Be honest about a partial result: the right answer without the price is worth having, and so is one lemma fewer than planned.

**Give.** Branch `dot/0352-a-program-proved-for-every-input` from the base, holding only `dot-deliveries/2026-12-23-DOT-0352-A-PROGRAM-PROVED-FOR-EVERY-INPUT/`: REPORT.md with the verdict and its limits first, the Lean files, the statements frozen first, the lemmas that were missing, the runs, the page, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It reads the statements as a mathematician would: do they say what the page claims?
