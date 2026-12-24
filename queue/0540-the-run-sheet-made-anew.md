From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-23T21:18:31-06:00

# Dot card 0540 · Loom · The run sheet: start, record and build kept together

**Why.** The lines of a Loom record don't say to which program and input they belong. The owner has decided on 2026-12-23: a run record is the lines, the exact start document and a small file of fingerprints, the run sheet, together. A first script for the sheet was written in the cloud (patch 16 below). Its second reader sent it back. Make it anew.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

**What the second reader found, word for word** (line numbers are those of patch 16 as applied):

1. SOURCE run_sheet.py:16–19,23–39. A new folder receives a copy. execute reads it into memory, passes those bytes on stdin and redirects stdout to record.jsonl. sheet later reopens both files. The swap control changed x from 13 to 14 after the child received 13. The sheet named 14 and check with replay passed on an unchanged output. Also fits, labels and execute read different snapshots. INFERENCE even a harmless editor can create this mismatch. PROPOSED capture the start once, use those bytes for key, length, stdin, digest and saved copy. Stream stdout into a private file while counting and hashing the bytes captured. Verify staged files against those counts before publishing the sheet last. Check and replay from the same captured inputs. Require exclusive use of the destination during capture. A final reread alone cannot exclude a change and restoration.

2. SOURCE lines 31–38,67–78 and patched quickstart:54–61. An unrelated --build file was accepted. Without it a Python command names the interpreter, contrary to RUN-SHEET:22. A persistent change to the selected file was detected by standalone run. quickstart hashes only after exit. In the isolated publication test a substituted file was recorded as the build. Replay never compares the supplied program with the saved build digest. PROPOSED resolve and launch the same executable path, fingerprint before and after in both callers and refuse publication on disagreement. Remove the arbitrary override or specify a distinct script mode that uses the named script as the actual argument. For a stronger guarantee use a protected immutable launch copy. Path checks alone cannot prove execution. Say “The sheet identifies the file the launcher measured. Replay compares output and exit and may use a different build.”

3. SOURCE RUN-SHEET:30,34,54–58, run_sheet.py:37–39,50–78. Empty exit 3, silent empty exit 2 and one complete event line followed by exit 3 all passed replay. A bad JSON fragment and wrong start label failed. Equal bytes and exit are real observations. “This is a right record” is false for matching failures. The sheet omits stderr and collapses signals to null. E4:15,224,230 distinguishes an exit-0 pre-entry report, a diagnosed refusal and an incomplete run even at exit 2. PROPOSED preserve partial captures as diagnostics, separately report “Output and exit match. Completion and correctness have not been checked.” Never treat incomplete captures as a passed run comparison. Require a whole permitted terminal and successful exit for a completed record. Verify refusal diagnostics at capture or mark refusal unverified. Replace line 30’s last sentence with “Identical start, output, build bytes, observer and recorded exit give identical sheets.” Replace line 34 with “A document refusal writes no lines and exits with 2. Keep its diagnostic. An empty file and exit 2 alone do not establish refusal.”

4. SOURCE labels:50–65 checks batch, start and observer, then selected fields only when start_context exists. The prefix control supplied no context or grant yet received the grant assurance. A missing selection can also compare equal to null via get. JSON duplicate keys in the sheet are rejected, but ordinary row parsing accepts duplicates and a non-object can raise an exception. PROPOSED validate object shapes and field presence, require start_context on private events and structures, allow projection and pre-entry exceptions, reject duplicate keys and report “The labels checked agree. No grant was checked.” when none was compared. Replace RUN-SHEET:5,7’s universal claims with “This guide covers the start documents and lines of editions 3 and 4. The lines alone need not identify the complete program, input or build.” In RECORD:63 replace “That shows that nobody changed the record” with “Agreement shows that the new run produced the same bytes.”

5. SOURCE binary copying, byte hashing, binary stdout and explicit UTF-8 LF sheet serialization preserved Windows CRLF input and output. CRLF in the sheet failed, as did a changed record. Text iteration uses universal newlines and json.loads accepts a final line without LF. Thus the checker does not validate canonical output. A child’s own text translation is outside the wrapper. PROPOSED distinguish exact file fingerprints from line-format validation. If claiming canonical bytes, inspect raw LF, UTF-8 and framing before parsing.

