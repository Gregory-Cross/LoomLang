# Theorems and where to look

|Statement|Declaration|File|
|---|---|---|
|A returned positive means prime|LoomE4.ShelfPrime.primeRun|Shelf4/Prime/Proved.lean|
|Exact positive certificate relation on any value|LoomE4.ShelfPrime.yes_iff_good|same|
|Correct prime certificate has exact price|LoomE4.ShelfPrime.accepts|same|
|Prime same positive across editions|BothEditions.same_yes|Shelf4/Prime/Bridge.lean|
|Pell positive least solution, arbitrary content input|LoomE4.Pell576.smallestRun|Shelf4/Pell/Acceptance.lean|
|Exact input/certificate/answer relation|LoomE4.Pell576.positive_iff|same|
|Valid exact Pell answer has paired price|LoomE4.Pell576.acceptsAnswer|same|
|Valid least solution and period have exact price|LoomE4.Pell576.acceptsLeast|Shelf4/Pell/Contract.lean|
|Pell same positive across editions|PellBoth576.same_yes|Shelf4/Pell/Bridge.lean|
|Content lift/lower inverse|BothEditions.lower_lift, lift_lower|Shelf4/Content.lean|
|Prime7 exact price|LoomE4.ShelfPrime.returns7|Shelf4/Prime/Proved.lean|
|Pell admission on typed finite input|LoomE4.Pell576.entersPell|Shelf4/Pell/Contract.lean|
|Pell exact prices d2,d3,d13|LoomE4.Pell576.price2, price3, price13|Shelf4/Pell/Prices.lean|
|General actual run/value relation|LoomE4.value_plain, value_of_run, returns_of_value, value_iff_run|Shelf4/Meaning.lean|

The mathematical statement and literal positive tag, explicit Good and GoodRows relation, exact checkedRows clauses, floor, input fields, lift constructors/inverses and allowance-cut implication are checked once more in checks/Statements.lean. The first full period consequence is the prior shared E3 proof checkedComplete/checkedAnswerSmallest (Shelf/Pell/Period.lean) and the operational extraction theorem. The shared proof of Lucas/Lehmer/Pratt criterion is in E3-shelf/Shelf/Prime/Lucas.lean. These examples supplement source pins, they do not weaken any universal theorem. checks/Audit.lean walks all imported LoomE3/LoomE4/Shelf/Shelf4 declarations and refuses any added axiom.
