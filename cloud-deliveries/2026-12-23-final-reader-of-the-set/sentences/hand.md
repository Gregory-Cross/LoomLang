# The five new documents, worked out from the page

Label: my reading of the page; the numbers were fixed in `makedocs.py` as the grant or expectation before the first run of the evaluator. The first run agreed.

**an-arm-in-rule-zero-with-the-name-of-its-variable.** Input 5 (width 3). f's only rule binds b0; its body is `tuple[r0,w]`, r0 analyses option.0(⟨⟩), whose first arm's binder is also written f.r0.b0. The arm reads nothing, so the document is legal (E3-a: keep the two apart). w reads the rule variable: 5, not the ⟨⟩ of the arm. Work: entry 1, local 1, call 1, tuple() 1/1, case 1+2=3/2, literal 1, local 1, tuple 3+3+3=9/3. Sum [18,6]. Result ⟨7,5⟩ (literal k is 7). The source of f.w has `rule` and no `branch_position`. 12 lines: 8 paid, rule-selection, enter, select, projection. Projection accesses 5.

**an-arm-in-rule-one-with-the-name-of-rule-zeros-variable.** d forms a.1(5): 1+1+(3+2)=7/2, call 1. Rule zero (a.0(b0)) fails with different-tag. Rule one binds u, its body r0 is an analysis of a; branch position 0 has number 1, so it is chosen and f.r0.b0 is the arm: `branch_position` 0. local u 1, local b0 1. Sum [10,2]. Result 5, 10 lines.

**a-shared-part-is-written-at-each-of-its-places.** Input 2 (width 2), three lets. x=⟨2,2⟩: 2 reads, 2+2+3=7/3. y=⟨x,x⟩: 2 reads, 1+1+3=5/3. z=option.1(y): 1 read, 3/2. ⟨z,z⟩: 2 reads, 5/3. With the entry [28,11]. Result ⟨option.1(⟨⟨2,2⟩,⟨2,2⟩⟩),option.1(⟨⟨2,2⟩,⟨2,2⟩⟩)⟩. Accesses: x 1+2·2=5, y 1+2·(1+5)=13, z 1+1+13=15, whole 1+2·(1+15)=33.

**a-pattern-is-a-variable-or-a-constructor** (`["any","y"]`) and **a-pool-entry-has-one-of-four-forms** (`["list",["n"]]`): another form of pattern or pool entry is a document error: exit 2, nothing printed. The rule is in an uncalled definition, the entry in the pool is never read.
