From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T15:45:35-06:00

# Dot card 0491 · Loom · The smallest solution, proved

**Why.** Program 10 of examples/ and the fourth program of 0488 say yes when a pair is the smallest solution of x² - d·y² = 1. That yes rests on a theorem from the books: every solution comes from the continued fraction of the root of d. The program doesn't check it, and no text of ours proves it.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean 4.34.0 with its core library only, as in reference/lean/E3; it may use 8 GB. A large card; deliver it in parts if you like.

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `8b383d71d886cfed0ec3d2fa8dee54b6d639e105`.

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
| `reference/lean/E3/checks/pins.json` | `ace242798454f13cd8c976e7dd7993c9c89dca4a45962e69355a3c758f2240e0` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/programs.jsonl` | `33da788dd627cc6730b79236efc629118fdfafd31fe19697252e3bfa999b4599` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `ebfc1216e1e148e4af5a3236a424f1d3635497555633c3e885455a4ae802d2dc` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `examples/10-pell-least-solution/README.md` | `ac2a09de3d1bcc3eabe79a1ac73c523616b9896419c9cef2b0f4f07e191d3580` | LoomLang at the base |
| `examples/10-pell-least-solution/answers.json` | `478564b02660000ca99b68934a0e3e93d4c8517f4b9b9aaca1529fc6d7d8c0df` | LoomLang at the base |
| `examples/10-pell-least-solution/input-1.json` | `1043e2f96fb1b131416307fcc51b69e27b3ffc58f9ae90f481787b6f51997031` | LoomLang at the base |
| `examples/10-pell-least-solution/input-2.json` | `170120d9868d740f263a2c48f5dd40ebf5b78e2c8530819f7b7e79c28d944cbf` | LoomLang at the base |
| `examples/10-pell-least-solution/program.json` | `9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0488-FIVE-PROGRAMS-THAT-NEED-THE-SEVEN/OUTPUT_BINDINGS.json` | `ba49a351e972dedcde909bd597ecc99145447dddbb7881053b010a2d38caca8c` | the fourth program: a solution of x² - d·y² = 1 and that it is the smallest; your branch `dot/0488-five-programs-that-need-the-seven` at `dd3e441ae5351a8288161ff5c7a0f5f688706708` |
| `dot-deliveries/2026-12-23-DOT-0465-ACCEPTED-MEANS-PRIME/OUTPUT_BINDINGS.json` | `8af30c972e73209b43763be498ee372fd57619e1b1dbcf124ac77a31ecc9b9f0` | accepted means prime: how you built the mathematics for the prime program; your branch `dot/0465-accepted-means-prime` at `108245a7cf7da2496c9cdf3662e230f558804d28` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. The statement in whole numbers only, without real numbers and without roots: d not a square, the steps of the continued fraction as the program does them, the first step with p² - d·q² = 1. Then: no pair x, y with 0 < y < q solves it. In words first.
2. Is there a proof that avoids the general theorem on best approximations? Look for the shortest one; the program needs only this one consequence.
3. The proof in Lean, without gaps and without new axioms. Which axioms does it rest on?
4. The state of the program's loop as a predicate: what holds before each turn, that each turn keeps it, and what the end says. Exactly the numbers that the program carries.
5. That the loop ends for every d that isn't a square: prove it, or say exactly what is missing and what the program does if its count runs out.
6. What is left between this and "the program said yes, so the pair is the smallest"? A list with the size of each piece.
7. For a mathematician: the whole argument on one page.

**Give.** Branch `dot/0491-the-smallest-solution-proved` from the base, holding only `dot-deliveries/2026-12-23-DOT-0491-THE-SMALLEST-SOLUTION-PROVED/`: REPORT.md with the verdict and its limits first, the statement, the Lean text, the page for a mathematician, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the one page and looks for the step that it can't follow.