INFERENCE E3 can use a separate sheet without changing frozen lines. P16 edits only visitor files and quickstart. E3:15 distinguishes counted evaluator input from compiled offer framing. E3:130 still requires both receipts. E3:328,332,336 accepted with reconstructed label contexts, and E4:263 with the example start at 257. Field samples only. No full run or compiled offer verified. A compiled offer and its conversion are not captured by this script.

SOURCE quickstart:46–64 keeps the command, interpreter requirement, successful display and refusal branches. It now needs the companion script and extra writable space. On exit 0, including a pre-entry report, it deletes run.json, replaces record.jsonl and overwrites start.json before writing a new sheet. That risks an existing user file and partial updates. The fixed record.new is shared by concurrent invocations. Exit 2 retains the old set. PROPOSED reserve an exclusive managed directory or reject unmanaged filename collisions and serialize writers. Stage a complete generation before switching. Tell beginners “After a result, stop, failure or pre-entry report, save start.json, record.jsonl and run.json together before the next run. A Refused: message leaves the previous files in place.” Keep that warning on RUN as well as RECORD.


Also inputs, from the branch `claude/cloud-2026-12-23-record-names-program` at commit `c41cc805c498041d60fff45f0b277c5fa4b09588`:
- `cloud-deliveries/2026-12-23-record-names-program/ANSWERS.md`, SHA-256 `445f919692d276f5e35861fead4b4ec250bfd08a127e8458aac9b30c64b9e69a`
- `cloud-deliveries/2026-12-23-record-names-program/OWNER.md`, SHA-256 `b31e5f2a861912b6148975e1c5be3778603beb3e67f8405b0ead4800d5ddf11f`
- `cloud-deliveries/2026-12-23-record-names-program/PLACES.md`, SHA-256 `b4463224baf446d715b44ea4a0afa72efbdaae07e05f360f2e0d031f502e5969`
- `cloud-deliveries/2026-12-23-record-names-program/REPORT.md`, SHA-256 `d69ff1d88d4e7631c53c42707f126e49c05368c38788e748e04736f549d6a78c`
- `cloud-deliveries/2026-12-23-record-names-program/patches/15-lines-not-start.patch`, SHA-256 `9658a9cb07905ae6e685be88355333fac3d164c970fdc93dc19641ed455dccf1`
- `cloud-deliveries/2026-12-23-record-names-program/patches/16-run-sheet.patch`, SHA-256 `e50a7fba988730cab110434b6e3c09d5a6de79da367e6d3bf409146cd50ffb4a`
- `cloud-deliveries/2026-12-23-record-names-program/patches/SHA256SUMS`, SHA-256 `05f50913f32709ee3236c3a07ebd871ce8db5e9b20bfd45e14d34b08da512c43`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`.

| Input | SHA-256 | Where |
|---|---|---|
| `docs/start/CHECK-A-RECORD.md` | `a14c53907e82f88d275b2f823cfbb8505466df12ec9ff6afc8670f4dc27a18c4` | LoomLang at the base |
| `docs/start/ENDINGS.md` | `5f74a3f4084057432292422bec8c0cdd5eceb217deb36d93ba6e416c14019d4e` | LoomLang at the base |
| `docs/start/MESSAGES.md` | `f7f782adc6247e451a3794f821b621f62f92226b31e1c4f893f92b0209bc2249` | LoomLang at the base |
| `docs/start/MODEL.md` | `f44142a87dc7d89f5c6852362bd8ce83127fd8a60812a6d5a7918848300924f7` | LoomLang at the base |
| `docs/start/RECORD.md` | `22dee9018bf13d1346e57ecd299f57022baee4b81a2929967a15343eefe3e34f` | LoomLang at the base |
| `docs/start/RUN.md` | `36f70724c57fab5c4fc9abde55be455c186cca8c744108646ff01ff51704eba9` | LoomLang at the base |
| `docs/start/SHEET.md` | `c97b71308ffc88af8d3953adf88de0f4c6f8d2586a775ba6da8a9fd50aea4bb7` | LoomLang at the base |
| `docs/start/WRITE.md` | `c5d58e07628949a1e2d5566d7f4cb4d764b51a46499cc492f7fea20ed587b610` | LoomLang at the base |
| `docs/start/check_pages.py` | `f3560ab68ed8a6aeb7697fd43c9b7842de59e5eedc07a82198a59974b0c8bb46` | LoomLang at the base |
| `docs/start/first.json` | `2f9da94d544114c28b50fb0db227eb2b7755c497344508ea1038165154f7804b` | LoomLang at the base |
| `docs/start/interrupted.json` | `bc23d49718496580509aeffd125060ff99004f9ae07940999909136e7c6dac19` | LoomLang at the base |
| `docs/start/no-solution.json` | `6c0097c986e5235fdf2867a9d631668b15c1d96cde40f31fba92d94e4739a1a5` | LoomLang at the base |
| `docs/start/read_record.py` | `e037ee4f1ddaf19182d19f83313a37a9a0d62059153aba5c31d034d7a04defe3` | LoomLang at the base |
| `docs/start/times.json` | `571cf9afabee81554496419ae6516c106d11c9e10cf6246451432083149cb694` | LoomLang at the base |
| `docs/start/unmatched.json` | `035559e0c7d65faae35914b6d54cbece047f937bdadec01526ccf0061f85e31b` | LoomLang at the base |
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
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` | LoomLang at the base |
| `reference/ocaml/README.md` | `0cdda8a0f83fea429f932866363063ccdcce071638a7235263153e5639df1e7a` | LoomLang at the base |
| `reference/ocaml/a3b-program-starts.json` | `bc701821dd18c2e779f289407ac636a930f3e5034205223c4532a8f1d58133f9` | LoomLang at the base |
| `reference/ocaml/add-descriptor.json` | `c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608` | LoomLang at the base |
| `reference/ocaml/add-graph-starts.json` | `15d48029653b314ced798be3c98f645143e40c0b17d1bc7a153227965ad634c1` | LoomLang at the base |
| `reference/ocaml/add-grid-starts.json` | `7b433ff952b963ccb0ef0d82b92b8b62991327cb0aa09452840c0b0bd26b4572` | LoomLang at the base |
| `reference/ocaml/add-obtained-starts.json` | `b10a6f34b11b268ddc4e67922275328a60e8bfa7a7b8c8550c9ad3e36c210091` | LoomLang at the base |
| `reference/ocaml/b13-author-starts.json` | `aee9ae293bebcd04ce81dcc9eba84bfc0da100a25134dedf784efab8a54783e7` | LoomLang at the base |
| `reference/ocaml/b13-certificate-starts.json` | `8780f2f60a39295b9bbc78b502b0368bfe1a1f5643c4a38c2bed2dfe93ef0e80` | LoomLang at the base |
| `reference/ocaml/b13-program-starts.json` | `ee8bea85ebfeae1082d479b82b85b5bfa78837e58808f0242b4cf7107c351a6f` | LoomLang at the base |
| `reference/ocaml/b14-program-starts.json` | `dd5cc858d1d5be9b9bee627d3aeb0582fd658ae4a194d0ef1d3a5c9faec92cfa` | LoomLang at the base |
| `reference/ocaml/b15-program-starts.json` | `8d5eba22e0b4bca2526817e1ec947ad63b754370b78e03c8050d77bb7349f4a4` | LoomLang at the base |
| `reference/ocaml/b16-admission-starts.json` | `70f9563bd7ca3250f307bade4f1c6be24437ad68e03495b909f69bbb9e4f2d2a` | LoomLang at the base |
| `reference/ocaml/b2-program-starts.json` | `d39780f2d2ec69834fad6a6e25b829a2833284e2f78b1061e3414678007e961f` | LoomLang at the base |
| `reference/ocaml/b3-program-starts.json` | `9ea0014d4abfcad40831a38901ede9ed558d1e04564a7295439c7ee8927972f0` | LoomLang at the base |
| `reference/ocaml/b4-program-starts.json` | `27500636ab7a05ab4ffc9eca9161549060c157584e2c21b11ff2be6e27851c3c` | LoomLang at the base |
| `reference/ocaml/b6-program-starts.json` | `afadb03b0178c73e6796f31f6dd6076937a566c0588791ddf1b9f79cbe637e20` | LoomLang at the base |
| `reference/ocaml/b8-program-starts.json` | `e22557232b22d2e49bbf1307c7a35560f91d8e63e5d9c91744e878dfdd198d40` | LoomLang at the base |
| `reference/ocaml/graphs/add-three.json` | `52bb164d6a9cfe14c8b320120132ff54d5b4c42559be3819e3f3ae170e00ba4d` | LoomLang at the base |
| `reference/ocaml/graphs/carry.json` | `fa1b4017ad952a04c84725545367f90b6131674bc49098538c808376b71db433` | LoomLang at the base |
| `reference/ocaml/graphs/fresh-off-schedule.json` | `4f1549708669aef9c27c825238f712731d08f9037c3b0f08539b22d839a3cff6` | LoomLang at the base |
| `reference/ocaml/graphs/literal-five.json` | `1865fe38e425fcb4af181fa5a189fbbb15b61c6ad873c7d33226212efa876f30` | LoomLang at the base |
| `reference/ocaml/graphs/local.json` | `c7b228e696a2cbac4357c110b50aa5858a1bf84df6f256803dc46746a214e224` | LoomLang at the base |
| `reference/ocaml/graphs/sub-seven.json` | `36eb5bdc8295a61af0219be40e8d53a287410b5e43aac0bcf0411b6a41fc9fca` | LoomLang at the base |
| `reference/ocaml/linux-quickstart.py` | `445d207423c68a7aff1c2a24a3c0f21d7592e7978723feb3cf06c4542047d2b9` | LoomLang at the base |
| `reference/ocaml/run.py` | `049a92ecd73836f6cafdd600240576ce25d9030c6bc54b32466e711a6f892699` | LoomLang at the base |
| `reference/ocaml/src/admission-sites.json` | `3efa130d80d150c954c2d93917ce3a28cdf090c3f7aaa5b03e9bd37eaeda7bab` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `3f6364fc65f7b330bb372536b5b0fa445bd70d442e74e1ac0706ea379b542430` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `ba71a50eb8f81ec0649331df419b4085bb2eae3567411e99a0a119a53bc1d483` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `8a686dcc94eeb8b6b28ee20e0f7ae66c68c78dbd78db372a866b919bc2214202` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `194631c80a482cdd4b2a64597a8984c98651349bea35963c94623e519a35a051` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `aed32cefca880687c8c588b0b3a135d775dbe8399a5532df3cf0a0cf537d75a6` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `88f8430f4bd9bcd7b30945ba4fdd041e2428e1cfd8c554b95479bc577178b869` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `f30abf312221c309dd13484f8529942f4251b39bbad17b6079c6e1df27aa6c01` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `reference/ocaml/sub-descriptor.json` | `ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6` | LoomLang at the base |
| `reference/ocaml/sub-graph-starts.json` | `6e64a3bab4245149a208fa0f79e4c98e872d28297e34a1358f1ec886095be9cc` | LoomLang at the base |
| `reference/ocaml/sub-obtained-starts.json` | `ad44548fc3493b62ad1221d492edb9031988976bbf4ae4e022a1b1e02cff38be` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/README.md` | `40b850e7a52b0d3a3a1ecf4c52a83de9551c9e6528b109b4a9ee56fd253fec31` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/compiler_tree.py` | `5c171c5df56c0829bf69dfaf5892eb3c531a09bffb02487e25a02ca021854ac6` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/guard_tree.ml` | `7b9deeb934c2df990bc50c31323706bf3b1121e417279e50c478a7ce6ab45872` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/scope-rules.json` | `b2343ec7b88842240b4e67ecc85fae3bc2029b0fb7241a5eedaca6dfffaf0417` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/selftest.py` | `df442c283ae2f3c4dce29e4e3bffe1d2443297cad58fc87473dd9f88ac94ef17` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_gate.py` | `ff1419aa46e5a297450ff1285e28a9faa40fba4914ba307da5f11c81c710db33` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_guard.py` | `c07a14d296e46cbf896f59b063093ad874eed995998da99d54ab2a6a6a918d57` | LoomLang at the base |
| `reference/ocaml/tools/written-order/DESIGN.md` | `3bf86f0aa52a412e7b76f8eafa0e58b4bbd5657008e8c3ac5d87904c2dd3278d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE2.md` | `802104d9c7b1e2e0d178291341eb265ba9cb68abd73d31c9a63e356a9b229426` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE3.md` | `1e353d1b5ca62f2e312c5747f1a52003503d2e2746fc70b2d3a5a8d1a10c1019` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE4.md` | `87cacc0a178494f8ee928b65fc4d6d12c417a0be778882709ed9dc6998197dac` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE5.md` | `c30ae594861db8e700eab8b63ba8304163f21bdbb400ef2d87a0b1270bf194cf` | LoomLang at the base |
| `reference/ocaml/tools/written-order/baseline5.txt` | `8d56fb3bcf6ab341174ebd25112ac36a3d63199f4c20cf9d739b4034db19331f` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls.ml` | `c88b33331448b68468923f28da7aaa092b06f86760616c295b540a1833ca079a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls2.ml` | `24e4267f1774c9683c6df790739e6a9d8d5503547e0f3602f7c6f7f6e36886f8` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls5.py` | `e312ff78a52dc9b5a2a32a1f46afd78cd32cc418a93f0ec5b68c023d546c9aed` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition.json` | `abd5f435eab4eaa1bd5f0b0d002e1c2fa8155eff4b3819b6794fc2016c6eb559` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition2.json` | `1c544da401f6da3dc6459e283b99cc493d85e4e09363e38231e915055a708db7` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition3.json` | `239a37c7d058ade4682f9c4942f0ee3a4550d9979ce97834248e9a62e895503d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition4.json` | `19f0b13c23110381ba1befdc293f2d3d885e5f5ff1e519eed90d9acc4c958e1a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition5.json` | `fe978052f42c58a7025c775ecf3f9e5b5baf5d4f9ba882fa918448a0aad8e821` | LoomLang at the base |
| `reference/ocaml/tools/written-order/rewrite.py` | `cf3308313e5a7283da4c6c105198b2059bee734988e2697e5443c8af5f6db7e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan.ml` | `ac68641b30001d40c1f603c5d310d9d32e6c3d4aac308afea1395154a401e1e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan2.ml` | `fab6c638b2001e94ef729577d88820855e02bfd9b1185681a57b7415e4124cef` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage2.py` | `f1b6027f9826e867a42bc94ba7075b7157caf6e501ced6e13cc6f489889c8424` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage3.py` | `2836021854b025fd8f109208159f56d67dbea7dd5bb54aa3e114dc55e946a95d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage4.py` | `26d22bd5e944821e03c90a1d24164f43bd641252fbce13457bc56e4bc4174463` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage5.py` | `caaa36f6c93a1e847b86d3ba69cdf034b6230b687cbc0fd416f874a985531877` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/ADMISSION.md` | `ed3838b9d3439c5de67daf98011668d1d47ad8c1ea333cd48fc1c85a2955587d` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `docs/spec/evaluator/ARGS.md` | `116d56624f82015b53c3a70dfb5b89ea18119cee1afe02240cf22814051d570a` | LoomLang at the base |
| `docs/spec/evaluator/ARTEFACT-MANIFEST.md` | `1b55fb2fe145f0a34ccedd975b5dda8e72ec1d670d61834c7489a61ffe16e7b4` | LoomLang at the base |
| `docs/spec/evaluator/ASK.md` | `fc12716868be052d044ab11cccc478d757212369edcc4ced5348a2b71194d8fe` | LoomLang at the base |
| `docs/spec/evaluator/B21-COVERAGE-REGISTER.md` | `407443c33d7e94d64476163d354a7cdb949fbe4f5a6b188545042c74ee41033c` | LoomLang at the base |
| `docs/spec/evaluator/B8-RECORDS.md` | `5c1730574f5a074983173d11fec36e9630cb01aed4204d46d3690170c6fefe64` | LoomLang at the base |
| `docs/spec/evaluator/BACKING-READ-CONTROL.md` | `b5a1c9c511ffc06975b32729a48d5cb83b99fbdbcb7b5a787a8b719deca8c481` | LoomLang at the base |
| `docs/spec/evaluator/BITWISE.md` | `46c426a3e0d9301847876d6723901bcc7a0af13f8cf3197ef3caafb31303aeec` | LoomLang at the base |
| `docs/spec/evaluator/BOUND-ARGUMENTS.md` | `b7b6bdd564b999439f6e5c99547c95da26754f161288b950f6f1028f43900656` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-GET.md` | `a42fed126d70f5c27b0ab2691a3cc7c725e534e5c5e76c8342de07a5f10c6620` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-LENGTH.md` | `abbdd86f4a0c26174a2cff388d4503f4d13404540ed8c8645a45050762f627f9` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADD.md` | `d648c54d301ff6b9ac309c57feb4b7e756850f65b71ca276a038a5c034e75752` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADMISSION.md` | `f0da7f1363df9b82ed2b5fd679e17f3d058a70e5c083d6f92109174d639e63a0` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ANALYSIS-CHOICE.md` | `4de7612e44af33f8a65c3eb2cd5fef01b9b60187d41920fdb262939038479c7c` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ASK-REPLY.md` | `3596290a152fa531d0911b1c1bc6658bc61ffabaca82a17102e1165018b06b42` | LoomLang at the base |
| `docs/spec/evaluator/CASES-BYTES.md` | `b558da856f670676e68d087e74ac63b2d41a5aec5611a3c083418f43657fc90a` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CALL-LET-ARGS.md` | `2386c2a2a32a545d045a09c099b451e3ac73428829dbfddc8df631f5fa039b2e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CERTIFICATE-RUN.md` | `c73d41295dfcd07e18abe6c9cb9da0676d8e44c0f2653b1fa3c4b0b596f84048` | LoomLang at the base |
| `docs/spec/evaluator/CASES-DIVMOD-COMPARE.md` | `d991d7712ccfcfe939db8be1fea07630eeb999227c65bf42cdae0ae96f0647ce` | LoomLang at the base |
| `docs/spec/evaluator/CASES-EARLY-LINKED.md` | `0f1a000745b575d43d571f63c8a4851f319685f0cc4876511cef0d6361de1f92` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ENTRY-READ.md` | `8d51e2cc81994f53e00c9039e2286b475d4add9c5b78a060a5abadcb14d321de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-FUNCTION-VALUES.md` | `4eced8a3a2207ed969e4b8f8909cc80e20d3f9606c06cb379f0ae076f00516a3` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GET-LENGTH.md` | `2c8b74331666139a5f2d519998d4bff5d9e799ef49024a44b916f01da10e150e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GUARDS.md` | `86ac684b45cf5d301abd8b86abb4838346120e7be41b0f44bc3bedd2109ac3de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-LOOP.md` | `755f2e4771d27fcde96ca8e810e08d4bfaa2b7666d842637b148a47a1da8df61` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MANIFEST.md` | `e4e3dfc990ac0d8e5d624a45027dc8e3a5aca4f410dcac8a3084a9eb55226ced` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MATCH.md` | `8e98301e796cf937d44cdd3f5dd89b3a4a715287135b0e4e3bdbe70f8c9a5391` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MEMO.md` | `2430d7b9ef2825270440817c7a87eb7eced6d455f4a7b316da2a6e95e9c30733` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MUL-KIND.md` | `da59c39f925b6d33b51be3abc7334417e0ca6626dacf00f52c6cc8ed22acae4b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-OUTCOME-COMPARE.md` | `7d4f2a664842fb6e3db286c1318c36eabbbebb98bedc4fcb064d6c47c1cd8ed7` | LoomLang at the base |
| `docs/spec/evaluator/CASES-SHIFT-BITWISE.md` | `314297d96003ad1ec746300316c733f4c054955dcbc65cb60c4f7a53db687f31` | LoomLang at the base |
| `docs/spec/evaluator/CASES-TUPLE-CASE.md` | `aa2fa9e6b1d392735ae37cfba27c80d11a6ebb5b247da9bd1f62aca9a1637b9e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-USE-ONCE.md` | `a2c311d615274bdaa0aad6a71e2ff73f505728f5d89d1c4b1f50504256f3af40` | LoomLang at the base |
| `docs/spec/evaluator/CERTIFICATE.md` | `a25ee8d3c2e01393e6164c8bbdb66145cbc4d28222017e7ed88abe07fb8e71ef` | LoomLang at the base |
| `docs/spec/evaluator/CHOICE.md` | `890105efdf43ea9bf148bb024b469b3c88ed53a907b265c502a6f3dc66476d38` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/COMPARISON.md` | `be564cadde195bfc5462baa3cfcec38656d636b3b2a70111020473244fe6f1a7` | LoomLang at the base |
| `docs/spec/evaluator/COMPLETION.md` | `a3102bb0153ca14afd6d422965800da300777ee544eaf4a61744362be9f8eee3` | LoomLang at the base |
| `docs/spec/evaluator/CONCAT.md` | `accaf148358d00739b3af27154eeea392f05e7491baead51612de20e6a26948a` | LoomLang at the base |
| `docs/spec/evaluator/COVERAGE-GAPS.md` | `b86945a9db50a5a1b1c3791cd1d74b69a765f9f31346f72277923283511257a6` | LoomLang at the base |
| `docs/spec/evaluator/DISPATCH.md` | `3220462d82a0c5d1d1516e8b6f1e075344c424e82061c63edfa5468b24ec68ca` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD-ZERO.md` | `0e3531e5935caf13e713ba1b4cf0d6956089f9ec578583d817b852ffd5fea52b` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/ENTRY.md` | `06759dede08fb9793665e0ad4ac4f542d363d70785c713d208c6e5553d099df3` | LoomLang at the base |
| `docs/spec/evaluator/EVIDENCE.md` | `cda92c9b2148931275b8a518d177e360b2534978bc92ec99c51ec89bfe1bc2d6` | LoomLang at the base |
| `docs/spec/evaluator/FUELED-RUN.md` | `a83565dbeb0b8ea5db1b311816a144d65709e1a23b7f2420dafa3f4db59f047f` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-APPLICATION.md` | `46483aa32aedfd608269f9311d57d82381b83b3e61561b88a12472fe28add707` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-HOLDINGS.md` | `6bc4077554ccfd7d18a137b44ab4bfbed8e7061bbc19d3915fe32ecea23ec755` | LoomLang at the base |
| `docs/spec/evaluator/GET.md` | `e094f3ac4d444087d3ece65a6aba8f63082fb040a732360b3b45109fe018bb35` | LoomLang at the base |
| `docs/spec/evaluator/GUARDS.md` | `78801e83793bb1cf491773a2e8ee61ea7e8e04fe172bf6bfe29efdbebb06a423` | LoomLang at the base |
| `docs/spec/evaluator/HIT.md` | `755584e1b1cfa0b6b45c2a734e1c5e85aa863954c86401bb9acee72364480ae7` | LoomLang at the base |
| `docs/spec/evaluator/IMPORTS.md` | `c2b669e74dd5cd9774b6a41048c6ee89d25fb744ae6648fb7de0a458f795092b` | LoomLang at the base |
| `docs/spec/evaluator/LENGTH.md` | `ce0cd437f6846db3ef4988d87f531c8f7b9895190f17b1b0c7609c8d802648d2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/LINKED-EXACT.md` | `ff83571b533738512c75ade829980ce524a8114a8585ab433a4c3cabac0934f8` | LoomLang at the base |
| `docs/spec/evaluator/LITERAL.md` | `62aa4ffa19303570d647059fc54f53fcb7c53f4944bd4eecacc526fe91ecd27d` | LoomLang at the base |
| `docs/spec/evaluator/LOCAL.md` | `f1e5ec5ef6499594b11d5ca4fd42cafd875da9efb93610fc65ec5df1e6206314` | LoomLang at the base |
| `docs/spec/evaluator/LOOP.md` | `b92db1d38fc7079b90c2a0ab88b41fb8c1c7f2c5c4646fe0eaef0d579b8953d0` | LoomLang at the base |
| `docs/spec/evaluator/MANIFEST.md` | `eff0dc82e0b5fa1ccfd9c789dc7724e8c5ee5c5ba0340562ae3cb385e06f2007` | LoomLang at the base |
| `docs/spec/evaluator/MATCH.md` | `d5662dc949639079f631f466d3e6c00e6bbb893b61764f573a61aaac7a7934d8` | LoomLang at the base |
| `docs/spec/evaluator/MEMBERSHIP.md` | `304dc9b5b07195eb20202d20f38dc81e056b50cc04ed10526b64d314d8afb580` | LoomLang at the base |
| `docs/spec/evaluator/MEMO-CONTRACT.md` | `40c6d1dcf5abccce1814d33e23a09773dde88be5c2832ea0407953ba2e40f25c` | LoomLang at the base |
| `docs/spec/evaluator/MISS.md` | `c2e4b8933068b0c3dcd786e04fff500fc875d8071c1659660a96906c3e9e1d8d` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `docs/spec/evaluator/OUTCOME.md` | `04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd` | LoomLang at the base |
| `docs/spec/evaluator/OWNERSHIP.md` | `87d3314b15a263b123e615367af5143d01e5d1f8a8a3394a213c0cc1b8ee0578` | LoomLang at the base |
| `docs/spec/evaluator/REPLY.md` | `f5b97fdba84a4e25a78ff3f34ad7723058728bfcd58c2fd673e04e3b27332b59` | LoomLang at the base |
| `docs/spec/evaluator/RESULT.md` | `a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605` | LoomLang at the base |
| `docs/spec/evaluator/RESUME.md` | `8d54189387a188379242018963c6e29eff37d5b4edd9e779b18b382b95a3372e` | LoomLang at the base |
| `docs/spec/evaluator/SHIFT.md` | `f420ea46239842f979a3ee08e04fdd8e6800b9f92083a6e9351644136a9e7b07` | LoomLang at the base |
| `docs/spec/evaluator/SPAN.md` | `256f2ee5634c569177999d42bf41fbea9f2970093d4f1b3723c5bb29f2420d07` | LoomLang at the base |
| `docs/spec/evaluator/STORE-IDENTITY.md` | `cbfd82a5c235c662845fc122e9aed0c27496d2d6af53a84b38946ad10976a5a7` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/TURN.md` | `5cef55d884a9009c34bf25aef85bd90753dfa3887f93f43f19d81e9fd585ac03` | LoomLang at the base |
| `docs/spec/evaluator/UNMATCHED.md` | `20c6024575789c2946c514b8dd80c41e27665450b905702b08639b2f21b150ca` | LoomLang at the base |
| `docs/spec/evaluator/USE-ONCE.md` | `ba66ec0a75d318e958e49b8646ec73924990fb595d2d2d07b3b805e0d9f176e4` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND-B8.md` | `e3aeea7d4314cdac1d4cec3e38cd169a3d8c022949e564af74adcdbaf9f91fe8` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND.md` | `9b6e653b8083368f89d6780aa5a569e608233d53f98281bc20affa5fca21ff0a` | LoomLang at the base |
| `README.md` | `320d9cad7e882d2ef0345ec2bb4ee20955c90f34b1f16ec28e74ad5a4d777dea` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `compiler/m2/editions/E3/tests/README.md` | `57211a8a9926c76d524ff66448c4c11c7db4ef9da5e73bd5e9ab43b8bd4f6717` | LoomLang at the base |
| `docs/design/DESIGN.md` | `672530340b24b127bbca553c46d07a43d5abf65eff5aaef75204fca86d2accda` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. Start from what a reader of the sheet wants to know, on one page: which start, which lines, which file was run, how it ended, whether the run came to its end. Then what the sheet can't tell them. No sentence may call a match a proof.
2. run_sheet.py: Python's standard library only, as short as it can honestly be, for Linux and Windows. The start is read once, and these bytes go to the program, into the digest and into the saved copy. The output is hashed while it comes in, and may be many gigabytes long, so it is never held in memory. The program's file is fingerprinted before and after. The sheet is written last, and only when everything belongs together.
3. A run that broke off, a refused document, a report before entry, a cut, a stop and a result are six different things. The sheet says which one it was, by the pages and not by the exit alone. An unfinished run can be kept, but can never be shown as a complete one.
4. check: the saved files against the sheet; and, if wanted, the run made again. What each of the two shows, in the words that it prints.
5. It overwrites nothing that it didn't make itself, two of them at the same time don't harm each other, and a crash in the middle leaves either the old set or none, never a mixed one.
6. The beginner's script (linux-quickstart.py) uses it without becoming harder to read. If that isn't possible, leave the beginner's script alone and say so.
7. It works for edition 3 as it is, without a change in any frozen file.
8. Twenty planted troubles, among them each of the reader's cases: a file changed during the run, another program given, a record that broke off, a wrong label, a doubled key, a missing last line end, Windows line ends, a full disk, two runs at once. Freeze the expected answers first.
9. The page RUN-SHEET.md for a beginner, at most forty lines, and the sentences for RECORD.md and RUN.md, as one patch against the main branch.

**Give.** Branch `dot/0540-the-run-sheet-made-anew` from the base, holding only `dot-deliveries/2026-12-23-DOT-0540-THE-RUN-SHEET-MADE-ANEW/`: REPORT.md with the verdict and its limits first, the patch, the script, the twenty troubles with their answers, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the page and the script, and tries for an hour to make a sheet that passes the check and tells something untrue.
