# Pull request 4: the Rust evaluator writes the full event record

**Verdict: merge after two small named changes** (section 6). Neither touches the evaluator. The record writer gave every byte of `reference/ocaml` in every comparison, the contributor's and mine. If the owner would rather merge at once, nothing in the program speaks against it; then the two changes can follow.

Read: head `dfed6b72d1dd`, 41 commits by nnevess since `8ba9ad834246`. Run: that head merged into main `e2c7b8b8788e` in a scratch copy, without a conflict. RUN means run here for this review. REPORT means that only the contributor's report says so. Linux x86-64, 4 processors, Rust 1.97.0, Python 3.13, `reference/ocaml` of main built by `linux-quickstart.py` with OCaml 4.14.1 (not the pinned 5.5.2).

## 1. What it changes

All SOURCE, from the diff and the whole of the new Rust code, read before the first build.

| Question | Answer |
|---|---|
| Files outside `contrib/evaluator-rust` | none. 28 files, 3,773 lines more, 172 fewer |
| New dependency | none. `Cargo.toml` and `Cargo.lock` are unchanged and name no other library. It builds with `--offline --locked` (RUN) |
| Build script, macro, `include` | none |
| Network | none, in the program and in the Python scripts |
| Files written | the program writes standard output and standard error only. The scripts write to temporary folders and to cargo's `target` folder |
| Unsafe code | only `src/memory.rs`, as before. New there: `realloc` and `alloc` look at a null result, and end a run that prints a record with exit 3 and a message. The calls go to the system's allocator unchanged. `main.rs` denies it for the rest of the crate |
| Other programs started | none by the evaluator. The scripts start it, the reference, `cargo` and Python |
| Anything private | no email address, path of a computer or token in the files. The commits have the contributor's address of the form that GitHub gives out for this, and a link to a session page in each message |

After the builds and all scripts `git status` of the scratch copy was clean.

## 2. Builds and checks

| Check | Result |
|---|---|
| `cargo build --release`, `cargo clippy`, `cargo fmt --check` | RUN: no warning |
| `cargo test --release` | RUN: 21 pass |
| Frozen set of edition 3, full record, both observers | RUN: `PASS`, 434 documents |
| The same with other names | RUN: `PASS, renamed`, 434 documents |
| `compiler/m2/development/e3_gaps.py --evaluator` | RUN: 118 of 118 starts, 474 cases, `failed` empty. The reference gives the same |
| `contrib/second-set/run.py`, the other set for edition 3 | RUN: `PASS`, 140 of 140 |
| `compare/record.py`, with its 114 planted faults | RUN: exit 0, no difference, all 114 found, 3 min 55 s |
| `compare/edition.py`, `small_cases.py`, `command.py`, `reader.py 10000 0`, `test_evaluators.py` | RUN: exit 0 each |
| `compare/refusals.py 12000 0` | RUN: **exit 1, 10 differences on main**. Not a fault of the evaluator: section 6, change 1. With that change: exit 0, no difference |
| `compare/random_programs.py 5000 0`, `exact_grant.py 1500 95000000`, `planted_bugs.py` (33 faults, all found), `deep_and_long.py` | RUN: exit 0 each, no difference |
| Records beyond 1 GiB of address space, 128 KiB of stack, 32 bits, Wine, valgrind, the scripts of the first review | REPORT. NOT RUN here |
| `compare/build_reference.py` with OCaml 5.5.2 from nix | REPORT, for the reference of `8ba9ad834246`. NOT RUN here, so not known for the reference of main |

A test counts once it has failed: section 4 for the sets and scripts, and the 10 differences above for `refusals.py`.

## 3. An own comparison

`draw.py` beside this file draws its own programs, with no code of the pull request. RUN: programs 0 to 5,999, **35,988 runs on each evaluator, no difference** in the exit or in any byte of standard output. About 80 seconds.

Each program runs three times under both observers: with a large grant, with a grant that ends it at a drawn event (exactly enough, or short in work, construction or both), and with a stop that the schedule orders at a drawn event.

| What occurred | Runs or lines |
|---|---|
| Runs ending in a result, failure, cut for work, cut for construction, ordered stop, refusal | 11,532, 356, 11,898, 2,172, 10,024, 6 |
| Stops asked for before the quote, under the hold, after the Commit (programs) | 1,974, 1,992, 2,031 |
| Calls of definitions by rules (ordinary observer): matched, unmatched, unreached | 3,332, 178, 107 |
| Analyses: a branch, the else, a bare none | 1,628, 2,003, 2,753 |
| Lines of tuples, cases, comparisons, sums, differences, `get`, `length`, lets | 8,733, 7,664, 4,538, 2,299, 1,459, 3,779, 3,138, 9,770 |

