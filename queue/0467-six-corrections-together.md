From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T13:23:27-06:00

# Dot card 0467 · Loom · The corrections of six deliveries, together

**Why.** The same reader gives a list of small corrections, most as patches. A delivered folder stays as it is; make one new delivery that says what is corrected.

Also inputs, from the branch `claude/cloud-2026-12-23-six-results` at commit `8f10638d8d19d6402d1cd690ddad5409572d8261`:
- `cloud-deliveries/2026-12-23-six-results/REPORT.md`, SHA-256 `062a1e54b72a6d42e27779c6715ba42b2cadf065e979cc94e5600c51424f57b0`
- `cloud-deliveries/2026-12-23-six-results/certs/NOTES.md`, SHA-256 `0e47866d654aa6ba33910c7ab67835ce064f89b174e705684f524e0d88c15613`
- `cloud-deliveries/2026-12-23-six-results/certs/domain.patch`, SHA-256 `4d4cb2733ce0a30891da86a32eb57d3495f5d3a0c2bb66f9a21f3cf52394ced6`
- `cloud-deliveries/2026-12-23-six-results/colour/NOTES.md`, SHA-256 `d1e926c31d5c44ff88789ab142f6258593b08f6177a81d25a0bf4473c57f9f78`
- `cloud-deliveries/2026-12-23-six-results/colour/fix.diff`, SHA-256 `e2df97421320c1e896030afecfc8a030240692f10c21753041bfe52e27151575`
- `cloud-deliveries/2026-12-23-six-results/digits/NOTES.md`, SHA-256 `864981084b05f0eab5bc4391484a1b4729f5a0609939e8665af2ab9e58389a6a`
- `cloud-deliveries/2026-12-23-six-results/digits/scale-zero.patch`, SHA-256 `57918942116d1ad9ab9aa0061ec392dae1e8505071647e79b117c789cdc95673`
- `cloud-deliveries/2026-12-23-six-results/digits/words.patch`, SHA-256 `8e063a80c33233101f388c1bf8cd9dd49e5e615829ececa0a23b96f4958362da`
- `cloud-deliveries/2026-12-23-six-results/large/0423.diff`, SHA-256 `ef81bcc1e1bf3b7a9b27a5d65ea1ffec7316caa0cca684572b87a5ed3aae2925`
- `cloud-deliveries/2026-12-23-six-results/large/0426.diff`, SHA-256 `4d10d054d532545ae78266abcb2b03c854600cb75de84eb99a1a95b5726c23eb`
- `cloud-deliveries/2026-12-23-six-results/large/NOTES.md`, SHA-256 `cf6864e84e3703522e1d6676df7fe7d7d24591eb0ed4d768f69fa0498775a239`
- `cloud-deliveries/2026-12-23-six-results/lean/1-whole.patch`, SHA-256 `45a6f34f9e69728c91b27b2eaad6767ea71c139750c197a3e949be074653947c`
- `cloud-deliveries/2026-12-23-six-results/lean/2-text.patch`, SHA-256 `86749a68b2a6c112b6d07b8e1448d062819c7acb2998a261361e627964954603`
- `cloud-deliveries/2026-12-23-six-results/lean/NOTES.md`, SHA-256 `ea05e998607a815a3507ecb49e3ba92346e85f55622f31820fb86f0c425680f8`
- `cloud-deliveries/2026-12-23-six-results/struct/NOTES.md`, SHA-256 `a6a39cea3db919c98b8282a187bb1f53e96f4c944e6edc41cb0af4c755ef2e47`
- `cloud-deliveries/2026-12-23-six-results/struct/fix.patch`, SHA-256 `dd78ffddd08ab3a97a2aa580e49828f806c0800696d60230080dbf37b42c68ac`

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean may use 8 GB.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `970346088427806ed61e5c1767948a78384a4286`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/lean/E3/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3/CHOICES.md` | `ce974b62f3f66621e57d005814fa69e162125b0d0ff0ba00ad4e24e457acd570` | LoomLang at the base |
| `reference/lean/E3/LoomE3.lean` | `a144d45f1da701ad9c6446847d1178425c36edee44a290806b82ce3b5ec01350` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Admission.lean` | `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Allowance.lean` | `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Checks.lean` | `c050121134fd562e9ef54e6144d80036dfbac9f116116994a4144e8551f8a752` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Decode.lean` | `48818c67cf754d8e1bfb680aabe1fb0f91750e00157220bb0d8c45029bde784c` | LoomLang at the base |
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
| `reference/lean/E3/LoomE3/Programs/Gcd.lean` | `112e23d7079fca6199335bdcc313431c583043a0cfa6095f7b0306414f73434d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Lemmas.lean` | `3ecf2ba65baaa57769c75ec88815cc2ef797df345bf52014c547b328e37fa58b` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Parity.lean` | `6e2bf2f26e04a20ec778fc0b9cde47a54c645f807d46510be25ed45369e61665` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/ParityWrong.lean` | `f435c4568745553e6ca003a81612f0dfa7fe9252743d2062f942b2e7faba0deb` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Search.lean` | `fc88e7f1b953b5123bddaadb4ad0c610052fe9fa19f7cd131b4a1053f5db503c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Sum.lean` | `8d50ed8b29d09f57a1573de6fba9a30162d54640ea1acee09887993fab07fd0d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSum.lean` | `af9cf3529f994d9cefc0b5ca83b7da1e2d42d1d5eeffa84f1d23dae8ae0445a5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSumWrong.lean` | `e0dc563242afea4fd510902b547f79188157a1eb2b86d89af01e16a3ba3762b3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Refused.lean` | `9985c793354ad65a2712b198deb81ece749171d3bb8b5135528080b42c6641e3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Rules.lean` | `88f03ee9c1e485c35dc9d39816683bb4f6e6b8870130d96c6317e90544f62020` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Run.lean` | `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Total.lean` | `dea23c5d733f276646dee31e708a9082ab3241076ab3e3223b3b7e444619821e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Value.lean` | `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Width.lean` | `5e01f0c61ce2270d9097c9e6e3d11a5e218e1d472096cf1fea0566460da5b9e4` | LoomLang at the base |
| `reference/lean/E3/Main.lean` | `a73992b76006c16f4caebcbe0d1089df569dbc4b03cf6f1483805e5db4355d05` | LoomLang at the base |
| `reference/lean/E3/README.md` | `8a2252b44c954b5b752e64381d1145fae1e1879fdd54222b3c847d436a1c5b25` | LoomLang at the base |
| `reference/lean/E3/THEOREMS.md` | `4d17bf120892b1d79256b8a0d27bc2e552f2c29b3ecdcebacc6e07423110e423` | LoomLang at the base |
| `reference/lean/E3/checks/Audit.lean` | `4f41f6b7690e82c3ff6881dcd650d7f24e9fafddba1fe793f281521121a8881a` | LoomLang at the base |
| `reference/lean/E3/checks/build.py` | `0088fb3364afacd35191edff0012ec0765d0d9702dc0fef15ce398f3acc0162a` | LoomLang at the base |
| `reference/lean/E3/checks/build_reference.py` | `a40abc8fcd99a13f3f0eb1517fe68744d5490b82b44d89affaf2c80aaf1834d9` | LoomLang at the base |
| `reference/lean/E3/checks/compare.py` | `7929b10a0b87d34b62a095b213469f63bb54785a9bcc5a5b5a145a0c0527cdd4` | LoomLang at the base |
| `reference/lean/E3/checks/expected.jsonl` | `c81bac22bc36fa1fca824cb1e68e93296d903405d1086b6360af5c6560a83a0f` | LoomLang at the base |
| `reference/lean/E3/checks/faults.py` | `52cb350f00e0bf817f08e5e842f96fd8abb7cb0ef660b1b2073ebc7d38e3eed1` | LoomLang at the base |
| `reference/lean/E3/checks/pins.json` | `a2d4f0b93119bd7b520b2f86dea0d6e6e717da34a5d547752f1adca1dc19ef2c` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/programs.jsonl` | `33da788dd627cc6730b79236efc629118fdfafd31fe19697252e3bfa999b4599` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `ebfc1216e1e148e4af5a3236a424f1d3635497555633c3e885455a4ae802d2dc` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `a4178c5f11eb84a9d0602607fb80227240df61fda1b541b0711d85f5b84c543f` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0416-DIGIT-ALGORITHMS-PROVED/OUTPUT_BINDINGS.json` | `df91ecbc3389cd058a48ade98a9062df3cac6b41d9a5400bb610f1a1a26e36fb` | digit algorithms; your branch `dot/0416-digit-algorithms-proved` at `82433860409b398f7415fd80b52cbc88d5db2c5a` |
| `dot-deliveries/2026-12-23-DOT-0420-STEPS-AND-PRICES-PROVED/OUTPUT_BINDINGS.json` | `908267efd8df64483d4008f2853bf41dadc42dc1d70d71992e92b6671e08514f` | their prices; your branch `dot/0420-steps-and-prices-proved` at `edd41e3f7fae5bba7c156c7c40f719038570b695` |
| `dot-deliveries/2026-12-23-DOT-0419-COLOURINGS-WITHOUT-SUMS/OUTPUT_BINDINGS.json` | `3629142d89971c46152cf73ae9541faa0cd6bb2b65a53c13f9c41ecad1fa971e` | colourings; your branch `dot/0419-colourings-without-sums` at `27a071e9e4c4c200e8c59a771a4b17e43fc6883e` |
| `dot-deliveries/2026-12-23-DOT-0426-LARGE-RUNS-FINISHED/OUTPUT_BINDINGS.json` | `3f0eb79b6b74852905802512fd2897e482a9c37c213b6e236ee52c1f1a677037` | large runs; your branch `dot/0426-large-runs-finished` at `f4b3b9662ba65cc802af8a0dbd6c5f8b8e3aae94` |
| `dot-deliveries/2026-12-23-DOT-0427-STRUCTURES-WITH-PRICES/OUTPUT_BINDINGS.json` | `3249849bc1f5f91d37913cc52b629b8b3e171de85d0e064361e7490c76f83a55` | structures; your branch `dot/0427-structures-with-prices` at `7f1836abab1acb8c9c5c20464540a6fb16bcfbd2` |
| `dot-deliveries/2026-12-23-DOT-0444-A-HUNDRED-DIGITS-WITH-A-PROOF/OUTPUT_BINDINGS.json` | `b00ae4a1d455c3a9b24d51944ae65b4ec06205666726090ef18f4b9e43ed53c0` | a hundred digits; your branch `dot/0444-a-hundred-digits-with-a-proof` at `b71bea0879f66aaf5e90d2974e8e6a9b59a996c6` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Each remark of the review: true? Where you disagree, say so with the smallest example. Then the correction, in an erratum for each delivery, with old and new digest.
2. The two parts of a price that were copied and not proved (0416, 0420): prove them, or say in the first line of the theorem list what isn't proved.
3. A short division, dividend smaller than divisor: your row says a + 4 steps, the page and the evaluator charge 2(a + 4). Which steps does an honest count find? Is the page's row right by its own rule? Ten lines for the owner, with the count written out for 5 divided by 9.
4. The tables of 0444 again after scale 0 is refused.
5. For each of the six: one sentence that says no more than is shown, for a page that strangers read.

**Give.** Branch `dot/0467-six-corrections-together` from the base, holding only `dot-deliveries/2026-12-23-DOT-0467-SIX-CORRECTIONS-TOGETHER/`: REPORT.md with the verdict and its limits first, one erratum for each, the proof or the plain statement, the ten lines, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It checks three corrections against the review and one sentence of step 5 against the delivery.
