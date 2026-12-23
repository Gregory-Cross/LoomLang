import pathlib,sys,json,hashlib
q=pathlib.Path(sys.argv[1]).resolve(); d=q/'delivery'; b=q/'prepared/staged/program.ml'
orig=b.read_text(); new=orig
rules=[
('length-value','let value = Core.value (string_of_int arity) in','let value = Core.value (string_of_int (if Fault.which >= 1 && Fault.which <= 20 && arity = Fault.which + 7 then arity-1 else arity)) in'),
('length-work','let q = Nat.add Nat.one size, size in','let q = Nat.add (Nat.of_int (if Fault.which >= 21 && Fault.which <= 40 && arity = Fault.which - 13 then 2 else 1)) size, size in'),
('tuple-work','Nat.add total (Nat.of_int (j + 1))','Nat.add total (Nat.of_int (if Fault.which >= 41 && Fault.which <= 60 && j = Fault.which - 33 then j else j + 1))'),
('tuple-construction','let _loom_ord5_286342_1 = (Nat.of_int (j + 1)) in','let _loom_ord5_286342_1 = (Nat.of_int (if Fault.which >= 61 && Fault.which <= 80 && j = Fault.which - 53 then j + 2 else j + 1)) in'),
('add-work','let work = price.Difference.work in','let work = if adding && Fault.which >= 81 && Fault.which <= 100 && max left_width right_width = Fault.which - 73 then Nat.add Nat.one price.Difference.work else if not adding && Fault.which >= 101 && Fault.which <= 120 && max left_width right_width = Fault.which - 93 then Nat.add Nat.one price.Difference.work else price.Difference.work in'),
]
for k,x,y in rules:
 assert new.count(x)==1,(k,new.count(x));new=new.replace(x,y)
(d/'PROGRAM.patch').write_text(''.join(__import__('difflib').unified_diff(orig.splitlines(True),new.splitlines(True),fromfile='baseline/program.ml',tofile='mutant/program.ml')))
(d/'SOURCE.sha256').write_text(hashlib.sha256(new.encode()).hexdigest()+'\n')
catalog=[dict(id=i, family=['length-value','length-work','tuple-work','tuple-construction','add-work','sub-work'][(i-1)//20],edge=(i-1)%20+8) for i in range(1,121)]
(d/'CATALOG.json').write_text(json.dumps(catalog,indent=2)+'\n')
(q/'program-mutant.ml').write_text(new)