What it doesn't reach: long loops, records of several megabytes, and many sums of numbers above 64 digits. The faults 11 and 12 below show that. The contributor's `record.py` does.

## 4. Twelve planted faults

`faults.py` beside this file has them. None is among the contributor's own 114. RUN: **their own `compare/record.py` notices all twelve.** The unit tests notice none, which is no surprise: they don't test the record. "Notices" is the number of cases of `record.py` that differ among the first ones tried. The other columns are failed documents of the frozen set, failed starts of `e3_gaps.py`, and different runs of 400 programs of `draw.py`. Without a fault all are 0.

| # | Fault | record.py | frozen set | e3_gaps | draw.py |
|---|---|---|---|---|---|
| 1 | a refused size gives back the full pair, not the work alone | 1 of 64 | 4 | 5 | 14 |
| 2 | two equal numbers first differ at 0, not nowhere | 9 of 192 | 10 | 17 | 90 |
| 3 | an index as wide as the arity isn't read | 11 of 64 | 12 | 0 | 26 |
| 4 | only the first two rejected rules are listed | 4 of 448 | 1 | 0 | 48 |
| 5 | a branch binder always names the first visit of its analysis | 1 of 64 | 5 | 17 | 12 |
| 6 | at most eight open frames are listed | 1 of 64 | **0** | **0** | 42 |
| 7 | visits are counted up to 100 only | 1 of 192 | **0** | **0** | 6 |
| 8 | the minimum of the evidence is the greatest lack | 2 of 192 | 4 | 7 | 10 |
| 9 | the schedule is echoed with visit 1 | 2 of 64 | 4 | 9 | 48 |
| 10 | a variable below the top of an argument doesn't say that nothing paid for it | 1 of 192 | 1 | 0 | 2 |
| 11 | of a record above three MiB a part is lost | 1 of 960 | **0** | **0** | 0 |
| 12 | the place of a digit starts again at 64 | 5 of 64 | 4 | 0 | 0 |

## 5. Their texts, held against main as it is now

**REPORT.md.** Its results name the commits that they are of, `9d71fd1` and `8ba9ad8`, and what was run again agrees. SOURCE: 6,403 lines of Rust, 2,304 of them for the record, no floating point, 114 planted faults: right. Some 40 quotations and line numbers of the two texts were looked up by script in the bytes of that commit, among them all that their two tables quote from E3, the contract and PROGRAM-INPUT.md, and all stand where they say. On main three things have moved on:

| Statement | Main now |
|---|---|
| "gave the reference's answer in all 71,549 runs of my own tests" | not if repeated on main: 10 of the runs of `refusals.py` differ, for the reason in section 6 |
| "1,070 more start documents", "2,140 times" | 1,200 and 2,400 (RUN, no difference). Main has got more starts |
| "The rules and the reference are those of commit `8ba9ad834246`" | true. The reference has learned a4-pair since. Edition 3 has not changed |

None of these is wrong as written.

**RECORD-QUESTIONS.md.** The bytes of PROGRAM-INPUT.md are the same at the freeze and at `8ba9ad8`, as it says. On main PROGRAM-INPUT.md has ten more lines before line 139, so its lines 143, 147, 230 and 232 are now 153, 157, 240 and 242. The table says which commits its numbers fit, so that is no error, but a reader of main is led astray (section 6, change 2). The six answers called closed are right. The four called open, for edition 4:

| # | What is open in edition 3 | Edition 4's page |
|---|---|---|
| 4 | the exit of an evaluator that can't finish a record | **settled**, E4-e: "Its exit isn't 0. A build that can still choose it takes neither 0 nor 2." That is their PROPOSED sentence almost word for word. Lines written before may stay |
| 8 | the words of the refusal of an analysis as an operand | **settled**, E4-e: the line has to begin with one of four words, and what follows "is its own". The README of E4's set says that no words are needed for a live analysis operand |
| 9 | whether a head without patterns has only variables | **settled**, MEMBERS, `head_coverage`: "A head without patterns, which a definition without parameters has, counts as one that has only variables." |
| 10 | whether a constant that is only a part of a root is that constant | **settled**, E4-c: the start uses a value if it is offered, reserved, a literal "or is inside such a value, at any depth" |

