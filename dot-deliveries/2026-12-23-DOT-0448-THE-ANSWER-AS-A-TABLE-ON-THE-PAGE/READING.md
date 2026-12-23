# Three answers: old display vs new wire (PROPOSED plus exact hand controls)

- Old: 0. New: ["A1",[],[["n","0"]],[0]]. Longer and less immediate.
- Old: ⟨1,1⟩. New: ["A1",[],[["n","1"],["t",[0,0]]],[1]]. The duplicated 0 is a row pointer, not arithmetic zero. A tool can draw a shared arrow or print old text when small.
- Old: ⟨1,option.1(1),1,option.1(1)⟩. New: ["A1",[["option","1"]],[["n","1"],["c",0,0],["t",[0,1,0,1]]],[2]]. Read rows from zero: natural 1, option alternative 1 applied to row 0, then tuple row 2 with fields 0,1,0,1. The root is 2. See independent blind example exact raw record and old conversion.

Tables are readable with a key, not easier for small ordinary answers. For many equal subtrees the table may be the only practical representation. A presentation layer can show a tree for small values, a DAG with labels for larger ones and an explicit incomplete expansion indicator; the canonical record remains the table. Do not hide the distinction between two equal visible values and one actual body: the private first-reach list witnesses those identities separately.
