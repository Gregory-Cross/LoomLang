# Where each claim stands

Files without a branch are on main at `453d10ca`. Branches, at the commits read: **0705** `dot/0705-the-checker-in-lean-alone` 8e88369e, **0707** `dot/0707-against-a-new-language` 88af9392, **0710** `dot/0710-leans-own-judge` 249d1947, **0713** `dot/0713-the-article-whole` 12776825, **cards** `queue/dot-cards` 9fa3a08d. Files of the first four lie in the folder of that number under `dot-deliveries/`.

*Checked*: **ran** = I ran it here, on Linux. **read** = I read the source itself. **report** = I read only a report of it.

| # | Claim in the article | Where | Checked |
|---|---|---|---|
| 1 | Small and unfinished; a fixed price list; some steps free; stops when the next price isn't covered; keeps a log | README.md 3; compiler/m2/editions/E3/EDITION.md 27–53 | read, ran |
| 2 | Work and construction; not seconds or memory; same cost on every computer | README.md 5; EDITION.md 23–53 | read |
| 3 | Only calls can go on for ever, each costs at least 1; every run ends | README.md 5; reference/lean/E3/THEOREMS.md 9; reference/lean/E3/LoomE3/Total.lean 245 | read |
| 4 | Ethereum's gas; research treats cost as part of meaning | docs/about/IDEAS.md 348 | read there; not looked up outside |
| 5 | Prices proved for some programs, one at a time | reference/lean/E3-shelf/README.md 34–51, 64, 87, 91 | read |
| 6 | The three towns: 6,966 accepted; 4,300 rejected; ran out at 1,000 | `walk.py` here, program examples/09-shortest-walk | ran |
| 7 | Why labels rule out cheaper trips | examples/09-shortest-walk/README.md 30; argument by hand | read, by hand |
| 8 | No syntax yet, programs are JSON; the three lines | README.md 16–18, 56; examples/01-add-and-budget/program.json | read |
| 9 | The adder: price for an addition; 32, 31, 28 left; 112 for a million; 31 for 0 and 1 | EDITION.md 29; examples/01-add-and-budget/README.md 5–14; reference/lean/E3/LoomE3/Price.lean 57–64; reference/lean/E3-shelf/Shelf/First.lean 24–33 | read, ran |
| 10 | The short form 4 · (a + p + 2) from 2 upwards | INFERENCE, mine: put b = 2 and m = a into the price. Compared with the long form for 2 to 299,999 and for 2^1 to 2^2999 (`walk.py`). `price.py`: 23 inputs with exactly enough, one work less, one construction less: 69 of 69 as predicted | ran |
| 11 | The theorem: enough pays exactly, less gives no answer | `First01.whole`, Shelf/First.lean 29; in words docs/start/PROVED.md ("Returns is one word for two promises") | read; Lean itself NOT RUN |
| 12 | The route checker's limit, right evidence or wrong; 14,750 and 900 | `WalkAllowance.enough`, reference/lean/E3-shelf/Shelf/Walk/Price/Allowance.lean 8–18, 78–82; its README 64 | read; the numbers ran; Lean NOT RUN |
| 13 | Accepted means no trip is cheaper | `shelfShortestRun`, Shelf/Walk/FiniteSound.lean 73; README 60 | read; Lean NOT RUN |
| 14 | A larger allowance changes no answer | reference/lean/E3/THEOREMS.md 13; LoomE3/Allowance.lean 155 | read; Lean NOT RUN |
| 15 | Evaluator and compiler only tested, compiler unfinished; Lean text only compared | README.md 7, 54, 58; reference/lean/E3/README.md 46–48; E3-shelf/README.md 113–115 | read |
| 16 | AI agents, one person's direction; no human wrote code or rules | README.md 45; docs/about/HOW-IT-WAS-BUILT.md 3 | read |
| 17 | nnevess, with an AI agent, from the pages; the source not read | contrib/evaluator-rust/REPORT.md 3, 387 | read; their word |
| 18 | Twelve questions, eight new sentences, four old ones; the name that breaks two rules | the same, 390–412 | read |
| 19 | Ten on the log, six answered, four open until the next edition | contrib/evaluator-rust/RECORD-QUESTIONS.md 3–5, 17–28 | read |
| 20 | More than 70,000 runs with the same answers | REPORT.md 54 (71,549) | read; NOT RUN again |
| 21 | Meant for new mathematics | AGENTS.md 17; README.md 66 | read |
| 22 | No job that needs Loom found so far | 0713 ARTICLE.md 20; 0705 REPORT.md 3; 0707 REPORT.md | report |
| 23 | The checker in Lean alone: proved right, a limit on steps, six of six; Loom four, two over the log's size limit | 0705 Sound705.lean 90, Count705.lean 106, TABLE.md 17–22, REPORT.md 3 | statements read; NOT RUN. The three Loom runs of the shelf ran here with the same prices |
| 24 | The identity: 41 candidates, one left; found by algebra alone; six lines of Lean | 0707 WORKED.md 11–17, Identity707.lean | read; identity by hand; NOT RUN |
| 25 | Its own judge; `lake comparator` ten weeks earlier; much of the same work | Judge.lean first in commit 4d44ea8, 2026-12-24; Lean 4.35.0 on 2026-10-12: 0710 REPORT.md 11, 36; 0710 TABLE.md | commit read; Lean's date only as 0710 reports it |
| 26 | Nobody had looked first | cards, queue/0710-leans-own-judge.md 5 | read |
| 27 | The trials came after the language | repository begins 2026-11-11 (HOW-IT-WAS-BUILT.md 13); both trials 2026-12-24 | read |

The advice at the end is opinion, drawn from rows 22 to 27.

## The ten that matter most

Rows 3, 6, 9, 10, 11, 12, 18, 19, 23 and 25. Checked at the source as the last column says. Also ran here: the evaluator built from the repository, 13 of its own test sets, all `PASS`.

## Left out or said otherwise than the card has it

- **"Every step has a price."** README.md 3 says that some steps are free. The article says so.
- **"In public since the summer of 2025."** No file in the repository says it. 0710 dates the command in Lean itself to 2026-10-12 and says that a separate comparator came before it, without a date. So the article says "ten weeks earlier". If the earlier date is right, the article is too mild, not wrong.
- **"Ten places that could be read in two ways."** RECORD-QUESTIONS.md lists ten places where the pages *seemed* to leave a choice, and finds the answer in the pages for six. The article gives both rounds, twelve and ten. A later list of ten, about edition 4 (branch `claude/cloud-2026-12-24-ten-places`), isn't in the article.
- **"Before one real job with existing tools."** No file says that none was done in the earlier versions. The article says only that these trials came after the language.
