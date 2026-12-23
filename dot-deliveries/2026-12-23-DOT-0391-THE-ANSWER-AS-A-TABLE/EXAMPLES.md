## 1. zero
Long ordered roots: ['0']
A1 (LF implied): ["A1",[],[["n","0"]],[0]]
Find root 0 at path [] (zero-based).

## 2. seven
Long ordered roots: ['7']
A1 (LF implied): ["A1",[],[["n","7"]],[0]]
Find root 0 at path [] (zero-based).

## 3. empty
Long ordered roots: ['⟨⟩']
A1 (LF implied): ["A1",[],[["t",[]]],[0]]
Find root 0 at path [] (zero-based).

## 4. ordered-pair
Long ordered roots: ['⟨1,2⟩']
A1 (LF implied): ["A1",[],[["n","1"],["n","2"],["t",[0,1]]],[2]]
Find root 0 at path [1] (zero-based).

## 5. shared-pair
Long ordered roots: ['⟨⟨1,2⟩,⟨1,2⟩⟩']
A1 (LF implied): ["A1",[],[["n","1"],["n","2"],["t",[0,1]],["t",[2,2]]],[3]]
Find root 0 at path [1, 0] (zero-based).

## 6. none
Long ordered roots: ['option.0(⟨⟩)']
A1 (LF implied): ["A1",[["option","0"]],[["t",[]],["c",0,0]],[1]]
Find root 0 at path [0] (zero-based).

## 7. unicode-case
Long ordered roots: ['雪.1(雪.2(20))']
A1 (LF implied): ["A1",[["雪","2"],["雪","1"]],[["n","20"],["c",0,0],["c",1,1]],[2]]
Find root 0 at path [0, 0] (zero-based).

## 8. mixed
Long ordered roots: ['⟨c.1(3),3,⟨⟩,c.1(3)⟩']
A1 (LF implied): ["A1",[["c","1"]],[["n","3"],["c",0,0],["t",[]],["t",[1,0,2,1]]],[3]]
Find root 0 at path [3, 0] (zero-based).

## 9. failure-arguments
Long ordered roots: ['c.0(⟨1,2⟩)', '⟨1,2⟩', '1']
A1 (LF implied): ["A1",[["c","0"]],[["n","1"],["n","2"],["t",[0,1]],["c",0,2]],[3,2,0]]
Find root 0 at path [0, 1] (zero-based).

## 10. depth4
Long ordered roots: ['⟨⟨⟨⟨1,1⟩,⟨1,1⟩⟩,⟨⟨1,1⟩,⟨1,1⟩⟩⟩,⟨⟨⟨1,1⟩,⟨1,1⟩⟩,⟨⟨1,1⟩,⟨1,1⟩⟩⟩⟩']
A1 (LF implied): ["A1",[],[["n","1"],["t",[0,0]],["t",[1,1]],["t",[2,2]],["t",[3,3]]],[4]]
Find root 0 at path [1, 0, 1, 1] (zero-based).

