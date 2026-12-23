From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T06:57:48-06:00

# Dot card 0399 · Loom · A reader for two patches of the Lean text

**Why.** Edition 3 is also written in Lean, and since this morning that text is in the public repository. Two programs were proved right in it. The reviewer of these proofs proposed two patches: `lean-text.patch` adds a definition `Behaves` to the text itself, and `proved-general.patch` states the two results with it, so that they speak of any run and not only of one way of running. The reviewer wrote them, so somebody else must read them. You are that reader.

Also inputs, from the branch `claude/cloud-2026-12-23-pages-and-proofs-review` at commit `3ad7b2a553825c977e50e6ac22f592fbb75034b8`:
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/OWN-WORDS.md`, SHA-256 `ddb4534506a170f5e9ab635cb16518663638e7a1adc4f48acd0f3f4835e95806`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/PAGE.patch`, SHA-256 `bf60c706f9218826849b73f3426c3b73b6fdc80c8d45823acd7a3db3adc07782`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/PROOFS-REVIEW.md`, SHA-256 `9fd00412fe4c962ea465ca57ea6ab9b62c6a5ebf7e5b10c8bd35ac3f73619b9c`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/checks/Dump.lean`, SHA-256 `aa1e4abfb8e3268832a801a59d73617131be7ff7dcd4af7ac160ac5a7617d173`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/checks/Trust.lean`, SHA-256 `fbda7cf50cbe486f5daecb7eef4c95c96f10f399feba79616ff14f62c0e6d2f0`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/checks/plant.lean`, SHA-256 `e089665eb3939b11fcde2524fb8ee1c97ce8b0c1efd82bba0213aa0079cba647`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/checks/unchecked.lean`, SHA-256 `dcee44b9171b896cae4b5c3fc01c134710593504f5d09840b28ad5b6ae56dd1c`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/lean-text.patch`, SHA-256 `5a1eedb58151f125c2fa84cb8d990fbe1513841810152b17a031ea320fbd2258`
- `cloud-deliveries/2026-12-23-pages-and-proofs-review/part-two/proved-general.patch`, SHA-256 `72b5865dbbbe87925b5f7b535c8826bb96a642d99beea43bba8a884188403d50`

Every file listed in an OUTPUT_BINDINGS.json of the table is an input of this card too, at the commit given there.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `dcb7e1195994d6e46c964d49a40f652890a6df68`.

