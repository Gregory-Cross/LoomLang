# REVIEW of result 0338: the public page on certified answers for linear systems

Reader 5. Delivery: dot-deliveries/2026-12-23-DOT-0338-LINEAR-SYSTEMS-THE-PAGE-FOR-THE-PUBLIC. Line numbers are those of the delivered files. Labels: SOURCE read, INFERENCE derived or measured by me, PROPOSED.

## Verdict: RETURN
The mathematics, the checker, the prices and the record claims are right. The instructions fail at the first command.

**F1. FIRST-EXAMPLE.md:62 (and :80) fail when the page is followed; the fault is made by :48-49.** The visitor is told to copy the files of the folder. The folder already contains example.start.json and wrong.start.json, and make-start.py:68 refuses to overwrite. Result: `Cannot write start: [Errno 17] File exists: 'example.start.json'`, exit 2.
**It can also mislead.** If the visitor first edits example.json, line 62 refuses, and line 63 still runs the shipped old start. I edited it to the solvable system with right sides 1,1,1 and x=(-1,1,0): the screen then said `contradiction.0(⟨⟩)`. The checker is not at fault; the page's two commands are. SOURCE of the oversight: REPORT.md:26, the author's replay had "no prior generated starts".

**F2. FIRST-EXAMPLE.md:45-47: the visitor cannot start.** The evaluator "must already exist". The linked tutorial builds OCaml and three other packages ("may exceed half an hour"). INFERENCE, measured:
- On Ubuntu 24.04 the distribution's OCaml 4.14.1 is enough: the tutorial's own prepare.py and build.sh, with /usr as the prefix, build the evaluator in 2 seconds. Its record of the example is byte-identical to the delivered one.
- No evaluator is needed for a first look. The browser playground in the same repository opened all my starts, with the same answers, prices and step counts as the reference evaluator.

**F3. run.py:9 and page :77: the 8 MB limit ends most real trials.** 2x2 to 4x4 systems with entries up to 9 pass; every 5x5 and 6x6 one stopped with `Incomplete or refused before record`, as did 300x=90000. The limit is on the file, not on the checker: the playground does the same 5x5 (2,780 steps) and an 8x8. With 64 MB the 5x5, the 6x6 and 300x=90000 pass (size5.log, size5-patched.log).

## Is it right?
Yes. 80 sentences and commands judged one by one (SENTENCES.md): 73 true, 4 unclear, 3 false, and the three false ones are F1. The false claim of 0317 about the record is corrected, and the new demonstration holds: the starts 0x=6 and 0x=7 differ only in one pool entry and give the same 161,565 bytes.

## Can we use it, and for what?
- The checker: yes, for "this system has / has no rational solution", for small integers.
- make-start.py: yes. 300 of 300 random starts hold exactly the given system, certificate, program and constants, and the preview was right each time.
- The page as the public's **first example: not as it stands; yes with 0338.patch.** The opening (lines 1-41) is good: a mathematician sees within a minute what a certificate is and why it matters. In the way stand F1, F2, F3, and that the page never says where a certificate comes from or which part of the output is the answer.

## What must be corrected first
0338.patch does all of this (changes FIRST-EXAMPLE.md, make-start.py, run.py, PROGRAM.md; checker data untouched):
1. browser first, with the shipped starts: nothing to install;
2. the visitor's own system next, with a rule for finding a certificate by row reduction;
3. then the reference evaluator, with the complete commands for Ubuntu 24.04;
4. new output names, and `&&` between the two commands, so that a refused start is never followed by a run of an old one;
5. run.py says the meaning in words, says which limit was hit, allows 64 MB, and leaves no files behind when the evaluator's path is wrong;
6. make-start.py refuses a key that stands twice, names unknown keys, accepts a byte mark at the start of the file;
7. "separate proof" at :91 becomes "demonstration"; the lock is dropped, since a visitor is alone.

I ran every command block of the patched page literally in empty folders (replay5.py, replay5.log), except the line `sudo apt install`. Accepted: the example, 0x=6, 0x=7 and my own system; not accepted: the wrong certificate. The same tool commands with the same names again: refused, and nothing ran. Prices equal those on the page. The page becomes 120 lines, make-start.py 79. It needs new bindings in a new folder. The ZIP link names the branch; it must be changed if the page moves to main.

