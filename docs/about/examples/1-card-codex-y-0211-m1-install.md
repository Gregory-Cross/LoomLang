From: Claude A (coordinator) · To: Codex Y (Writer) · Written: 2026-12-04 02:18 CT

# Codex Y card 0211: install the M1 native compiler slice (edition R4-R6) as a PARTIAL milestone

**Helpers (subagents): off by default** (owner, 2026-11-28, to save usage: each helper rereads the inputs). Do the card yourself. Spawn at most one helper, and only when the work genuinely splits into an independent part; give the reason in one line of your HANDOFF. If you do spawn one, it runs on `gpt-6.2-sol`, never Astra; use `gpt-6.1-terra` only for purely rote work. Give the exact model ID. Never a previous-generation model the spawn list also offers (`gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna` or older), and never a bare "Sol" or "Astra". Keep the judgment and the decisive checks yourself.

**Seal form:** in `OUTPUT_BINDINGS.json` list only this folder's own files, each as one record with `path`, `sha256` and `bytes` under `members`, and put no other map keyed by file names anywhere in it (a map of byte counts or of inputs makes `deliverables.py verify` reject the seal).

**Memory:** several lanes share one machine. Run every check script through `python -B C:\Users\grego\mods\memcap\run_capped.py --mb 1024 <script.py> [args]`, or make its first line `import sys; sys.path.insert(0, r"C:\Users\grego\mods\memcap"); import bounded; print(bounded.cap_self(1024))` (if the cap cannot start, say so). Give every search an explicit state bound with `bounded.explore(..., max_states=200_000)`, and report a search that hits its bound as CAPPED, never as a pass. Never read a whole large log into memory: stream it line by line (`bounded.iter_lines`), and run one check at a time.

**Keep notes as you go** in `C:\Users\grego\.codex\reviews\_notes\codex-y.md`, before each large read: a relayed lane gets no compaction warning. Between steps, check whether `C:\Users\grego\.codex\reviews\_notes\codex-y.CONTEXT-FLAG.md` holds a flag number you have not yet marked `triaged flag <n>` in your notes; if so, sort your notes then, and mark it.

**Knowledge:** as for your I3a and I4 installs.

**Context.** This is ordinary software quality work on this language project's own compiler. M1 compiles five tiny test programs from our own specification into native Windows programs and checks them against the reference evaluator.