| Input | SHA-256 | Where |
|---|---|---|
| `compiler/m2/editions/E3/EDITION.md` | `0d06909f3306e89648616d3568c84b758322f992516e6eadcb997d286a18f561` | LoomLang at the base |
| `reference/lean/E3/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3/CHOICES.md` | `f7759278c95870abef96aabc4aa351710986d851fa9c3efe0b748457d553a406` | LoomLang at the base |
| `reference/lean/E3/LoomE3.lean` | `0d312889b0277895519f31613e9f7f6f931acb51cf0bafa7b547002753671982` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Admission.lean` | `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Allowance.lean` | `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Checks.lean` | `4f6ece2e48b526fb72091d99b2c37cf91f4cc0280a663e798b4eb574d38b3026` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Decode.lean` | `4d46068c787a8674de98a93c68026117f3a2c6d919749c1f465fb8582b19379e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Compare.lean` | `01ba0ac9e446f2dddecc148e4eb3b3c1573c2e2f5516be23ad04ad7c2283b656` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Count.lean` | `cc9b74245c1e668ca80e7b5ace20f726ac01e4644d231e18f96333c2c36a9f06` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Faithful.lean` | `b9aebf2eee0b8ff559856433f1ffe59dca7e24839f61de6825b8935f44e5a5b1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Invariant.lean` | `49f3e15252b85e90f5f373db9a3285e2129431732d521417a956013b365fb892` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Memory.lean` | `4e978dc0aaf1ae64346761fb8ecc41a818aaa26396b7883a538ff122fcdecb77` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Named.lean` | `3fc40bf7acf3387b027c606eaf0c65721d2b722288c967b360ccccded749dd38` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Old.lean` | `65ab8540a3385994d948fb36dcfb8f663b625871f96526573a33453e923de36c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Paid.lean` | `df30b1efa3dd48bfac5d5cb8594bba8549ab91fbe77b0738c4ed059c72661a8d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Run.lean` | `d627678c9c9b23ecb4837d2a42dcc549a58029e6bdb2a837dde765eaca52b572` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Translate.lean` | `ee6833ab7b81a2aa325a0b4dc72e8d9e56895e8c83725821492eaf3997466d69` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Price.lean` | `9164176bb2a1a652e9a1a8e917823f768918bcb950d87f09075f783e1296b21a` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Program.lean` | `20d2f68f683136213236c9d2f2c20b94b79164a6d621b4b3ca862ba91b3fa181` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Gcd.lean` | `0b76fdfefeb300de18fb5ed10e4d012ea2522f5f515945eef0c8a10380538100` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Search.lean` | `415760d2341f2b103c882629099d9336b74f43c0508a10131b771121b0d27ca5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Sum.lean` | `da30e535c4eca26ca538188a9549478c6222e759e6e73cff5bed924e5ddeeafe` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Refused.lean` | `e5a46611dcf9df6a34ff626215b981a16c947a7654eff4f6a08a5091301b4f45` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Rules.lean` | `33a7755c1f7e73dda831cdd7b8616ee257c859999a53eb5889b154d743800534` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Run.lean` | `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Total.lean` | `923742f5b4f63ffaaaeb83cf8f703866b6eb4265297bd15f3bad26f49147f2e8` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Value.lean` | `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Width.lean` | `af36e4f07f7272adbb1bfd646f06ba20a6d6c5492feac49c8dcfcaad753e1f98` | LoomLang at the base |
| `reference/lean/E3/Main.lean` | `b3e01f559f21ad8a92f96306c4c442cbfd22145c62a8b8fc48970a4a64f9d61e` | LoomLang at the base |
| `reference/lean/E3/README.md` | `df77757a63f9c0a2c5e2f3d513ca512504ee45e970083b12db478a77805a292a` | LoomLang at the base |
| `reference/lean/E3/THEOREMS.md` | `cb44c9f6b8e7c810bad6a36c6f967236e5d554b5df19cab0886b62f7099e39c9` | LoomLang at the base |
| `reference/lean/E3/checks/Audit.lean` | `206a3c2d89ea322a7ce7eb32d991dbf90f63c8a893038859ac7dbc5714363d9f` | LoomLang at the base |
| `reference/lean/E3/checks/build.py` | `9769c57139b2941f2c09c735f1e0509ca28619dcf4b2c7a6d2a5163190ac134b` | LoomLang at the base |
| `reference/lean/E3/checks/build_reference.py` | `a40abc8fcd99a13f3f0eb1517fe68744d5490b82b44d89affaf2c80aaf1834d9` | LoomLang at the base |
| `reference/lean/E3/checks/compare.py` | `0ac8889a34600f71999efe19298359241f437b63a9f493129bcf6f7925e3bbef` | LoomLang at the base |
| `reference/lean/E3/checks/expected.jsonl` | `c81bac22bc36fa1fca824cb1e68e93296d903405d1086b6360af5c6560a83a0f` | LoomLang at the base |
| `reference/lean/E3/checks/faults.py` | `f8afdb1171d883289aee27ab60e9002452cb5bec5ce139e232449ce1e75b11f6` | LoomLang at the base |
| `reference/lean/E3/checks/pins.json` | `74fc00029517f7f1850887d01c6e1771bf231bbd0213ac397c60856effd239c9` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `ebfc1216e1e148e4af5a3236a424f1d3635497555633c3e885455a4ae802d2dc` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Before you open the patches: what must a definition say so that "this program behaves so on every input" means for a reader what it says? Write yours down.
2. Do the patches still fit on main? If lines moved, carry them over and say which.
3. `Behaves`: is it what you wrote? Does it cover too small a grant, a stop, a refusal, and a run that never ends? Can a program that is wrong satisfy it? Try with three wrong programs.
4. The two results: do they really say more than before? Which premise is left, and is it one that a visitor would overlook?
5. Build everything. Which axioms does it rest on? Is there a sorry, a native step, or a definition that makes the claim empty?
6. Plant five faults, in the definition, in the programs and in the claims, and see which are noticed.
7. PASS, PASS WITH NITS or RETURN, with corrections as a patch. In ten lines for somebody who doesn't know Lean: what is proved, and what isn't.

**Give.** Branch `dot/0399-a-reader-for-two-proof-patches` from the base, holding only `dot-deliveries/2026-12-23-DOT-0399-A-READER-FOR-TWO-PROOF-PATCHES/`: REPORT.md with the verdict and its limits first, your definition, the review, the runs, the planted faults, the ten lines, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It says in its own words what the first of the two results claims, without your text.
