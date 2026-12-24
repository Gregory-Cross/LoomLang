# Definition bindings

pins.json binds full bytes and byte lengths of every Lean source in the three installed sibling source trees plus every source file, data program, fixture, statement, check script and README of this new folder. The delivery manifest binds pins.json itself. The actual theorem declarations, not aliases to vague unchecked specifications, are in checks/Statements.lean. A changed dependency source, even one that still compiles, must not silently acquire this package's authority.

|Definition family|Pinned file(s) relative to reference/lean|
|---|---|
|Content Value, Choice, Pair; expression and Program|E4/LoomE4/Value.lean, Program.lean; E3 counterpart borrowed where specified|
|Runs, actual transitions and trace, two coordinates, cut and Returns/Behaves|E4/LoomE4/Run.lean, Rules.lean, Allowance.lean, Refused.lean and corresponding E3/LoomE3 files read by Borrow|
|Admission, screening and schedule|E4/LoomE4/Admission.lean and E3/LoomE3/Admission.lean|
|Actual primitive price and resulting value|E4/LoomE4/Price.lean, Width.lean, Digits.lean, DivisionRange.lean, LongProduct/Division plus E3 borrowed price source|
|Program.value, Gives and branch/operand order|E4-shelf/Shelf4/Meaning.lean, Reading.lean, Prim.lean; existing E3-shelf/Shelf/Meaning.lean, Reading.lean|
|PrimeNat|E3-shelf/Shelf/Prime/Lucas.lean (same mathematical proof, current citation wording)|
|Prime Good, GoodRows, question, yes|E4-shelf/Shelf4/Prime/Tree.lean, Proved.lean; E3-shelf/Shelf/Prime matching files|
|Actual resolved prime AST|E4-shelf/Shelf4/Prime/Program.lean, data/program-08.json, compared by independent constructor stream|
|Pell input, actual program/yes, natural triple encoding|E4-shelf/Shelf4/Pell/Main.lean, Input.lean, Helpers.lean, Program.lean, data/program-10.json|
|Pell floor, recurrence state, data, period, rowOK and checkedRows, answer|E3/LoomE3/Programs/Pell.lean; E3-shelf/Shelf/Pell/Period.lean, not copied|
|E3 Pell resolved value proof|E3-shelf/Shelf/Pell/Values.lean, Shelf10.lean, LoopBridge.lean; new E4-shelf/Shelf4/Compat/* adapters with no E3 edits|
|Cross-edition actual content translation|E4-shelf/Shelf4/Content.lean and both Bridge.lean modules|

The two exact program SHA hashes are files bound by 0568's manifest and again in pins.json. Input/output semantic correspondence here is on the resolved constructors, not arbitrary raw source bytes or records. Mutation checks separately change definitions/source semantics and detect kernel or constructor mismatch; a mere SHA refusal is not counted as one of the ten.