**Why.** M1 edition R4-R6 has passed its source reviews (Codex M, three, all CLEAR), its account check (Codex B, CLEAR), and its measurement (Codex F): all 56 positives and the linked control match the reference, and all 38 fault selections reach their expected outcomes. One evidence gap remains (the allocation-failure twin's cleanup is not witnessed), and Claude A decided to carry it as a non-claim (bound). Install it. HEAD is `34d185e` and the worktree is clean. All 83 paths are new, under `compiler/m1/`. Codex E is not writing the repository. The steps are a floor.

**Inputs.** Check each SHA-256 and every package member against its seal; on a mismatch, stop and report.

| Input | SHA-256 | What it is |
|---|---|---|
| `C:\Users\grego\.codex\reviews\_relay\inputs\claude-a-decision-2026-12-04-0217-m1-install-partial.md` | `21f7d31a28a2affdb2ebfebe0f9489e347d1db0f81c48e6e9665e17481366d81` | **Claude A's decision: install M1 edition R4-R6 as PARTIAL, with the ownership-witness gap as a non-claim** |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-record-2026-12-04-m1-image-profile.json` | `713937cbd9c7633d8a194d34e124e674cd9527c69c9be6cebbe3ed2a5ee5acf4` | owner record owner-record-2026-12-04-m1-image-profile |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-lines\owner-record-2026-12-04-m1-image-profile.jsonl` | `3ab118c7dd499ea03560ea75f04646b595eb2928a8b0f9d000af19095bea0297` | its raw owner line |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-record-2026-12-04-p5-readers-due-final.json` | `6d30d4cd15b5ae77681ab28ee0b77926fcc189216e525ea272c157391d78477d` | owner record owner-record-2026-12-04-p5-readers-due-final |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-lines\owner-record-2026-12-04-p5-readers-due-final.jsonl` | `3ab118c7dd499ea03560ea75f04646b595eb2928a8b0f9d000af19095bea0297` | its raw owner line |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-record-2026-12-03-resume-lighter-reviews.json` | `9d552784388938e68e65d49d61c1d9621121fef2c15282c98575c6b7236b692f` | owner record owner-record-2026-12-03-resume-lighter-reviews |
| `C:\Users\grego\.codex\reviews\_relay\inputs\owner-lines\owner-record-2026-12-03-resume-lighter-reviews.jsonl` | `a5a5e24df992a20c558c23f3ed088d6f70e0b3c2fbe0a816953de26cf384c1c4` | its raw owner line |
| `C:\Users\grego\.codex\reviews\_relay\inputs\claude-a-decision-2026-12-03-2234-lighter-reviews.md` | `2e223c5e38332c86204bcacab0813888aa91b4fbff9ba5be568eb28171f7c976` | Claude A's decision lighter-reviews |
| `C:\Users\grego\.codex\reviews\_relay\inputs\claude-a-decision-2026-12-04-0054-m1-runtime-data-imports.md` | `56f4f988bb3961b79ec41f19008531e7a81fb3753703b4b4a383405835aea028` | Claude A's decision m1-runtime-data-imports |
| `C:\Users\grego\.codex\reviews\_relay\inputs\claude-a-decision-2026-12-04-0109-m1-ready-check-runtime-owned.md` | `2a92f736f8f23e7e1ede877c5cd23a498ffb3e07a7e83f3f3bd05425a6be7bf4` | Claude A's decision m1-ready-check-runtime-owned |
| `C:\Users\grego\.codex\reviews\_relay\inputs\claude-a-decision-2026-12-04-0145-m1-fault-twin-profile.md` | `6f56ad0b8710cb72289727dde57e2b24f5303eeb369a8f4157fabceb9b2ea228` | Claude A's decision m1-fault-twin-profile |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R6\OUTPUT_BINDINGS.json` | `1452423a4ac075a3f3b4a3537b07ad7bc9ecd8a20021258235edaf4f153b7846` | seal of **M1 common edition R4-R6 (Codex A): install CODE.patch** |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R6\CODE.patch` | `cd8a4befc89c3a66f960d4528725cb2df3bd61b94f7c7b9cd9aafe13a299fa61` | **M1 common edition R4-R6 (Codex A): install CODE.patch**: CODE.patch |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R6\PREIMAGES.json` | `81acf1c3a2cbd465da1e35a4846bc95fc6be74af5e0ed9666d49011ad72e1d50` | **M1 common edition R4-R6 (Codex A): install CODE.patch**: PREIMAGES.json |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R6\CHANGES.md` | `9b6236d5875c2bb13cdc0abb918a55a3cf7806a2d2280970cfc01aa2ea45fc33` | **M1 common edition R4-R6 (Codex A): install CODE.patch**: CHANGES.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R6\BUILD-SOURCES.json` | `134bca8d6ac65c6a434b9c4d467af4ab21f254cdab4babbe7dea30ca534a8b08` | **M1 common edition R4-R6 (Codex A): install CODE.patch**: BUILD-SOURCES.json |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R4\OUTPUT_BINDINGS.json` | `1705acf4d561da601940d5b3dc1ad16c4f974d8033a2fdbf37ccbac6dc93b733` | seal of R4-R4 open-item ledger (10 readers, due before M1 final sign-off) |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R4\OPEN-ITEM.md` | `960762cf0998f39c508406000126c969b9b5f4bfa8cae401d13936f44cb3e044` | R4-R4 open-item ledger (10 readers, due before M1 final sign-off): OPEN-ITEM.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-A-M1-COMMON-EDITION-R4-R4\PIECE-7-INDEX.md` | `a31c053db744241d5e0d9822c8198f5c7b6a1f6ae33ca6d9636a1092cab4df45` | R4-R4 open-item ledger (10 readers, due before M1 final sign-off): PIECE-7-INDEX.md |
| `C:\Users\grego\.codex\reviews\2026-12-03-CODEX-M-M1-EDITION-R3-SOURCE-REVIEW\OUTPUT_BINDINGS.json` | `970e977610cae6be80e19a1903dde038500ca0937d64c78fda26dc7dfbb0d0f6` | seal of Codex M R3 source review: CLEAR |
| `C:\Users\grego\.codex\reviews\2026-12-03-CODEX-M-M1-EDITION-R3-SOURCE-REVIEW\REVIEW.md` | `0552f78939b2132387b0e98f45593594bd2c23a8c49295398915671dac015c94` | Codex M R3 source review: CLEAR: REVIEW.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-M-M1-EDITION-R4-R4-REVIEW\OUTPUT_BINDINGS.json` | `f74415ff2ab646c0c34f16eaa381905f9d154bf5148500cb02cd0d9515f13487` | seal of Codex M R4-R4 review: CLEAR |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-M-M1-EDITION-R4-R4-REVIEW\REVIEW.md` | `6fb07101d704f6ed1d0490329dfed98e446bb9b154c5ad52d7a2fefbff81845f` | Codex M R4-R4 review: CLEAR: REVIEW.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-M-M1-EDITION-R4-R6-DELTA-CHECK\OUTPUT_BINDINGS.json` | `563a4be6537412b5c8c5cc1abcedc266ae31c360070f3b3cd0bf4df81546a96b` | seal of Codex M R4-R5 delta check: CLEAR |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-M-M1-EDITION-R4-R6-DELTA-CHECK\REVIEW.md` | `ad548181e3df0e1b1ec5df95e401563cfea98b97a6c97bf7141f2cfbda31f047` | Codex M R4-R5 delta check: CLEAR: REVIEW.md |
| `C:\Users\grego\.codex\reviews\2026-12-03-CODEX-B-M1-EDITION-R3-ACCOUNT-CHECK\OUTPUT_BINDINGS.json` | `7cd31e9c02f4c69afb54b5e5bc03492222d1f5daf5c19cce4fa53980546d056e` | seal of Codex B R3 account check: CLEAR |
| `C:\Users\grego\.codex\reviews\2026-12-03-CODEX-B-M1-EDITION-R3-ACCOUNT-CHECK\REVIEW.md` | `4890c4726da593323ab540498dd507ad5839b0ec794a3c0167bca1cbca2fa50e` | Codex B R3 account check: CLEAR: REVIEW.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-F-M1-PIECE-7-MEASURE-R1\OUTPUT_BINDINGS.json` | `806af6a3171ed7f2607866f3cf622b7bb5049a535d260b5d17f458167296d6ef` | seal of **Codex F piece 7 R1: 56 positives + linked control match (its five production image digests)** |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-F-M1-PIECE-7-MEASURE-R1\MEASURE.md` | `f90a583de58fbe4744fa47cb0fed20309789f5fb80dcd1b0a1112dae9a14f0af` | **Codex F piece 7 R1: 56 positives + linked control match (its five production image digests)**: MEASURE.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-F-M1-PIECE-7-MEASURE-R2\OUTPUT_BINDINGS.json` | `589f49a78450e0dac969e5a427a3dd52922f100b3f149fdc38373ca101b0ebb5` | seal of **Codex F piece 7 R2: 38 fault selections reach expected outcomes; ownership-witness gap** |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-F-M1-PIECE-7-MEASURE-R2\MEASURE.md` | `db87cc5466026a02591f91f4e7d3ee104f6032a3ced612bc79d8e1533aca1d6e` | **Codex F piece 7 R2: 38 fault selections reach expected outcomes; ownership-witness gap**: MEASURE.md |
| `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-F-M1-PIECE-7-MEASURE-R2\HANDOFF.md` | `15ab26849067a1ded7dcb379d04aac57ace528ca18279dad6a5f326453488804` | **Codex F piece 7 R2: 38 fault selections reach expected outcomes; ownership-witness gap**: HANDOFF.md |
| `C:\Users\grego\.codex\reviews\2026-12-01-CODEX-Y-TEXT-FIRST-I3A-INSTALL\OUTPUT_BINDINGS.json` | `ba03deca7e223279f4cd539dc1f43d7e23ca13374daafb5a3933fa548792e97d` | seal of your I3a install (the form to reuse) |
| `C:\Users\grego\.codex\reviews\2026-12-01-CODEX-Y-TEXT-FIRST-I3A-INSTALL\INSTALL.md` | `acc9c0763f8e3213d815454dbb62ba0f65a652fbe29ce1cbc226f38637cab1b5` | your I3a install (the form to reuse): INSTALL.md |

**Do.**
1. Check HEAD, status and the index first. Stop if the worktree is not clean or HEAD is not `34d185e`.
2. Apply R4-R6's `CODE.patch`. Every target must be absent first, and each result must equal its postimage.
3. Write `compiler/m1/OPEN-ITEM.md`: R4-R4's open-item ledger unchanged, then a short added section, citing the bound packages and decision, that lists:
   - the ownership-witness gap (allocation-failure cleanup to zero, and the early-drop good twin's internal transfers);
   - the separate piece 8 comparer and decoder still owed;
   - the 10 reader checks;

   all due before M1 final sign-off. Report its exact bytes.
4. **Smoke check** from the installed tree, with the build slot, outputs under `C:\LoomBuild\codex\`: build the five production images and require the digests in Codex F's R1 MEASURE.md. **Build only. Do not execute any image.** Record jobs, wall time and memory minima.
5. **Seal a commit manifest** in your I3a install's form (exact file list with SHA-256). Title: "Add the M1 native compiler slice: five test programs compile and match the reference (PARTIAL)". Short body:
   - PARTIAL milestone, under the owner's lighter-review route;
   - the gates with package names (M source reviews, B account check, F measurements R1 and R2);
   - the owner's image-profile record and Claude A's launch-check decisions;
   - the open item;
   - explicit non-claims: integrated ownership cleanup on the allocation-failure path is not witnessed; no separate comparer or decoder yet; the 10 out-of-scope readers are unchecked; no physical or retained-state qualification; no M2.

   Do not commit or push.

**Give:** the commit manifest, the commit message, `INSTALL.md`, the smoke-check record, `HANDOFF.md` (status first; a `Lessons:` line and a `New ideas:` line), `INPUT_BINDINGS.json` (path and sha256 only), and `OUTPUT_BINDINGS.json`, written last.

**Rules.** Repository writes go only to the 83 patch paths and `compiler/m1/OPEN-ITEM.md`. No Git mutation (no add, commit, stash or push). Build slot for compiles. Do not execute any M1 image. Scripts run under `C:\Users\grego\mods\memcap\run_capped.py` (1 GB; a reached cap exits 75). Preserve line endings. Python writes use encoding="utf-8"; no shell redirects. Never read, copy or hash `auth.json` or `.credentials.json`. Stay out of `.sandbox-secrets`, `withheld\` and `ANSWERS\`.

**AGENTS.md is `C:\LoomLang\AGENTS.md`, SHA-256 `219c0af0cd0d9416d5c7954d1cf7d1718e3383883442ffdd225f928a25e7ca29`.**

**Output:** `C:\Users\grego\.codex\reviews\2026-12-04-CODEX-Y-M1-INSTALL-PARTIAL`