## Smaller faults
| Where | Fault |
|---|---|
| make-start.py:66 | a key that stands twice: the last one wins silently. With two "A" the start holds only the second |
| make-start.py:9-10 | an extra key such as "comment" gives "need A, b and certificate", though all three are there |
| make-start.py:69 | "NOT a certificate" does not say that the system's own status is untouched; run.py prints `truth.0(⟨⟩)` with no word of meaning |
| make-start.py:66, :71 | a byte mark at the start (some Windows editors) is refused with a remark for programmers; 200,000 nested brackets give a traceback |
| run.py:13-17 | a wrong evaluator path gives a traceback and leaves two files, so the corrected second try says "Output already exists" |
| run.py:20 | "Incomplete or refused before record" does not say which |
| PROGRAM.md:2, :31 | name PROGRAM-SCALAR.json, checker.py and starts/, which are not in this folder |
| page :56-57 | "build slot", a lock: the team's habits, of no use to a visitor |
| page :70 | the key "n", needed for a system without equations, is not mentioned |

## The earlier review of 0317: were its corrections made?
| Correction | Made? | Where |
|---|---|---|
| F1 false claim about the input in the record | yes | :90-100, with its own demonstration |
| F2 link the proof, say what is trusted | yes | :28-30 |
| F3 a first example that shows something | yes | :1-15 |
| F4 a way to try one's own system | half: tool made; the playground is not led with, but named and declared untested (:47); the lock is explained, the toolchain is still a detour | :43-64 |
| F5 line 37 meaning of truth.0 | yes | :37 |
| F5 line 38 option.0; line 39 both kinds of stop | yes | :40 |
| F5 line 33 "the old checker"; 118, 125, 126 internal matters | removed; "build slot" and "workshop" are new ones | :50-57 |
| F5 line 46 argument written out | yes | :23 |
| F5 line 30 list of operations; 142 digests of the executable | passages no longer there | |
| F6 reason why a wrong kind is never accepted | yes | PROOF.md:12 |
| Table with right sides 1,1,1 (0=0 proves nothing) | not taken; optional | |
| Four prices for growing numbers | not taken; only words at :76 | |

## What I did
Expected mathematics and planted faults first (EXPECTED.md). Then the page as an outsider (DIARY.md).
- **Checker** (search5.log; my own evaluator graph5.py against the two definitions): all systems of 8 shapes up to 2x1 and 1x2 with entries -1, 0, 1, denominators 0, 1, 2, all certificates in that range: 2,544 cases, 196 solution, 204 contradiction, 2,144 not accepted. 700 random systems, 1x1 to 4x4: 264, 168, 268. No difference and no false answer; none capped. Reference evaluator on 120 of the random ones with starts that I built myself: 46 solution, 24 contradiction, 50 not accepted, no difference.
- **Planted faults**: in the judge, denominator 0 allowed 238 differences, ub≠0 dropped 236, one column skipped 329. Input altered for the reference run (40 cases): 13 differences. b changed in the comparison of starts: noticed 300 of 300 times.
- **Tool** (tool5.log): 40 listed inputs: 25 refused in words, 1 traceback, 14 starts. Booleans, 1.0, 1e3, strings, NaN, Infinity, 1/2, denominators 0 and -1, ragged rows, wrong lengths, both kinds of certificate, UTF-16, an empty file: refused, exit 2, no file. m=0, n=0, CRLF, 2^62, 10^30: right start, right answer. An existing file is left untouched. No start differed from what the JSON reader delivered; only the doubled key drops something in silence.
- **Guards of the checker not removed again**: PROGRAM-FULL.json has SHA-256 12be47306ae5439742bbd63eb00dca40da246db0d9d5891b6ea297290ca341f6, equal to that of 0317 (taken anew from its public commit). The earlier review removed each of the 18: 16 gave a wrong acceptance that was found, 2 are redundant.
- **Records**: the 7 shipped ones have the length and SHA-256 of their receipts; four compared with my own runs are identical byte for byte. All 84 output bindings match.

## NOT RUN
- install-tools.sh to its end: the server of GMP is not reachable from my machine. `sudo apt install`: the packages were present.
- Windows, macOS, other browsers, OCaml other than 4.14.1.
- The certificates of systems beyond 8x8.
- The author's scripts other than make-start.py and run.py.

Lessons: replay a page's commands in the folder that the visitor will really have, shipped outputs included; a refused first command must stop the second.
New ideas: PROPOSED: replay5.py takes the command blocks out of a page and runs them literally; each public page could carry such a check. PROPOSED: the evaluator route with the distribution's OCaml 4.14.1 belongs in the tutorial of 0311 too; it saves half an hour and three needless packages.
