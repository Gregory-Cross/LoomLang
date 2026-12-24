From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T22:28:54-06:00

# Dot card 0548 · Loom · Twice the number: the place where it could fail

**Why.** You showed that a number that breaks the doubling law with excess E has at most 2E + 4 digits, and nothing breaks it up to E = 10. Without subtraction it breaks at 191. So the law either holds for a reason that uses subtraction, or it fails somewhere that a search can reach.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean 4.34.0 with its core library only. No axiom beyond propext, Classical.choice and Quot.sound, no sorry.


**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`.

| Input | SHA-256 | Where |
|---|---|---|
| `examples/01-add-and-budget/README.md` | `f831137769a03237550c38fc0ddc9cd2a40feebad44e91d0c66d6eec90fa6cda` | LoomLang at the base |
| `examples/01-add-and-budget/answers.json` | `6e8413830763f7046007ea8b01c9643ce4a7ab2df1b25ceb27c14e691862af2c` | LoomLang at the base |
| `examples/01-add-and-budget/input-1.json` | `03d58d25bd91c1a99eb1c94b6506131521d597dd2ecea3a893624005c0938f2b` | LoomLang at the base |
| `examples/01-add-and-budget/input-2.json` | `0eac27d03ae0d0efded037c60ec45750e7985d5f6e085d6d93faaf02581fe50d` | LoomLang at the base |
| `examples/01-add-and-budget/program.json` | `e8efcc5e3bfdddfa9f61f646c356cf286a80195b494db793a31c3573a805ed76` | LoomLang at the base |
| `examples/02-larger-number/README.md` | `1518d8bdffc0e4e78addc88d1c517acbab55ab2d56a6a80c8a92e1f7b5aace7a` | LoomLang at the base |
| `examples/02-larger-number/answers.json` | `b30546ff89576dbb26fb12174a687ad1856dc9cd3461e638bf0709a998872461` | LoomLang at the base |
| `examples/02-larger-number/input-1.json` | `b81d20b0dac54d55aef25a722de9066a461f09704685e86f80bb32066a0dce14` | LoomLang at the base |
| `examples/02-larger-number/input-2.json` | `17fbe21ee3ec7204161c5761f1f73b42d65a2d8064480de997b9bcc65b023b10` | LoomLang at the base |
| `examples/02-larger-number/program.json` | `d58eaf2545ca3e0ab6faa4e2ca3293b47e8a9402f622dbfdfef430a44745b6e0` | LoomLang at the base |
| `examples/03-recursive-sum/README.md` | `3298a89190912db8c89b3a2076ec157c93c59ff4c8d019ce248e9dd823fe1d66` | LoomLang at the base |
| `examples/03-recursive-sum/answers.json` | `bdd784b389f16313201332b4b1055b9ba0333b5361fe3419eb555a1168d280d5` | LoomLang at the base |
| `examples/03-recursive-sum/input-1.json` | `592e97fda33ac26b4007e8d96abbd74f93d011fe9280c4bb1bb5337871df8f60` | LoomLang at the base |
| `examples/03-recursive-sum/input-2.json` | `1ef507c898a3fc3e0354d9229f29b27a99000b3c756f0d2b57f910fe814b7914` | LoomLang at the base |
| `examples/03-recursive-sum/program.json` | `d0ea1c4129890a88a489e905957acea30682fbcfd65996342a003b953ce29c40` | LoomLang at the base |
| `examples/04-tuple-sum/README.md` | `bace3a65d20fe714cbb2f3d0e00fb355bb714a084b81867a6d2b2e3055721224` | LoomLang at the base |
| `examples/04-tuple-sum/answers.json` | `2dc9082c1d7e84bc37a8f8af37f65ffc997efbf1e7d3e0bfcaa56f13239e5454` | LoomLang at the base |
| `examples/04-tuple-sum/input-1.json` | `2d2a94ae7325edfc183e2a444bb763114c91f82c2313377692967235e0ac2a2d` | LoomLang at the base |
| `examples/04-tuple-sum/input-2.json` | `e70c09c820063357da98010ff79615802c2ca370e10b0acc9f1a8ecb39247f3c` | LoomLang at the base |
| `examples/04-tuple-sum/program.json` | `c31ac5645db392dd7be2f531c84053a834ddcb2397c4715e025f53ae9f4cf838` | LoomLang at the base |
| `examples/05-first-rule/README.md` | `835ffb45e4ead993d4255eb6b77b01deb548421662c55984b14a9662c2994f0c` | LoomLang at the base |
| `examples/05-first-rule/answers.json` | `974c31f42e400d8a9fa11c9cbf6ca577a168af10f3b8b3c3912966f9b1cf7cf9` | LoomLang at the base |
| `examples/05-first-rule/input-1.json` | `48f592deb5494e2101c8273a592ffedba8907c1ffb5e4df7df79e56675295ee5` | LoomLang at the base |
| `examples/05-first-rule/input-2.json` | `eed9aef4f8c405189fd9028a98c3ab27d6fb966ef21421f59db2ce9da009bb85` | LoomLang at the base |
| `examples/05-first-rule/program.json` | `387cfb8d9a0658ee680c6af0d3b988029bd3fbb3216d58a33009cc42d1173536` | LoomLang at the base |
| `examples/06-check-a-double/README.md` | `1999ee3a697331179921a204404c9cee43cb7b2963721abe3cb016b94f92a055` | LoomLang at the base |
| `examples/06-check-a-double/answers.json` | `8deec97e0de1f6c806f81f32151f1a8b721fe4fea00f0f1d7d4c8358aa14a712` | LoomLang at the base |
| `examples/06-check-a-double/input-1.json` | `2e56a09aaa983e7dfd2e88bfa9308cceb60cc96eacd9519280e400f1338bf13d` | LoomLang at the base |
| `examples/06-check-a-double/input-2.json` | `52156ec2e2f836c4385dfb66c35c207c3bafc14a6866ea72771533318ccec52d` | LoomLang at the base |
| `examples/06-check-a-double/program.json` | `65bd9a8baf2218556d93c015e39999276471d29bf61a367f11eee94e5b665468` | LoomLang at the base |
| `examples/07-exact-difference/README.md` | `252d96a156515dbb78f648aec1caee143c5dd4901878746172932e55995d141f` | LoomLang at the base |
| `examples/07-exact-difference/answers.json` | `0b57b84f2687b07372c02cc1a8e991f4634f504fbc7f34fc68a94747c1b15d65` | LoomLang at the base |
| `examples/07-exact-difference/input-1.json` | `74b93bb65c0ac6de5d46fcd2d5d7cb882e448265eefea1b6495db60322f69e4b` | LoomLang at the base |
| `examples/07-exact-difference/input-2.json` | `81a173a80c2f3770018493fe1208b53223da67d4b578db212ae2b8a2764dbf2c` | LoomLang at the base |
| `examples/07-exact-difference/program.json` | `ace28d4c6c9148d6f5ae1d5b65c089f28cfacb8ae2a40f1b142836c7a13eced9` | LoomLang at the base |
| `examples/08-prime-proof-tree/README.md` | `8b51231b4f5ec40dc8c77dd4788bafc9025d71f775483b285a0220fa879df8ab` | LoomLang at the base |
| `examples/08-prime-proof-tree/answers.json` | `19a2d68ba4460333cdc38b07361cb8608ba92ba4e4bca9ad59f17d887dd509e4` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-1.json` | `d38891e8a01a7172f7d89279296051be638762f54839792ebc4e967118676102` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-2.json` | `2715e6718fcc55a09de00d7c432217216097f91786bdc70c3223e019b8b614dc` | LoomLang at the base |
| `examples/08-prime-proof-tree/program.json` | `adea129385bf4533a03345c9d562f4dadf60c1c510e0c8c33280a809f1ccfd5c` | LoomLang at the base |
| `examples/09-shortest-walk/README.md` | `5675f3bbf458490e2c55a74099c9018f7122c29a39e645148a8a43145c3e2eb9` | LoomLang at the base |
| `examples/09-shortest-walk/answers.json` | `63e01315c5d404543e50cef4f3f72b5fe48590becede7c8603907e64d632757c` | LoomLang at the base |
| `examples/09-shortest-walk/input-1.json` | `fd93d1f09b70e5999380d834dba96641d0e156158f9dd8e152436378781d8ebb` | LoomLang at the base |
| `examples/09-shortest-walk/input-2.json` | `4f7f1f65af2330e60f667978a3ccb5a48ef416f5636b7552291feb19ad07d206` | LoomLang at the base |
| `examples/09-shortest-walk/program.json` | `1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250` | LoomLang at the base |
| `examples/10-pell-least-solution/README.md` | `ac2a09de3d1bcc3eabe79a1ac73c523616b9896419c9cef2b0f4f07e191d3580` | LoomLang at the base |
| `examples/10-pell-least-solution/answers.json` | `478564b02660000ca99b68934a0e3e93d4c8517f4b9b9aaca1529fc6d7d8c0df` | LoomLang at the base |
| `examples/10-pell-least-solution/input-1.json` | `1043e2f96fb1b131416307fcc51b69e27b3ffc58f9ae90f481787b6f51997031` | LoomLang at the base |
| `examples/10-pell-least-solution/input-2.json` | `170120d9868d740f263a2c48f5dd40ebf5b78e2c8530819f7b7e79c28d944cbf` | LoomLang at the base |
| `examples/10-pell-least-solution/program.json` | `9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963` | LoomLang at the base |
| `examples/11-planar-triangle/README.md` | `373ce578a49efbf67b8a084dfd99d897819c6d0a9a2724d78d92e6a2b01349f7` | LoomLang at the base |
| `examples/11-planar-triangle/answers.json` | `be347a69bd9a3b8eb6def1f59e23f8bf118d06f7b8d1f434a269da71eeec1b4d` | LoomLang at the base |
| `examples/11-planar-triangle/input-1.json` | `9d945226e12233af70aff2a39b2b6781cb2a17e2b8e726926b1896c947a9383f` | LoomLang at the base |
| `examples/11-planar-triangle/input-2.json` | `3dd16cb4aff3898557f832c5ba724c0c5f27d8bd72e4656711e8d5354d722e4c` | LoomLang at the base |
| `examples/11-planar-triangle/program.json` | `468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf` | LoomLang at the base |
| `examples/12-irreducible-polynomial/README.md` | `ec8058558ab8a47d4fa5ccd445d2bc2ca173b3336c41ce8c3dbd440daf40f929` | LoomLang at the base |
| `examples/12-irreducible-polynomial/answers.json` | `b1ea606abddcf6ee1f03565dc37cacb2de998d9509d063071b2d4bf0b6f2fded` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-1.json` | `b460962ee6fbeb55b198f245e4bd1eb44541c6d53f372d79e9cd92d0902ce01c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-2.json` | `c661eeba27daa7d936d8f0f106acac1bfa209b01aaa75004ee65e9028e0b277c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/program.json` | `16086566cfa0ddadef93c8da3528cf67cc61d2853a246b70ed7eff6fe62e62d5` | LoomLang at the base |
| `examples/13-code-distance/README.md` | `61c0c45f10a2c67c06d770af99095b03feb68184557d71a85c485c4e5491a036` | LoomLang at the base |
| `examples/13-code-distance/answers.json` | `ec7517acf29fd9325f9be0c76e3d987c1b4ca9085397f09c4295608443766550` | LoomLang at the base |
| `examples/13-code-distance/input-1.json` | `d9c335b705ca0c1681419ec737da3c4d9e83de881467437df0c5b31ef44f6107` | LoomLang at the base |
| `examples/13-code-distance/input-2.json` | `ab67fd7395ceab443d995369238cb7e0d678799135dbedeca9cd7379f9bf2dba` | LoomLang at the base |
| `examples/13-code-distance/program.json` | `239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6` | LoomLang at the base |
| `examples/README.md` | `062cbda5de55e4c04a9d999cb87563de03bb5d0ec8e7a6c9cc836fb42c84b5f5` | LoomLang at the base |
| `examples/catalogue.json` | `40fe8abf0b80bcde60458f4d042e367717eb3685d198dd5f8883d4e380a5013d` | LoomLang at the base |
| `examples/run.py` | `ffd6acac3e99c64a17fa4b2efb2160b13869ce3457e5d1025cb8b7d1570353ab` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E2/EDITION.md` | `83746ba221b156b44f9e591b15d6c53b97210c37a5601c843c1ffe122670723e` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-23-DOT-0539-TWICE-THE-NUMBER/OUTPUT_BINDINGS.json` | `cb71547d88d43a32c64fcc5cf32e40eb6b038ef038312dada46d09e4ba55e0f4` | your proof up to excess 10; your branch `dot/0539-twice-the-number` at `da8c04d4678e506935c596bd1507985675f48778` |
| `dot-deliveries/2026-12-23-DOT-0531-DOES-DOUBLING-COST-ONE-DOUBLING/OUTPUT_BINDINGS.json` | `d59187aff2784a1b8ced7bfb28fdfaff69012c690437a1ac262d1413d73a24d5` | the first 392 pairs and the price of a number; your branch `dot/0531-does-doubling-cost-one-doubling` at `e65733232c9cbabb99102ae08381c240ce92ea08` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Look at the failure at 191 closely: why is a detour cheaper there, and what exactly does subtraction repair? Put it into a lemma, if it is one.
2. Try the reason in general: from a cheapest program for 2n make one for n that saves enough. List each case where this fails, with its smallest example.
3. The search for excess 11 and 12, with two programs that share no code, a limit of memory set beforehand, and an honest word where it stops.
4. Sharpen the bound 2E + 4: the numbers with the greatest width for their excess, for E up to 10. Which pattern do they follow?
5. Other multipliers: is C(3n) = C(n) + something regular, or C(2n + 1)? A table up to 500 and a conjecture, or none.
6. If you find a counterexample: the program for it, run on the evaluator, with its price; and the cheapest for half of it.
7. The finite part in Lean: one checked statement 'for all n up to N', with a certificate that is checked and not searched.

**Give.** Branch `dot/0548-where-doubling-could-fail` from the base, holding only `dot-deliveries/2026-12-23-DOT-0548-WHERE-DOUBLING-COULD-FAIL/`: REPORT.md with the verdict and its limits first, the lemma from 191, how far the search went, the table of 5, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the definition of the price only and tries to break the law by hand for numbers of ten to fourteen digits.
