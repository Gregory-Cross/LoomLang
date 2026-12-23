"""text_corrections.py TEXT_FOLDER : each correction of the third text, in every file that carries the sentence. Old text must occur once in each."""
import sys,pathlib
root=pathlib.Path(sys.argv[1])
C=[
('F1',['pages/CHANGED-SENTENCES.md','pages/changes.py'],'Every sentence of a page holds for a4-pair too, except where this list gives another one.',
 'Every sentence of a page holds for a4-pair too, except where this list gives another one or EDITION.md says otherwise. So TUPLE and CASE let an equal value return the reference of the first one, but under a4-pair each formation takes a new name (E4-c). SHIFT writes a small end of a certified stop as a number, a4-pair always as an expression (E4-b). COMPARE allows a proof by identity, a4-pair shows the digits (E4-b).'),
('F2',['EDITION.md'],'In the projection, `stop` has only the cause.','In the projection, the `stop` of an interruption has only the cause, and that of a refusal only the axis.'),
('C1',['EDITION.md'],'Both operands have the same name if the child is a read; a child that forms a value forms two, with two names.',
 'Each reach gives its own value by E4-c: a read gives the same name twice, and a child that ends in a formation gives two names.'),
('C2',['EDITION.md'],'The ranges are those of the schedule that the price counts.','The ranges are those of the schedule that the price counts. The price can reserve steps that are not made, as in the second pass of a product with a factor 0.'),
('C3',['EDITION.md'],'the event has no phase: `fragments` is `[]`','the event reaches no phase of E4-b: `phase` is `HostStop`, `fragments` is `[]`'),
('M1',['EDITION.md'],'It may do without some digits of a range, for example when a difference is 0.','It may do without some digits of a range, for example when a difference is 0. To work out a width or the zero mark from a stored word is a read of the header and not of a digit.'),
('L1',['EDITION.md'],'When a run meets one, the run is incomplete, and no comparison counts it, neither as agreement nor as a difference.',
 'When a run meets one, the run is incomplete, and no comparison counts it, neither as agreement nor as a difference. Such a run is no refusal: it writes no further line and no projection, and the build says outside the record which limit was met, at which site and visit.'),
('R1',['MEMBERS.md','members/render.py'],'When a run stops, one `analysis-subject-cut` for each analysis whose subject is still being evaluated, the innermost first.',
 'When a run stops, one `analysis-subject-cut` for each analysis that was entered and has not selected yet, the innermost first. So a stop at `commit` of the event that gives the subject still has the cut.'),
('M2',['BUILD-ORDER.md'],'`drop-least`, `without-constants`, and `ruled-call-refused` for the reference only','`drop-least`, `without-constants`, `bare-none`, `branch-payload`, `never-selected`, and `ruled-call-refused` for the reference only'),
]
for name,files,old,new in C:
    for f in files:
        p=root/f; t=p.read_bytes().decode(); assert t.count(old)==1,(name,f,t.count(old)); p.write_bytes(t.replace(old,new).encode())
print(len(C),'corrections in')
