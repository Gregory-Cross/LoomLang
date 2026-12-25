from pathlib import Path
p=Path('q0714'); src=p/'inputs'; dst=p/'revised'
changes={
'README.md':[
('Loom is a small, unfinished language for exact computations.','Loom is a small research language for exact computations.'),
("The aim is that others can check a run from its record; today you can check part of it.","Others can check parts of a run from its record; the record alone does not prove the result or its origin."),
('Under the rules, every run ends.','Under the written rules, a run with finite allowances cannot keep calling forever.'),
('so it is the same on every one.','so the specified cost is independent of the computer.'),
('And whoever gets a result also gets a list of what was done for it.','The reference evaluator records the steps of a completed run.'),
('Everything outside a frozen edition may still change.','The other specification material remains draft.'),
('A more useful program','A certificate-checking program'),
("The program checks the evidence, and you needn't trust whoever found it.","The program checks the evidence independently of whoever found it, subject to the correctness of the checker, the input and the evaluator."),
('None yet. Programs are JSON files.','No separate textual syntax is implemented. Programs are JSON files.'),
('## Where it wants to go','## What remains of the design'),
('Programs, theorems and compiled output are to be entries in one store, and each fact about them a *claim* that carries its evidence. There are no types. Five separate views take their place: meaning, effects, usage, representation and evidence. A faster way to run a program is to be allowed only with evidence that it gives the same answers. A compiled program must agree with the evaluator; it may stop earlier only for a resource that it declares, such as memory.','It describes a proposed store for programs, theorems and compiled output, with evidence-bearing claims; five views of meaning, effects, usage, representation and evidence in place of types; and checked licenses for optimizations. Agreement with the evaluator, allowing declared resource stops, is a design requirement, not a proved property of the compiler.'),
('The longer-term aim is called **SkeinLab**: to use the same machinery to describe hard problems in other mathematical structures, such as a geometry, and to look for the connections that such a description reveals.','The design also explored **SkeinLab**: describing hard problems in other mathematical structures and looking for connections.'),
('The design is much larger than what runs.','Loom is being finished in this form: the runnable language, written rules, proofs, examples and design are kept for others to inspect and reuse. The research trials found no mathematical task requiring Loom; questions about the work are welcome.\n\nThe design is much larger than what runs.'),
],
'examples/README.md':[
('Any computer algebra system answers these small questions at once.','These mathematical tasks are not presented as requiring Loom.'),
('every run leaves a list of its steps and what each cost','a completed reference run leaves a list of its steps and what each cost'),
('A run pays *work* for effort and *construction* for each new value','A run pays *work* for rule-defined operations and *construction* for newly formed logical cells'),
('What a yes means there is proved as well, for the program and the written rules, not for the evaluator.','See each page for the proved statement and its scope: these proofs concern the program and the written rules, not the evaluator.'),
("You needn't take our word for them:","To examine the evidence:"),
],
'docs/start/RECORD.md':[
('That shows that nobody changed the record, but you still have to trust the evaluator. A program that checks a whole record against its start, without running it again, is not in this repository yet.','Matching bytes establish agreement with that replay, not the origin of the record or the correctness of the evaluator. The guide to checking E3 records describes further checks; the sum checker here is not a full independent record checker.'),
('No edition limits it yet','Neither frozen edition limits it'),
],
'docs/start/WRITE.md':[('Loom has no written syntax yet.','Loom has no separate textual syntax.')],
'docs/start/COMPILE.md':[('Compiling takes one to two seconds. It pays for long runs:','In the reported trials compiling took one to two seconds. One long-run comparison:')],
'docs/start/EDITION-4.md':[('so every program for edition 3 runs on edition 4 for the same price.','so the shared operations retain their specified prices.'),('Each check takes less than a minute.','In the reported trials each check took less than a minute.')],
'docs/start/PROVE.md':[("The proof needn't be done again.",'The proof can be carried across a checked correspondence, as below.')],
'docs/start/RUN-SHEET.md':[('none of its four files was changed since.','the four files agree with the fingerprints in that sheet.'),("compiled Loom programs can't have a sheet yet.",'compiled Loom programs are not covered by this tool.')],
'docs/start/RUN.md':[("To check them takes only a few products and sums, and you needn't trust whoever found them.",'To check them takes only a few products and sums, independently of whoever found them.'),('The first takes a minute and needs only a browser.','The first needs only a browser.'),('It takes a few seconds.','In the reported Linux trial it took a few seconds.'),('## A program worth running','## A program worth running')],
}
for f,reps in changes.items():
 s=(src/f).read_text()
 for old,new in reps:
  assert s.count(old)==1,(f,old,s.count(old))
  s=s.replace(old,new)
 if s!=(src/f).read_text():
  out=dst/f; out.parent.mkdir(parents=True,exist_ok=True); out.write_text(s)