So edition 4 leaves none of the ten open: 1 and 2 are in E4-c, 3 and 6 in MEMBERS (`meaning_manifest`, `private_projection_accesses`), 5 in E4-c ("uses"), 7 in MEMBERS (`branch_position` from 0). For edition 3 their four PROPOSED sentences stay questions to the owner, since its page is frozen. INFERENCE: none is needed, because their answers and the reference's agree.

## 6. Verdict and changes

**Merge after these two changes.** Both are a few words, and neither touches the program.

1. `compare/refusals.py`, line 346: `"a4-pair"` becomes `"no-pair"`. The script draws it as a name that no evaluator knows. Main's reference has learned `a4-pair`, so it now runs five such documents (seeds 2291, 2424, 3918, 7884, 8704) that this evaluator rightly refuses. RUN with the change: 12,000 documents, no difference, exit 0.
2. `RECORD-QUESTIONS.md`, after "and the number is the line, the same at the freeze (`9ea8072cd197`) and at `8ba9ad834246`": add "On later versions of main, lines of PI from 139 on stand ten lines lower." And, if they like, one sentence at the end of the first paragraph: "The page of edition 4 answers these four too."

Text that can be sent on:

> Thank you, nnevess. This is careful work: your evaluator gave every byte of the record in the frozen set, in the second set, in the newer starts of `e3_gaps.py`, and in 6,000 more programs drawn for this review. Twelve faults that we planted in copies of your record writer were all noticed by your `record.py`.
>
> Two small things before we merge, both caused by changes on our side since you branched:
>
> 1. In `compare/refusals.py`, line 346, please take another made-up name in place of `"a4-pair"`, for example `"no-pair"`. Our reference knows `a4-pair` by now, so the script reports 10 differences on main, although your evaluator is right to refuse the name.
> 2. In `RECORD-QUESTIONS.md`, please say that on later versions of main the lines of PROGRAM-INPUT.md from 139 on stand ten lines lower. You might also like to know that the page of edition 4 answers all four of your open points.
>
> You stay the author of your commits.

**The author.** SOURCE: all 41 commits have nnevess as author and Claude as committer and co-author. A merge commit keeps them as they are. If they are joined into one, nnevess asked to stay the author, with Claude as co-author. After the join look at the author line before pushing.

**Not reasons to wait** (PROPOSED, for some other time):

- Its refusals begin with `document:`, `reader:`, `operand:`, `grounds:` or `walk:`. For edition 3 any words will do. Edition 4 counts only `refused:`, `program:`, `document:` and `reader:`, so 40 of the 231 refusals of edition 3's set would be no refusal there. If it ever takes on a4-pair, one `refused:` in front does it.
- A sum is computed before its work is checked (`add_or_sub` in `src/record/run/primitives.rs`). No line shows it, and `digit_reads` says what the schedule reads, not what the program did. So its records are evidence for the rules of the record, not for when a digit is read.
- After the merge our own texts can say more: `contrib/second-set/README.md` (line 59) names only the answers of this evaluator, and it now passes `run.py` too. `e3_gaps.py` and its `sources` say of `rust` "the end, the result, what was paid and the sample"; it now gives the whole stream.

## 7. Faults of ours

- **The frozen set of edition 3 and `e3_gaps.py` don't notice faults 6, 7 and 11**: more than eight open frames, a site visited more than 100 times, a record above three MiB. RUN: our second set, `contrib/second-set`, does notice them (2, 4 and 6 of its 140 runs fail), and so do the contributor's checks. So nothing is unwatched, but whoever runs only the frozen set, as its README allows, won't see them. The set is frozen, so such starts would belong in `e3_gaps.json`; three would do.
- **The runner of edition 3's set knows words that its README doesn't name** ("analysis as a live primitive operand"). Their question 8. It costs a line of output, not a pass. The runner and the README are frozen; edition 4's runner has dropped it.
- **PROGRAM-INPUT.md, line 153 on main, says "a root that holds a constant's content is that constant"**, which is narrower than E3-c ("the rooted compound closure") and than its own line 116. Their question 10. The reference follows E3-c. PROPOSED, for main's PROGRAM-INPUT.md, their own words: "an entry that a root reaches and that has a constant's content is that constant". Edition 3 keeps its frozen bytes.
- **The page of edition 4 has one sentence that says too much when read alone**, on calls that aren't in the list (`POINTS.md`, 3), and leaves one thing open that nobody judges (`POINTS.md`, 4).
- No fault was found in the reference evaluator, in a price, or in a stored record.
