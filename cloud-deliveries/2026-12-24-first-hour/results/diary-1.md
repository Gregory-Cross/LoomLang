# Diary
1. LoomLang/README.md - front page
2. work/TASKS.md, tour.json, list.json - the tasks
3. docs/start/RUN.md, WRITE.md - README's reading order; need build and syntax
4. docs/start/SHEET.md, MODEL.md, examples/README.md - reference of expressions, model page, similar programs
5. docs/start/LONG-LOOPS.md (T4 has 300 items, T2 long), examples/15-divisible-by-three/README.md (mentions 'edition 4', which README/SHEET never mention: they say E3 newest), MESSAGES.md; ls compiler/m2/editions - which editions exist
6. compiler/m2/editions/E4/EDITION.md, WORDS.md, DIVISION-PRICE.md - found by ls; hint of multiplication/division; build evaluator meanwhile
   Build worked at the first try (OCaml 4.14.1).
7. reference/ocaml/linux-quickstart.py, docs/start/stream-loop.py - what limits (60 s, 64 MB) and keys; grep a4 in PROGRAM-INPUT.md, program.ml: the evaluator does take a4-pair
   FALSE/MISLEADING: README.md "Edition 3 has no multiplication", SHEET.md "Edition 3 is the newest", MESSAGES.md 'profile ... is a3b-pair or a3a-pair': a4-pair with mul/divmod exists. Only pointer: examples/README row 15 "in edition 4".
   DECISION: T1, T2 want divmod/mul: use edition 4, profile a4-pair, if it works. T3, T4 only need add/compare.
   E4 EDITION.md: read down to table E4-b only (rest: record details). It has what I need: divmod gives <q,r>, by zero gives <0,x>; same start format, only profile changes. Note it is not said there whether E4 is frozen.
   DECISION: hand-writing sites with "each site used once" is tedious -> small Python assembler (loom-1.py): nested expressions to sites, pool entries deduplicated.
   DECISIONS, algorithms: T1 Euclid with divmod. T2 square-and-multiply, tail call. T3 one walk with a bit mask of visited towns (or, shl), t<n tested BEFORE the shift; wrapper by rules turns everything except truth.1 into truth.0, because "none" is no clear no. T4 set as binary tree on the digits of x+1 (worst case independent of order), not all-pairs comparison (300 numbers -> up to 45000 compares; LONG-LOOPS warns about record size).
   T4 needs mul/div for halving -> a4-pair everywhere.
RUNS t1-1..t4-1 (stream-loop.py): all four right at the first try, checked against Python: 1081112479692047; 470140015711; truth.1 (length 72 = limit 72); 152.
Next: gen-2.py: five+ wrong claims for T3 (t3-w*.json), small inputs for the rest, t2 under a3b-pair to see the message.
gen-2.py: 66 runs, all with the ending I had written down beforehand, except t2-a3b, the deliberate wrong-profile run:
   "Refused: program: unknown E3 primitive at /program/definitions/main/sites/s6/1". Cause known: divmod under a3b-pair. MESSAGES.md answers "prim takes only add, sub and compare. To multiply, use a loop": that sends a reader AWAY from a4-pair, the actual one-word fix.
   t4-not-a-number: a list with a tuple in it gives option.0, no count (intended, not a clear message).
8. playground/README.md (grep only): playground refuses/doesn't know a4-pair, so my starts can't be stepped through there. No page says so for example 15.
Wrong turns: none in the runs. Time went into reading; the one real search was for whether multiplication exists.
Not opened: RECORD.md, ENDINGS.md, E3 EDITION.md, the other examples, MEMBERS/WORDS/DIVISION-PRICE (step 6 announced the last two; only counted with wc, and their hits in grep).
Correction: gen-2.py made 68 runs (45 T3, 8 T1/T2 list entries counted wrongly above), 67 as predicted plus the deliberate t2-a3b.
Lines: README.md:11 and SHEET.md:5 "edition 3 ... newest"; WRITE.md:49 "not multiply"; MODEL.md:86 "no multiplication and no division"; MESSAGES.md:39 and :64.
