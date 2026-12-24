import Shelf.Meaning

open LoomE3

set_option maxRecDepth 100000

set_option maxHeartbeats 20000000

namespace Generated

-- eq(a, b)

def «body_eq» : Expr :=
  (.caseOf ⟨"eq", "s0"⟩ (.prim ⟨"eq", "s1"⟩ .compare (.loc ⟨"eq", "s2"⟩ 0) (.loc ⟨"eq", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"eq", "s4"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"eq", "s5"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"eq", "s6"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_eq» : Def := ⟨"eq", 2, .plain «body_eq»⟩

-- le(a, b)

def «body_le» : Expr :=
  (.caseOf ⟨"le", "s0"⟩ (.prim ⟨"le", "s1"⟩ .compare (.loc ⟨"le", "s2"⟩ 0) (.loc ⟨"le", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"le", "s4"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"le", "s5"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"le", "s6"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_le» : Def := ⟨"le", 2, .plain «body_le»⟩

-- lt(a, b)

def «body_lt» : Expr :=
  (.caseOf ⟨"lt", "s0"⟩ (.prim ⟨"lt", "s1"⟩ .compare (.loc ⟨"lt", "s2"⟩ 0) (.loc ⟨"lt", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.lit ⟨"lt", "s4"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.lit ⟨"lt", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (2, (.lit ⟨"lt", "s6"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_lt» : Def := ⟨"lt", 2, .plain «body_lt»⟩

-- xor(a, b)

def «body_xor» : Expr :=
  (.caseOf ⟨"xor", "s0"⟩ (.call ⟨"xor", "s1"⟩ 0 [(.loc ⟨"xor", "s2"⟩ 0), (.loc ⟨"xor", "s3"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"xor", "s4"⟩ (.nat 1))), (1, (.lit ⟨"xor", "s5"⟩ (.nat 0)))] none)

def «definition_xor» : Def := ⟨"xor", 2, .plain «body_xor»⟩

-- bridge(a)

def «body_bridge» : Expr :=
  (.loc ⟨"bridge", "s0"⟩ 0)

def «definition_bridge» : Def := ⟨"bridge", 1, .plain «body_bridge»⟩

-- vecScan(X, n, i)

def «body_vecScan» : Expr :=
  (.caseOf ⟨"vecScan", "s0"⟩ (.prim ⟨"vecScan", "s1"⟩ .compare (.loc ⟨"vecScan", "s2"⟩ 2) (.loc ⟨"vecScan", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"vecScan", "s4"⟩ (.call ⟨"vecScan", "s5"⟩ 1 [(.get ⟨"vecScan", "s6"⟩ (.loc ⟨"vecScan", "s7"⟩ 1) (.loc ⟨"vecScan", "s8"⟩ 3)), (.lit ⟨"vecScan", "s9"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"vecScan", "s10"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"vecScan", "s11"⟩ 5 [(.loc ⟨"vecScan", "s12"⟩ 2), (.loc ⟨"vecScan", "s13"⟩ 3), (.prim ⟨"vecScan", "s14"⟩ .add (.loc ⟨"vecScan", "s15"⟩ 4) (.lit ⟨"vecScan", "s16"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"vecScan", "s17"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"vecScan", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_vecScan» : Def := ⟨"vecScan", 3, .plain «body_vecScan»⟩

-- vec(X, n)

def «body_vec» : Expr :=
  (.caseOf ⟨"vec", "s0"⟩ (.call ⟨"vec", "s1"⟩ 0 [(.len ⟨"vec", "s2"⟩ (.loc ⟨"vec", "s3"⟩ 0)), (.loc ⟨"vec", "s4"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"vec", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"vec", "s6"⟩ 5 [(.loc ⟨"vec", "s7"⟩ 1), (.loc ⟨"vec", "s8"⟩ 2), (.lit ⟨"vec", "s9"⟩ (.nat 0))]))] none)

def «definition_vec» : Def := ⟨"vec", 2, .plain «body_vec»⟩

-- matrixScan(G, m, n, i)

def «body_matrixScan» : Expr :=
  (.caseOf ⟨"matrixScan", "s0"⟩ (.prim ⟨"matrixScan", "s1"⟩ .compare (.loc ⟨"matrixScan", "s2"⟩ 3) (.loc ⟨"matrixScan", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"matrixScan", "s4"⟩ (.call ⟨"matrixScan", "s5"⟩ 6 [(.get ⟨"matrixScan", "s6"⟩ (.loc ⟨"matrixScan", "s7"⟩ 1) (.loc ⟨"matrixScan", "s8"⟩ 4)), (.loc ⟨"matrixScan", "s9"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"matrixScan", "s10"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"matrixScan", "s11"⟩ 7 [(.loc ⟨"matrixScan", "s12"⟩ 2), (.loc ⟨"matrixScan", "s13"⟩ 3), (.loc ⟨"matrixScan", "s14"⟩ 4), (.prim ⟨"matrixScan", "s15"⟩ .add (.loc ⟨"matrixScan", "s16"⟩ 5) (.lit ⟨"matrixScan", "s17"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"matrixScan", "s18"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"matrixScan", "s19"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_matrixScan» : Def := ⟨"matrixScan", 4, .plain «body_matrixScan»⟩

-- matrix(G, m, n)

def «body_matrix» : Expr :=
  (.caseOf ⟨"matrix", "s0"⟩ (.call ⟨"matrix", "s1"⟩ 0 [(.len ⟨"matrix", "s2"⟩ (.loc ⟨"matrix", "s3"⟩ 0)), (.loc ⟨"matrix", "s4"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"matrix", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"matrix", "s6"⟩ 7 [(.loc ⟨"matrix", "s7"⟩ 1), (.loc ⟨"matrix", "s8"⟩ 2), (.loc ⟨"matrix", "s9"⟩ 3), (.lit ⟨"matrix", "s10"⟩ (.nat 0))]))] none)

def «definition_matrix» : Def := ⟨"matrix", 3, .plain «body_matrix»⟩

-- weight(X, n, i, w)

def «body_weight» : Expr :=
  (.caseOf ⟨"weight", "s0"⟩ (.prim ⟨"weight", "s1"⟩ .compare (.loc ⟨"weight", "s2"⟩ 2) (.loc ⟨"weight", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.call ⟨"weight", "s4"⟩ 9 [(.loc ⟨"weight", "s5"⟩ 1), (.loc ⟨"weight", "s6"⟩ 2), (.prim ⟨"weight", "s7"⟩ .add (.loc ⟨"weight", "s8"⟩ 3) (.lit ⟨"weight", "s9"⟩ (.nat 1))), (.prim ⟨"weight", "s10"⟩ .add (.loc ⟨"weight", "s11"⟩ 4) (.get ⟨"weight", "s12"⟩ (.loc ⟨"weight", "s13"⟩ 1) (.loc ⟨"weight", "s14"⟩ 3)))])), (1, (.loc ⟨"weight", "s15"⟩ 4)), (2, (.lit ⟨"weight", "s16"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_weight» : Def := ⟨"weight", 4, .plain «body_weight»⟩

-- zeroRows(G, n, m, i)

def «body_zeroRows» : Expr :=
  (.caseOf ⟨"zeroRows", "s0"⟩ (.prim ⟨"zeroRows", "s1"⟩ .compare (.loc ⟨"zeroRows", "s2"⟩ 3) (.loc ⟨"zeroRows", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"zeroRows", "s4"⟩ (.call ⟨"zeroRows", "s5"⟩ 0 [(.call ⟨"zeroRows", "s6"⟩ 9 [(.get ⟨"zeroRows", "s7"⟩ (.loc ⟨"zeroRows", "s8"⟩ 1) (.loc ⟨"zeroRows", "s9"⟩ 4)), (.loc ⟨"zeroRows", "s10"⟩ 2), (.lit ⟨"zeroRows", "s11"⟩ (.nat 0)), (.lit ⟨"zeroRows", "s12"⟩ (.nat 0))]), (.lit ⟨"zeroRows", "s13"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"zeroRows", "s14"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"zeroRows", "s15"⟩ 10 [(.loc ⟨"zeroRows", "s16"⟩ 2), (.loc ⟨"zeroRows", "s17"⟩ 3), (.loc ⟨"zeroRows", "s18"⟩ 4), (.prim ⟨"zeroRows", "s19"⟩ .add (.loc ⟨"zeroRows", "s20"⟩ 5) (.lit ⟨"zeroRows", "s21"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"zeroRows", "s22"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"zeroRows", "s23"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_zeroRows» : Def := ⟨"zeroRows", 4, .plain «body_zeroRows»⟩

-- colParity(G, coef, m, i, j, p)

def «body_colParity» : Expr :=
  (.caseOf ⟨"colParity", "s0"⟩ (.prim ⟨"colParity", "s1"⟩ .compare (.loc ⟨"colParity", "s2"⟩ 4) (.loc ⟨"colParity", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"colParity", "s4"⟩ 11 [(.loc ⟨"colParity", "s5"⟩ 1), (.loc ⟨"colParity", "s6"⟩ 2), (.loc ⟨"colParity", "s7"⟩ 3), (.loc ⟨"colParity", "s8"⟩ 4), (.prim ⟨"colParity", "s9"⟩ .add (.loc ⟨"colParity", "s10"⟩ 5) (.lit ⟨"colParity", "s11"⟩ (.nat 1))), (.caseOf ⟨"colParity", "s12"⟩ (.call ⟨"colParity", "s13"⟩ 0 [(.get ⟨"colParity", "s14"⟩ (.loc ⟨"colParity", "s15"⟩ 2) (.loc ⟨"colParity", "s16"⟩ 5)), (.lit ⟨"colParity", "s17"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.loc ⟨"colParity", "s18"⟩ 7)), (1, (.call ⟨"colParity", "s19"⟩ 3 [(.loc ⟨"colParity", "s20"⟩ 7), (.get ⟨"colParity", "s21"⟩ (.get ⟨"colParity", "s22"⟩ (.loc ⟨"colParity", "s23"⟩ 2) (.loc ⟨"colParity", "s24"⟩ 6)) (.loc ⟨"colParity", "s25"⟩ 5))]))] none)])), (1, (.loc ⟨"colParity", "s26"⟩ 6)), (2, (.lit ⟨"colParity", "s27"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_colParity» : Def := ⟨"colParity", 6, .plain «body_colParity»⟩

-- wordScan(G, coef, word, m, n, i, w)

def «body_wordScan» : Expr :=
  (.caseOf ⟨"wordScan", "s0"⟩ (.prim ⟨"wordScan", "s1"⟩ .compare (.loc ⟨"wordScan", "s2"⟩ 5) (.loc ⟨"wordScan", "s3"⟩ 4)) ⟨"order", 3⟩ [(0, (.letIn ⟨"wordScan", "s4"⟩ (.get ⟨"wordScan", "s5"⟩ (.loc ⟨"wordScan", "s6"⟩ 3) (.loc ⟨"wordScan", "s7"⟩ 6)) (.caseOf ⟨"wordScan", "s8"⟩ (.call ⟨"wordScan", "s9"⟩ 0 [(.loc ⟨"wordScan", "s10"⟩ 0), (.call ⟨"wordScan", "s11"⟩ 11 [(.loc ⟨"wordScan", "s12"⟩ 2), (.loc ⟨"wordScan", "s13"⟩ 3), (.loc ⟨"wordScan", "s14"⟩ 5), (.loc ⟨"wordScan", "s15"⟩ 7), (.lit ⟨"wordScan", "s16"⟩ (.nat 0)), (.lit ⟨"wordScan", "s17"⟩ (.nat 0))])]) ⟨"truth", 2⟩ [(0, (.lit ⟨"wordScan", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"wordScan", "s19"⟩ 12 [(.loc ⟨"wordScan", "s20"⟩ 3), (.loc ⟨"wordScan", "s21"⟩ 4), (.loc ⟨"wordScan", "s22"⟩ 5), (.loc ⟨"wordScan", "s23"⟩ 6), (.loc ⟨"wordScan", "s24"⟩ 7), (.prim ⟨"wordScan", "s25"⟩ .add (.loc ⟨"wordScan", "s26"⟩ 8) (.lit ⟨"wordScan", "s27"⟩ (.nat 1))), (.prim ⟨"wordScan", "s28"⟩ .add (.loc ⟨"wordScan", "s29"⟩ 9) (.loc ⟨"wordScan", "s30"⟩ 1))]))] none))), (1, (.loc ⟨"wordScan", "s31"⟩ 7)), (2, (.lit ⟨"wordScan", "s32"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_wordScan» : Def := ⟨"wordScan", 7, .plain «body_wordScan»⟩

-- wordProof(G, m, n, witness)

def «body_wordProof» : Expr :=
  (.caseOf ⟨"wordProof", "s0"⟩ (.call ⟨"wordProof", "s1"⟩ 0 [(.len ⟨"wordProof", "s2"⟩ (.loc ⟨"wordProof", "s3"⟩ 3)), (.lit ⟨"wordProof", "s4"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"wordProof", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"wordProof", "s6"⟩ (.get ⟨"wordProof", "s7"⟩ (.loc ⟨"wordProof", "s8"⟩ 4) (.lit ⟨"wordProof", "s9"⟩ (.nat 0))) (.letIn ⟨"wordProof", "s10"⟩ (.get ⟨"wordProof", "s11"⟩ (.loc ⟨"wordProof", "s12"⟩ 5) (.lit ⟨"wordProof", "s13"⟩ (.nat 1))) (.caseOf ⟨"wordProof", "s14"⟩ (.call ⟨"wordProof", "s15"⟩ 6 [(.loc ⟨"wordProof", "s16"⟩ 1), (.loc ⟨"wordProof", "s17"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"wordProof", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"wordProof", "s19"⟩ (.call ⟨"wordProof", "s20"⟩ 6 [(.loc ⟨"wordProof", "s21"⟩ 1), (.loc ⟨"wordProof", "s22"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"wordProof", "s23"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"wordProof", "s24"⟩ 12 [(.loc ⟨"wordProof", "s25"⟩ 5), (.loc ⟨"wordProof", "s26"⟩ 3), (.loc ⟨"wordProof", "s27"⟩ 2), (.loc ⟨"wordProof", "s28"⟩ 6), (.loc ⟨"wordProof", "s29"⟩ 7), (.lit ⟨"wordProof", "s30"⟩ (.nat 0)), (.lit ⟨"wordProof", "s31"⟩ (.nat 0))]))] none))] none))))] none)

def «definition_wordProof» : Def := ⟨"wordProof", 4, .plain «body_wordProof»⟩

-- pow2(m, i, p)

def «body_pow2» : Expr :=
  (.caseOf ⟨"pow2", "s0"⟩ (.prim ⟨"pow2", "s1"⟩ .compare (.loc ⟨"pow2", "s2"⟩ 1) (.loc ⟨"pow2", "s3"⟩ 0)) ⟨"order", 3⟩ [(0, (.call ⟨"pow2", "s4"⟩ 14 [(.loc ⟨"pow2", "s5"⟩ 1), (.prim ⟨"pow2", "s6"⟩ .add (.loc ⟨"pow2", "s7"⟩ 2) (.lit ⟨"pow2", "s8"⟩ (.nat 1))), (.prim ⟨"pow2", "s9"⟩ .add (.loc ⟨"pow2", "s10"⟩ 3) (.loc ⟨"pow2", "s11"⟩ 3))])), (1, (.loc ⟨"pow2", "s12"⟩ 3)), (2, (.lit ⟨"pow2", "s13"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_pow2» : Def := ⟨"pow2", 3, .plain «body_pow2»⟩

-- plainWord(X, Y, Z, n, i, w)

def «body_plainWord» : Expr :=
  (.caseOf ⟨"plainWord", "s0"⟩ (.prim ⟨"plainWord", "s1"⟩ .compare (.loc ⟨"plainWord", "s2"⟩ 4) (.loc ⟨"plainWord", "s3"⟩ 3)) ⟨"order", 3⟩ [(0, (.letIn ⟨"plainWord", "s4"⟩ (.get ⟨"plainWord", "s5"⟩ (.loc ⟨"plainWord", "s6"⟩ 3) (.loc ⟨"plainWord", "s7"⟩ 5)) (.caseOf ⟨"plainWord", "s8"⟩ (.call ⟨"plainWord", "s9"⟩ 0 [(.loc ⟨"plainWord", "s10"⟩ 0), (.call ⟨"plainWord", "s11"⟩ 3 [(.get ⟨"plainWord", "s12"⟩ (.loc ⟨"plainWord", "s13"⟩ 2) (.loc ⟨"plainWord", "s14"⟩ 6)), (.get ⟨"plainWord", "s15"⟩ (.loc ⟨"plainWord", "s16"⟩ 3) (.loc ⟨"plainWord", "s17"⟩ 6))])]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plainWord", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"plainWord", "s19"⟩ 15 [(.loc ⟨"plainWord", "s20"⟩ 3), (.loc ⟨"plainWord", "s21"⟩ 4), (.loc ⟨"plainWord", "s22"⟩ 5), (.loc ⟨"plainWord", "s23"⟩ 6), (.prim ⟨"plainWord", "s24"⟩ .add (.loc ⟨"plainWord", "s25"⟩ 7) (.lit ⟨"plainWord", "s26"⟩ (.nat 1))), (.prim ⟨"plainWord", "s27"⟩ .add (.loc ⟨"plainWord", "s28"⟩ 8) (.loc ⟨"plainWord", "s29"⟩ 1))]))] none))), (1, (.loc ⟨"plainWord", "s30"⟩ 6)), (2, (.lit ⟨"plainWord", "s31"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_plainWord» : Def := ⟨"plainWord", 6, .plain «body_plainWord»⟩

-- plainPair(X, Y, Z, n, d)

def «body_plainPair» : Expr :=
  (.caseOf ⟨"plainPair", "s0"⟩ (.call ⟨"plainPair", "s1"⟩ 0 [(.len ⟨"plainPair", "s2"⟩ (.loc ⟨"plainPair", "s3"⟩ 2)), (.loc ⟨"plainPair", "s4"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plainPair", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"plainPair", "s6"⟩ (.call ⟨"plainPair", "s7"⟩ 15 [(.loc ⟨"plainPair", "s8"⟩ 1), (.loc ⟨"plainPair", "s9"⟩ 2), (.loc ⟨"plainPair", "s10"⟩ 3), (.loc ⟨"plainPair", "s11"⟩ 4), (.lit ⟨"plainPair", "s12"⟩ (.nat 0)), (.lit ⟨"plainPair", "s13"⟩ (.nat 0))]) (.caseOf ⟨"plainPair", "s14"⟩ (.call ⟨"plainPair", "s15"⟩ 1 [(.lit ⟨"plainPair", "s16"⟩ (.nat 0)), (.loc ⟨"plainPair", "s17"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plainPair", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plainPair", "s19"⟩ (.caseOf ⟨"plainPair", "s20"⟩ (.call ⟨"plainPair", "s21"⟩ 0 [(.loc ⟨"plainPair", "s22"⟩ 1), (.lit ⟨"plainPair", "s23"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"plainPair", "s24"⟩ 1 [(.loc ⟨"plainPair", "s25"⟩ 8), (.loc ⟨"plainPair", "s26"⟩ 2)])), (1, (.lit ⟨"plainPair", "s27"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"plainPair", "s28"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.lit ⟨"plainPair", "s29"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none))] none)))] none)

def «definition_plainPair» : Def := ⟨"plainPair", 5, .plain «body_plainPair»⟩

-- pairLoop(W, Y, p, k1, n, d, k)

def «body_pairLoop» : Expr :=
  (.caseOf ⟨"pairLoop", "s0"⟩ (.prim ⟨"pairLoop", "s1"⟩ .compare (.loc ⟨"pairLoop", "s2"⟩ 6) (.loc ⟨"pairLoop", "s3"⟩ 3)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"pairLoop", "s4"⟩ (.call ⟨"pairLoop", "s5"⟩ 16 [(.get ⟨"pairLoop", "s6"⟩ (.loc ⟨"pairLoop", "s7"⟩ 1) (.loc ⟨"pairLoop", "s8"⟩ 7)), (.loc ⟨"pairLoop", "s9"⟩ 2), (.get ⟨"pairLoop", "s10"⟩ (.loc ⟨"pairLoop", "s11"⟩ 1) (.prim ⟨"pairLoop", "s12"⟩ .add (.loc ⟨"pairLoop", "s13"⟩ 3) (.loc ⟨"pairLoop", "s14"⟩ 7))), (.loc ⟨"pairLoop", "s15"⟩ 5), (.loc ⟨"pairLoop", "s16"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"pairLoop", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"pairLoop", "s18"⟩ 17 [(.loc ⟨"pairLoop", "s19"⟩ 2), (.loc ⟨"pairLoop", "s20"⟩ 3), (.loc ⟨"pairLoop", "s21"⟩ 4), (.loc ⟨"pairLoop", "s22"⟩ 5), (.loc ⟨"pairLoop", "s23"⟩ 6), (.loc ⟨"pairLoop", "s24"⟩ 7), (.prim ⟨"pairLoop", "s25"⟩ .add (.loc ⟨"pairLoop", "s26"⟩ 8) (.lit ⟨"pairLoop", "s27"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"pairLoop", "s28"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"pairLoop", "s29"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_pairLoop» : Def := ⟨"pairLoop", 7, .plain «body_pairLoop»⟩

-- blocks(W, G, n, m, d, j, p)

def «body_blocks» : Expr :=
  (.caseOf ⟨"blocks", "s0"⟩ (.prim ⟨"blocks", "s1"⟩ .compare (.loc ⟨"blocks", "s2"⟩ 5) (.loc ⟨"blocks", "s3"⟩ 3)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"blocks", "s4"⟩ (.call ⟨"blocks", "s5"⟩ 17 [(.loc ⟨"blocks", "s6"⟩ 1), (.get ⟨"blocks", "s7"⟩ (.loc ⟨"blocks", "s8"⟩ 2) (.loc ⟨"blocks", "s9"⟩ 6)), (.loc ⟨"blocks", "s10"⟩ 7), (.loc ⟨"blocks", "s11"⟩ 7), (.loc ⟨"blocks", "s12"⟩ 3), (.loc ⟨"blocks", "s13"⟩ 5), (.lit ⟨"blocks", "s14"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"blocks", "s15"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"blocks", "s16"⟩ 18 [(.loc ⟨"blocks", "s17"⟩ 2), (.loc ⟨"blocks", "s18"⟩ 3), (.loc ⟨"blocks", "s19"⟩ 4), (.loc ⟨"blocks", "s20"⟩ 5), (.loc ⟨"blocks", "s21"⟩ 6), (.prim ⟨"blocks", "s22"⟩ .add (.loc ⟨"blocks", "s23"⟩ 7) (.lit ⟨"blocks", "s24"⟩ (.nat 1))), (.prim ⟨"blocks", "s25"⟩ .add (.loc ⟨"blocks", "s26"⟩ 8) (.loc ⟨"blocks", "s27"⟩ 8))]))] none)), (1, (.call ⟨"blocks", "s28"⟩ 0 [(.loc ⟨"blocks", "s29"⟩ 7), (.len ⟨"blocks", "s30"⟩ (.loc ⟨"blocks", "s31"⟩ 1))])), (2, (.lit ⟨"blocks", "s32"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_blocks» : Def := ⟨"blocks", 7, .plain «body_blocks»⟩

-- plain(G, n, m, d, W)

def «body_plain» : Expr :=
  (.letIn ⟨"plain", "s0"⟩ (.call ⟨"plain", "s1"⟩ 14 [(.loc ⟨"plain", "s2"⟩ 2), (.lit ⟨"plain", "s3"⟩ (.nat 0)), (.lit ⟨"plain", "s4"⟩ (.nat 1))]) (.caseOf ⟨"plain", "s5"⟩ (.call ⟨"plain", "s6"⟩ 0 [(.len ⟨"plain", "s7"⟩ (.loc ⟨"plain", "s8"⟩ 5)), (.loc ⟨"plain", "s9"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plain", "s10"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plain", "s11"⟩ (.call ⟨"plain", "s12"⟩ 6 [(.get ⟨"plain", "s13"⟩ (.loc ⟨"plain", "s14"⟩ 6) (.lit ⟨"plain", "s15"⟩ (.nat 0))), (.loc ⟨"plain", "s16"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plain", "s17"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plain", "s18"⟩ (.call ⟨"plain", "s19"⟩ 0 [(.call ⟨"plain", "s20"⟩ 9 [(.get ⟨"plain", "s21"⟩ (.loc ⟨"plain", "s22"⟩ 7) (.lit ⟨"plain", "s23"⟩ (.nat 0))), (.loc ⟨"plain", "s24"⟩ 4), (.lit ⟨"plain", "s25"⟩ (.nat 0)), (.lit ⟨"plain", "s26"⟩ (.nat 0))]), (.lit ⟨"plain", "s27"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plain", "s28"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"plain", "s29"⟩ (.call ⟨"plain", "s30"⟩ 18 [(.loc ⟨"plain", "s31"⟩ 8), (.loc ⟨"plain", "s32"⟩ 4), (.loc ⟨"plain", "s33"⟩ 5), (.loc ⟨"plain", "s34"⟩ 6), (.loc ⟨"plain", "s35"⟩ 7), (.lit ⟨"plain", "s36"⟩ (.nat 0)), (.lit ⟨"plain", "s37"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"plain", "s38"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"plain", "s39"⟩ ⟨"code", 4⟩ 0 (.lit ⟨"plain", "s40"⟩ (.tuple []))))] none))] none))] none))] none))

def «definition_plain» : Def := ⟨"plain", 5, .plain «body_plain»⟩

-- dot(X, Y, n, i, p)

def «body_dot» : Expr :=
  (.caseOf ⟨"dot", "s0"⟩ (.prim ⟨"dot", "s1"⟩ .compare (.loc ⟨"dot", "s2"⟩ 3) (.loc ⟨"dot", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"dot", "s4"⟩ 20 [(.loc ⟨"dot", "s5"⟩ 1), (.loc ⟨"dot", "s6"⟩ 2), (.loc ⟨"dot", "s7"⟩ 3), (.prim ⟨"dot", "s8"⟩ .add (.loc ⟨"dot", "s9"⟩ 4) (.lit ⟨"dot", "s10"⟩ (.nat 1))), (.caseOf ⟨"dot", "s11"⟩ (.call ⟨"dot", "s12"⟩ 0 [(.get ⟨"dot", "s13"⟩ (.loc ⟨"dot", "s14"⟩ 1) (.loc ⟨"dot", "s15"⟩ 4)), (.lit ⟨"dot", "s16"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.loc ⟨"dot", "s17"⟩ 6)), (1, (.caseOf ⟨"dot", "s18"⟩ (.call ⟨"dot", "s19"⟩ 0 [(.get ⟨"dot", "s20"⟩ (.loc ⟨"dot", "s21"⟩ 3) (.loc ⟨"dot", "s22"⟩ 5)), (.lit ⟨"dot", "s23"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.loc ⟨"dot", "s24"⟩ 7)), (1, (.prim ⟨"dot", "s25"⟩ .sub (.lit ⟨"dot", "s26"⟩ (.nat 1)) (.loc ⟨"dot", "s27"⟩ 7)))] none))] none)])), (1, (.loc ⟨"dot", "s28"⟩ 5)), (2, (.lit ⟨"dot", "s29"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_dot» : Def := ⟨"dot", 5, .plain «body_dot»⟩

-- orthRow(X, H, n, r, j)

def «body_orthRow» : Expr :=
  (.caseOf ⟨"orthRow", "s0"⟩ (.prim ⟨"orthRow", "s1"⟩ .compare (.loc ⟨"orthRow", "s2"⟩ 4) (.loc ⟨"orthRow", "s3"⟩ 3)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"orthRow", "s4"⟩ (.call ⟨"orthRow", "s5"⟩ 0 [(.call ⟨"orthRow", "s6"⟩ 20 [(.loc ⟨"orthRow", "s7"⟩ 1), (.get ⟨"orthRow", "s8"⟩ (.loc ⟨"orthRow", "s9"⟩ 2) (.loc ⟨"orthRow", "s10"⟩ 5)), (.loc ⟨"orthRow", "s11"⟩ 3), (.lit ⟨"orthRow", "s12"⟩ (.nat 0)), (.lit ⟨"orthRow", "s13"⟩ (.nat 0))]), (.lit ⟨"orthRow", "s14"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"orthRow", "s15"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"orthRow", "s16"⟩ 21 [(.loc ⟨"orthRow", "s17"⟩ 2), (.loc ⟨"orthRow", "s18"⟩ 3), (.loc ⟨"orthRow", "s19"⟩ 4), (.loc ⟨"orthRow", "s20"⟩ 5), (.prim ⟨"orthRow", "s21"⟩ .add (.loc ⟨"orthRow", "s22"⟩ 6) (.lit ⟨"orthRow", "s23"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"orthRow", "s24"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"orthRow", "s25"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_orthRow» : Def := ⟨"orthRow", 5, .plain «body_orthRow»⟩

-- orth(G, H, n, m, r, i)

def «body_orth» : Expr :=
  (.caseOf ⟨"orth", "s0"⟩ (.prim ⟨"orth", "s1"⟩ .compare (.loc ⟨"orth", "s2"⟩ 5) (.loc ⟨"orth", "s3"⟩ 3)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"orth", "s4"⟩ (.call ⟨"orth", "s5"⟩ 21 [(.get ⟨"orth", "s6"⟩ (.loc ⟨"orth", "s7"⟩ 1) (.loc ⟨"orth", "s8"⟩ 6)), (.loc ⟨"orth", "s9"⟩ 2), (.loc ⟨"orth", "s10"⟩ 3), (.loc ⟨"orth", "s11"⟩ 5), (.lit ⟨"orth", "s12"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"orth", "s13"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"orth", "s14"⟩ 22 [(.loc ⟨"orth", "s15"⟩ 2), (.loc ⟨"orth", "s16"⟩ 3), (.loc ⟨"orth", "s17"⟩ 4), (.loc ⟨"orth", "s18"⟩ 5), (.loc ⟨"orth", "s19"⟩ 6), (.prim ⟨"orth", "s20"⟩ .add (.loc ⟨"orth", "s21"⟩ 7) (.lit ⟨"orth", "s22"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"orth", "s23"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"orth", "s24"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_orth» : Def := ⟨"orth", 6, .plain «body_orth»⟩

-- residue(X, n, q, i, p)

def «body_residue» : Expr :=
  (.caseOf ⟨"residue", "s0"⟩ (.prim ⟨"residue", "s1"⟩ .compare (.loc ⟨"residue", "s2"⟩ 3) (.loc ⟨"residue", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.letIn ⟨"residue", "s4"⟩ (.prim ⟨"residue", "s5"⟩ .add (.loc ⟨"residue", "s6"⟩ 5) (.get ⟨"residue", "s7"⟩ (.loc ⟨"residue", "s8"⟩ 1) (.loc ⟨"residue", "s9"⟩ 4))) (.call ⟨"residue", "s10"⟩ 23 [(.loc ⟨"residue", "s11"⟩ 2), (.loc ⟨"residue", "s12"⟩ 3), (.loc ⟨"residue", "s13"⟩ 4), (.prim ⟨"residue", "s14"⟩ .add (.loc ⟨"residue", "s15"⟩ 5) (.lit ⟨"residue", "s16"⟩ (.nat 1))), (.caseOf ⟨"residue", "s17"⟩ (.call ⟨"residue", "s18"⟩ 0 [(.loc ⟨"residue", "s19"⟩ 0), (.loc ⟨"residue", "s20"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.loc ⟨"residue", "s21"⟩ 1)), (1, (.lit ⟨"residue", "s22"⟩ (.nat 0)))] none)]))), (1, (.loc ⟨"residue", "s23"⟩ 5)), (2, (.lit ⟨"residue", "s24"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_residue» : Def := ⟨"residue", 5, .plain «body_residue»⟩

-- resRows(G, n, m, q, i)

def «body_resRows» : Expr :=
  (.caseOf ⟨"resRows", "s0"⟩ (.prim ⟨"resRows", "s1"⟩ .compare (.loc ⟨"resRows", "s2"⟩ 4) (.loc ⟨"resRows", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"resRows", "s4"⟩ (.call ⟨"resRows", "s5"⟩ 0 [(.call ⟨"resRows", "s6"⟩ 23 [(.get ⟨"resRows", "s7"⟩ (.loc ⟨"resRows", "s8"⟩ 1) (.loc ⟨"resRows", "s9"⟩ 5)), (.loc ⟨"resRows", "s10"⟩ 2), (.loc ⟨"resRows", "s11"⟩ 4), (.lit ⟨"resRows", "s12"⟩ (.nat 0)), (.lit ⟨"resRows", "s13"⟩ (.nat 0))]), (.lit ⟨"resRows", "s14"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"resRows", "s15"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"resRows", "s16"⟩ 24 [(.loc ⟨"resRows", "s17"⟩ 2), (.loc ⟨"resRows", "s18"⟩ 3), (.loc ⟨"resRows", "s19"⟩ 4), (.loc ⟨"resRows", "s20"⟩ 5), (.prim ⟨"resRows", "s21"⟩ .add (.loc ⟨"resRows", "s22"⟩ 6) (.lit ⟨"resRows", "s23"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"resRows", "s24"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"resRows", "s25"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_resRows» : Def := ⟨"resRows", 5, .plain «body_resRows»⟩

-- divisible(G, n, m, q)

def «body_divisible» : Expr :=
  (.caseOf ⟨"divisible", "s0"⟩ (.call ⟨"divisible", "s1"⟩ 0 [(.loc ⟨"divisible", "s2"⟩ 3), (.lit ⟨"divisible", "s3"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"divisible", "s4"⟩ (.call ⟨"divisible", "s5"⟩ 24 [(.loc ⟨"divisible", "s6"⟩ 1), (.loc ⟨"divisible", "s7"⟩ 2), (.loc ⟨"divisible", "s8"⟩ 3), (.loc ⟨"divisible", "s9"⟩ 4), (.lit ⟨"divisible", "s10"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"divisible", "s11"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"divisible", "s12"⟩ (.call ⟨"divisible", "s13"⟩ 0 [(.loc ⟨"divisible", "s14"⟩ 5), (.lit ⟨"divisible", "s15"⟩ (.nat 4))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"divisible", "s16"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (1, (.call ⟨"divisible", "s17"⟩ 22 [(.loc ⟨"divisible", "s18"⟩ 3), (.loc ⟨"divisible", "s19"⟩ 3), (.loc ⟨"divisible", "s20"⟩ 4), (.loc ⟨"divisible", "s21"⟩ 5), (.loc ⟨"divisible", "s22"⟩ 5), (.lit ⟨"divisible", "s23"⟩ (.nat 0))]))] none))] none)), (1, (.lit ⟨"divisible", "s24"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none)

def «definition_divisible» : Def := ⟨"divisible", 4, .plain «body_divisible»⟩

-- subsetLoop(I, n, l, i, prev)

def «body_subsetLoop» : Expr :=
  (.caseOf ⟨"subsetLoop", "s0"⟩ (.prim ⟨"subsetLoop", "s1"⟩ .compare (.loc ⟨"subsetLoop", "s2"⟩ 3) (.loc ⟨"subsetLoop", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.letIn ⟨"subsetLoop", "s4"⟩ (.get ⟨"subsetLoop", "s5"⟩ (.loc ⟨"subsetLoop", "s6"⟩ 1) (.loc ⟨"subsetLoop", "s7"⟩ 4)) (.caseOf ⟨"subsetLoop", "s8"⟩ (.call ⟨"subsetLoop", "s9"⟩ 2 [(.loc ⟨"subsetLoop", "s10"⟩ 0), (.loc ⟨"subsetLoop", "s11"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"subsetLoop", "s12"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"subsetLoop", "s13"⟩ (.caseOf ⟨"subsetLoop", "s14"⟩ (.call ⟨"subsetLoop", "s15"⟩ 0 [(.loc ⟨"subsetLoop", "s16"⟩ 6), (.lit ⟨"subsetLoop", "s17"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"subsetLoop", "s18"⟩ 2 [(.loc ⟨"subsetLoop", "s19"⟩ 8), (.loc ⟨"subsetLoop", "s20"⟩ 2)])), (1, (.lit ⟨"subsetLoop", "s21"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"subsetLoop", "s22"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"subsetLoop", "s23"⟩ 26 [(.loc ⟨"subsetLoop", "s24"⟩ 4), (.loc ⟨"subsetLoop", "s25"⟩ 5), (.loc ⟨"subsetLoop", "s26"⟩ 6), (.prim ⟨"subsetLoop", "s27"⟩ .add (.loc ⟨"subsetLoop", "s28"⟩ 7) (.lit ⟨"subsetLoop", "s29"⟩ (.nat 1))), (.loc ⟨"subsetLoop", "s30"⟩ 2)]))] none))] none))), (1, (.lit ⟨"subsetLoop", "s31"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"subsetLoop", "s32"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_subsetLoop» : Def := ⟨"subsetLoop", 5, .plain «body_subsetLoop»⟩

-- subset(I, n, t)

def «body_subset» : Expr :=
  (.letIn ⟨"subset", "s0"⟩ (.len ⟨"subset", "s1"⟩ (.loc ⟨"subset", "s2"⟩ 0)) (.caseOf ⟨"subset", "s3"⟩ (.call ⟨"subset", "s4"⟩ 1 [(.loc ⟨"subset", "s5"⟩ 0), (.loc ⟨"subset", "s6"⟩ 3)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"subset", "s7"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"subset", "s8"⟩ 26 [(.loc ⟨"subset", "s9"⟩ 2), (.loc ⟨"subset", "s10"⟩ 3), (.loc ⟨"subset", "s11"⟩ 1), (.lit ⟨"subset", "s12"⟩ (.nat 0)), (.lit ⟨"subset", "s13"⟩ (.nat 0))]))] none))

def «definition_subset» : Def := ⟨"subset", 3, .plain «body_subset»⟩

-- sequence(I, l, base, i)

def «body_sequence» : Expr :=
  (.caseOf ⟨"sequence", "s0"⟩ (.prim ⟨"sequence", "s1"⟩ .compare (.loc ⟨"sequence", "s2"⟩ 3) (.loc ⟨"sequence", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"sequence", "s4"⟩ (.call ⟨"sequence", "s5"⟩ 0 [(.get ⟨"sequence", "s6"⟩ (.loc ⟨"sequence", "s7"⟩ 1) (.loc ⟨"sequence", "s8"⟩ 4)), (.prim ⟨"sequence", "s9"⟩ .add (.loc ⟨"sequence", "s10"⟩ 3) (.loc ⟨"sequence", "s11"⟩ 4))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"sequence", "s12"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"sequence", "s13"⟩ 28 [(.loc ⟨"sequence", "s14"⟩ 2), (.loc ⟨"sequence", "s15"⟩ 3), (.loc ⟨"sequence", "s16"⟩ 4), (.prim ⟨"sequence", "s17"⟩ .add (.loc ⟨"sequence", "s18"⟩ 5) (.lit ⟨"sequence", "s19"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"sequence", "s20"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"sequence", "s21"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_sequence» : Def := ⟨"sequence", 4, .plain «body_sequence»⟩

-- pivot(P, n, l, i)

def «body_pivot» : Expr :=
  (.caseOf ⟨"pivot", "s0"⟩ (.call ⟨"pivot", "s1"⟩ 0 [(.loc ⟨"pivot", "s2"⟩ 3), (.lit ⟨"pivot", "s3"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.letIn ⟨"pivot", "s4"⟩ (.prim ⟨"pivot", "s5"⟩ .sub (.loc ⟨"pivot", "s6"⟩ 4) (.lit ⟨"pivot", "s7"⟩ (.nat 1))) (.caseOf ⟨"pivot", "s8"⟩ (.call ⟨"pivot", "s9"⟩ 2 [(.get ⟨"pivot", "s10"⟩ (.loc ⟨"pivot", "s11"⟩ 2) (.loc ⟨"pivot", "s12"⟩ 0)), (.prim ⟨"pivot", "s13"⟩ .add (.prim ⟨"pivot", "s14"⟩ .sub (.loc ⟨"pivot", "s15"⟩ 3) (.loc ⟨"pivot", "s16"⟩ 4)) (.loc ⟨"pivot", "s17"⟩ 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"pivot", "s18"⟩ 29 [(.loc ⟨"pivot", "s19"⟩ 3), (.loc ⟨"pivot", "s20"⟩ 4), (.loc ⟨"pivot", "s21"⟩ 5), (.loc ⟨"pivot", "s22"⟩ 1)])), (1, (.loc ⟨"pivot", "s23"⟩ 1))] none))), (1, (.loc ⟨"pivot", "s24"⟩ 3))] none)

def «definition_pivot» : Def := ⟨"pivot", 4, .plain «body_pivot»⟩

-- sameSuccessor(P, I, l, p, base, i)

def «body_sameSuccessor» : Expr :=
  (.caseOf ⟨"sameSuccessor", "s0"⟩ (.prim ⟨"sameSuccessor", "s1"⟩ .compare (.loc ⟨"sameSuccessor", "s2"⟩ 5) (.loc ⟨"sameSuccessor", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.caseOf ⟨"sameSuccessor", "s4"⟩ (.caseOf ⟨"sameSuccessor", "s5"⟩ (.call ⟨"sameSuccessor", "s6"⟩ 2 [(.loc ⟨"sameSuccessor", "s7"⟩ 6), (.loc ⟨"sameSuccessor", "s8"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.call ⟨"sameSuccessor", "s9"⟩ 0 [(.get ⟨"sameSuccessor", "s10"⟩ (.loc ⟨"sameSuccessor", "s11"⟩ 3) (.loc ⟨"sameSuccessor", "s12"⟩ 7)), (.prim ⟨"sameSuccessor", "s13"⟩ .add (.loc ⟨"sameSuccessor", "s14"⟩ 6) (.prim ⟨"sameSuccessor", "s15"⟩ .sub (.loc ⟨"sameSuccessor", "s16"⟩ 7) (.loc ⟨"sameSuccessor", "s17"⟩ 5)))])), (1, (.call ⟨"sameSuccessor", "s18"⟩ 0 [(.get ⟨"sameSuccessor", "s19"⟩ (.loc ⟨"sameSuccessor", "s20"⟩ 3) (.loc ⟨"sameSuccessor", "s21"⟩ 7)), (.get ⟨"sameSuccessor", "s22"⟩ (.loc ⟨"sameSuccessor", "s23"⟩ 2) (.loc ⟨"sameSuccessor", "s24"⟩ 7))]))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"sameSuccessor", "s25"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"sameSuccessor", "s26"⟩ 30 [(.loc ⟨"sameSuccessor", "s27"⟩ 2), (.loc ⟨"sameSuccessor", "s28"⟩ 3), (.loc ⟨"sameSuccessor", "s29"⟩ 4), (.loc ⟨"sameSuccessor", "s30"⟩ 5), (.loc ⟨"sameSuccessor", "s31"⟩ 6), (.prim ⟨"sameSuccessor", "s32"⟩ .add (.loc ⟨"sameSuccessor", "s33"⟩ 7) (.lit ⟨"sameSuccessor", "s34"⟩ (.nat 1)))]))] none)), (1, (.lit ⟨"sameSuccessor", "s35"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"sameSuccessor", "s36"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_sameSuccessor» : Def := ⟨"sameSuccessor", 6, .plain «body_sameSuccessor»⟩

-- successor(P, I, n, t)

def «body_successor» : Expr :=
  (.letIn ⟨"successor", "s0"⟩ (.len ⟨"successor", "s1"⟩ (.loc ⟨"successor", "s2"⟩ 0)) (.letIn ⟨"successor", "s3"⟩ (.call ⟨"successor", "s4"⟩ 29 [(.loc ⟨"successor", "s5"⟩ 1), (.loc ⟨"successor", "s6"⟩ 3), (.loc ⟨"successor", "s7"⟩ 0), (.loc ⟨"successor", "s8"⟩ 0)]) (.caseOf ⟨"successor", "s9"⟩ (.call ⟨"successor", "s10"⟩ 0 [(.loc ⟨"successor", "s11"⟩ 0), (.loc ⟨"successor", "s12"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"successor", "s13"⟩ (.call ⟨"successor", "s14"⟩ 0 [(.len ⟨"successor", "s15"⟩ (.loc ⟨"successor", "s16"⟩ 4)), (.loc ⟨"successor", "s17"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"successor", "s18"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"successor", "s19"⟩ 30 [(.loc ⟨"successor", "s20"⟩ 4), (.loc ⟨"successor", "s21"⟩ 5), (.loc ⟨"successor", "s22"⟩ 3), (.loc ⟨"successor", "s23"⟩ 2), (.prim ⟨"successor", "s24"⟩ .add (.get ⟨"successor", "s25"⟩ (.loc ⟨"successor", "s26"⟩ 4) (.loc ⟨"successor", "s27"⟩ 2)) (.lit ⟨"successor", "s28"⟩ (.nat 1))), (.lit ⟨"successor", "s29"⟩ (.nat 0))]))] none)), (1, (.caseOf ⟨"successor", "s30"⟩ (.call ⟨"successor", "s31"⟩ 2 [(.loc ⟨"successor", "s32"⟩ 2), (.loc ⟨"successor", "s33"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"successor", "s34"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"successor", "s35"⟩ (.call ⟨"successor", "s36"⟩ 0 [(.len ⟨"successor", "s37"⟩ (.loc ⟨"successor", "s38"⟩ 5)), (.prim ⟨"successor", "s39"⟩ .add (.loc ⟨"successor", "s40"⟩ 3) (.lit ⟨"successor", "s41"⟩ (.nat 1)))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"successor", "s42"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"successor", "s43"⟩ 28 [(.loc ⟨"successor", "s44"⟩ 6), (.prim ⟨"successor", "s45"⟩ .add (.loc ⟨"successor", "s46"⟩ 4) (.lit ⟨"successor", "s47"⟩ (.nat 1))), (.lit ⟨"successor", "s48"⟩ (.nat 0)), (.lit ⟨"successor", "s49"⟩ (.nat 0))]))] none))] none))] none)))

def «definition_successor» : Def := ⟨"successor", 4, .plain «body_successor»⟩

-- subsetParity(X, I, l, i, p)

def «body_subsetParity» : Expr :=
  (.caseOf ⟨"subsetParity", "s0"⟩ (.prim ⟨"subsetParity", "s1"⟩ .compare (.loc ⟨"subsetParity", "s2"⟩ 3) (.loc ⟨"subsetParity", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.call ⟨"subsetParity", "s4"⟩ 32 [(.loc ⟨"subsetParity", "s5"⟩ 1), (.loc ⟨"subsetParity", "s6"⟩ 2), (.loc ⟨"subsetParity", "s7"⟩ 3), (.prim ⟨"subsetParity", "s8"⟩ .add (.loc ⟨"subsetParity", "s9"⟩ 4) (.lit ⟨"subsetParity", "s10"⟩ (.nat 1))), (.call ⟨"subsetParity", "s11"⟩ 3 [(.loc ⟨"subsetParity", "s12"⟩ 5), (.get ⟨"subsetParity", "s13"⟩ (.loc ⟨"subsetParity", "s14"⟩ 1) (.get ⟨"subsetParity", "s15"⟩ (.loc ⟨"subsetParity", "s16"⟩ 2) (.loc ⟨"subsetParity", "s17"⟩ 4)))])])), (1, (.loc ⟨"subsetParity", "s18"⟩ 5)), (2, (.lit ⟨"subsetParity", "s19"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_subsetParity» : Def := ⟨"subsetParity", 5, .plain «body_subsetParity»⟩

-- syndrome(H, r, I, l, j, a)

def «body_syndrome» : Expr :=
  (.caseOf ⟨"syndrome", "s0"⟩ (.prim ⟨"syndrome", "s1"⟩ .compare (.loc ⟨"syndrome", "s2"⟩ 4) (.loc ⟨"syndrome", "s3"⟩ 1)) ⟨"order", 3⟩ [(0, (.call ⟨"syndrome", "s4"⟩ 33 [(.loc ⟨"syndrome", "s5"⟩ 1), (.loc ⟨"syndrome", "s6"⟩ 2), (.loc ⟨"syndrome", "s7"⟩ 3), (.loc ⟨"syndrome", "s8"⟩ 4), (.prim ⟨"syndrome", "s9"⟩ .add (.loc ⟨"syndrome", "s10"⟩ 5) (.lit ⟨"syndrome", "s11"⟩ (.nat 1))), (.prim ⟨"syndrome", "s12"⟩ .add (.prim ⟨"syndrome", "s13"⟩ .add (.loc ⟨"syndrome", "s14"⟩ 6) (.loc ⟨"syndrome", "s15"⟩ 6)) (.call ⟨"syndrome", "s16"⟩ 32 [(.get ⟨"syndrome", "s17"⟩ (.loc ⟨"syndrome", "s18"⟩ 1) (.loc ⟨"syndrome", "s19"⟩ 5)), (.loc ⟨"syndrome", "s20"⟩ 3), (.loc ⟨"syndrome", "s21"⟩ 4), (.lit ⟨"syndrome", "s22"⟩ (.nat 0)), (.lit ⟨"syndrome", "s23"⟩ (.nat 0))]))])), (1, (.loc ⟨"syndrome", "s24"⟩ 6)), (2, (.lit ⟨"syndrome", "s25"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_syndrome» : Def := ⟨"syndrome", 6, .plain «body_syndrome»⟩

-- setScan(S, sorted, H, r, n, t, s, i, P)

def «body_setScan» : Expr :=
  (.caseOf ⟨"setScan", "s0"⟩ (.prim ⟨"setScan", "s1"⟩ .compare (.loc ⟨"setScan", "s2"⟩ 7) (.loc ⟨"setScan", "s3"⟩ 6)) ⟨"order", 3⟩ [(0, (.letIn ⟨"setScan", "s4"⟩ (.get ⟨"setScan", "s5"⟩ (.loc ⟨"setScan", "s6"⟩ 1) (.loc ⟨"setScan", "s7"⟩ 8)) (.caseOf ⟨"setScan", "s8"⟩ (.call ⟨"setScan", "s9"⟩ 0 [(.len ⟨"setScan", "s10"⟩ (.loc ⟨"setScan", "s11"⟩ 0)), (.lit ⟨"setScan", "s12"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s13"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"setScan", "s14"⟩ (.get ⟨"setScan", "s15"⟩ (.loc ⟨"setScan", "s16"⟩ 1) (.lit ⟨"setScan", "s17"⟩ (.nat 0))) (.letIn ⟨"setScan", "s18"⟩ (.get ⟨"setScan", "s19"⟩ (.loc ⟨"setScan", "s20"⟩ 2) (.lit ⟨"setScan", "s21"⟩ (.nat 1))) (.letIn ⟨"setScan", "s22"⟩ (.get ⟨"setScan", "s23"⟩ (.loc ⟨"setScan", "s24"⟩ 3) (.lit ⟨"setScan", "s25"⟩ (.nat 2))) (.caseOf ⟨"setScan", "s26"⟩ (.call ⟨"setScan", "s27"⟩ 27 [(.loc ⟨"setScan", "s28"⟩ 2), (.loc ⟨"setScan", "s29"⟩ 10), (.loc ⟨"setScan", "s30"⟩ 11)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s31"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"setScan", "s32"⟩ (.call ⟨"setScan", "s33"⟩ 1 [(.lit ⟨"setScan", "s34"⟩ (.nat 0)), (.loc ⟨"setScan", "s35"⟩ 2)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s36"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"setScan", "s37"⟩ (.call ⟨"setScan", "s38"⟩ 2 [(.loc ⟨"setScan", "s39"⟩ 2), (.loc ⟨"setScan", "s40"⟩ 14)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s41"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"setScan", "s42"⟩ (.call ⟨"setScan", "s43"⟩ 0 [(.get ⟨"setScan", "s44"⟩ (.loc ⟨"setScan", "s45"⟩ 10) (.loc ⟨"setScan", "s46"⟩ 3)), (.loc ⟨"setScan", "s47"⟩ 16)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s48"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"setScan", "s49"⟩ (.call ⟨"setScan", "s50"⟩ 0 [(.call ⟨"setScan", "s51"⟩ 33 [(.loc ⟨"setScan", "s52"⟩ 12), (.loc ⟨"setScan", "s53"⟩ 13), (.loc ⟨"setScan", "s54"⟩ 6), (.len ⟨"setScan", "s55"⟩ (.loc ⟨"setScan", "s56"⟩ 6)), (.lit ⟨"setScan", "s57"⟩ (.nat 0)), (.lit ⟨"setScan", "s58"⟩ (.nat 0))]), (.loc ⟨"setScan", "s59"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s60"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"setScan", "s61"⟩ (.caseOf ⟨"setScan", "s62"⟩ (.call ⟨"setScan", "s63"⟩ 0 [(.loc ⟨"setScan", "s64"⟩ 18), (.lit ⟨"setScan", "s65"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"setScan", "s66"⟩ 31 [(.loc ⟨"setScan", "s67"⟩ 20), (.loc ⟨"setScan", "s68"⟩ 8), (.loc ⟨"setScan", "s69"⟩ 16), (.loc ⟨"setScan", "s70"⟩ 17)])), (1, (.call ⟨"setScan", "s71"⟩ 0 [(.len ⟨"setScan", "s72"⟩ (.loc ⟨"setScan", "s73"⟩ 8)), (.lit ⟨"setScan", "s74"⟩ (.nat 0))]))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s75"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"setScan", "s76"⟩ 34 [(.loc ⟨"setScan", "s77"⟩ 12), (.loc ⟨"setScan", "s78"⟩ 13), (.loc ⟨"setScan", "s79"⟩ 14), (.loc ⟨"setScan", "s80"⟩ 15), (.loc ⟨"setScan", "s81"⟩ 16), (.loc ⟨"setScan", "s82"⟩ 17), (.loc ⟨"setScan", "s83"⟩ 18), (.prim ⟨"setScan", "s84"⟩ .add (.loc ⟨"setScan", "s85"⟩ 19) (.lit ⟨"setScan", "s86"⟩ (.nat 1))), (.loc ⟨"setScan", "s87"⟩ 8)]))] none))] none))] none))] none))] none))] none)))))] none))), (1, (.caseOf ⟨"setScan", "s88"⟩ (.call ⟨"setScan", "s89"⟩ 0 [(.len ⟨"setScan", "s90"⟩ (.loc ⟨"setScan", "s91"⟩ 9)), (.loc ⟨"setScan", "s92"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"setScan", "s93"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"setScan", "s94"⟩ 28 [(.loc ⟨"setScan", "s95"⟩ 10), (.loc ⟨"setScan", "s96"⟩ 7), (.prim ⟨"setScan", "s97"⟩ .sub (.loc ⟨"setScan", "s98"⟩ 6) (.loc ⟨"setScan", "s99"⟩ 7)), (.lit ⟨"setScan", "s100"⟩ (.nat 0))]))] none)), (2, (.lit ⟨"setScan", "s101"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_setScan» : Def := ⟨"setScan", 9, .plain «body_setScan»⟩

-- sortScan(S, sorted, s, i, prev)

def «body_sortScan» : Expr :=
  (.caseOf ⟨"sortScan", "s0"⟩ (.prim ⟨"sortScan", "s1"⟩ .compare (.loc ⟨"sortScan", "s2"⟩ 3) (.loc ⟨"sortScan", "s3"⟩ 2)) ⟨"order", 3⟩ [(0, (.letIn ⟨"sortScan", "s4"⟩ (.get ⟨"sortScan", "s5"⟩ (.loc ⟨"sortScan", "s6"⟩ 2) (.loc ⟨"sortScan", "s7"⟩ 4)) (.caseOf ⟨"sortScan", "s8"⟩ (.call ⟨"sortScan", "s9"⟩ 2 [(.loc ⟨"sortScan", "s10"⟩ 0), (.loc ⟨"sortScan", "s11"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"sortScan", "s12"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"sortScan", "s13"⟩ (.get ⟨"sortScan", "s14"⟩ (.loc ⟨"sortScan", "s15"⟩ 3) (.loc ⟨"sortScan", "s16"⟩ 1)) (.caseOf ⟨"sortScan", "s17"⟩ (.call ⟨"sortScan", "s18"⟩ 0 [(.get ⟨"sortScan", "s19"⟩ (.loc ⟨"sortScan", "s20"⟩ 0) (.lit ⟨"sortScan", "s21"⟩ (.nat 2))), (.loc ⟨"sortScan", "s22"⟩ 7)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"sortScan", "s23"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"sortScan", "s24"⟩ (.caseOf ⟨"sortScan", "s25"⟩ (.call ⟨"sortScan", "s26"⟩ 0 [(.loc ⟨"sortScan", "s27"⟩ 8), (.lit ⟨"sortScan", "s28"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"sortScan", "s29"⟩ 2 [(.loc ⟨"sortScan", "s30"⟩ 10), (.get ⟨"sortScan", "s31"⟩ (.loc ⟨"sortScan", "s32"⟩ 2) (.lit ⟨"sortScan", "s33"⟩ (.nat 1)))])), (1, (.lit ⟨"sortScan", "s34"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"sortScan", "s35"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.call ⟨"sortScan", "s36"⟩ 35 [(.loc ⟨"sortScan", "s37"⟩ 6), (.loc ⟨"sortScan", "s38"⟩ 7), (.loc ⟨"sortScan", "s39"⟩ 8), (.prim ⟨"sortScan", "s40"⟩ .add (.loc ⟨"sortScan", "s41"⟩ 9) (.lit ⟨"sortScan", "s42"⟩ (.nat 1))), (.get ⟨"sortScan", "s43"⟩ (.loc ⟨"sortScan", "s44"⟩ 2) (.lit ⟨"sortScan", "s45"⟩ (.nat 1)))]))] none))] none)))] none))), (1, (.lit ⟨"sortScan", "s46"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple [])))), (2, (.lit ⟨"sortScan", "s47"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple []))))] none)

def «definition_sortScan» : Def := ⟨"sortScan", 5, .plain «body_sortScan»⟩

-- strong(G, n, m, d, ev)

def «body_strong» : Expr :=
  (.caseOf ⟨"strong", "s0"⟩ (.call ⟨"strong", "s1"⟩ 0 [(.len ⟨"strong", "s2"⟩ (.loc ⟨"strong", "s3"⟩ 4)), (.lit ⟨"strong", "s4"⟩ (.nat 5))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"strong", "s6"⟩ (.get ⟨"strong", "s7"⟩ (.loc ⟨"strong", "s8"⟩ 5) (.lit ⟨"strong", "s9"⟩ (.nat 0))) (.letIn ⟨"strong", "s10"⟩ (.get ⟨"strong", "s11"⟩ (.loc ⟨"strong", "s12"⟩ 6) (.lit ⟨"strong", "s13"⟩ (.nat 1))) (.letIn ⟨"strong", "s14"⟩ (.get ⟨"strong", "s15"⟩ (.loc ⟨"strong", "s16"⟩ 7) (.lit ⟨"strong", "s17"⟩ (.nat 2))) (.letIn ⟨"strong", "s18"⟩ (.get ⟨"strong", "s19"⟩ (.loc ⟨"strong", "s20"⟩ 8) (.lit ⟨"strong", "s21"⟩ (.nat 3))) (.letIn ⟨"strong", "s22"⟩ (.get ⟨"strong", "s23"⟩ (.loc ⟨"strong", "s24"⟩ 9) (.lit ⟨"strong", "s25"⟩ (.nat 4))) (.letIn ⟨"strong", "s26"⟩ (.len ⟨"strong", "s27"⟩ (.loc ⟨"strong", "s28"⟩ 4)) (.letIn ⟨"strong", "s29"⟩ (.len ⟨"strong", "s30"⟩ (.loc ⟨"strong", "s31"⟩ 2)) (.caseOf ⟨"strong", "s32"⟩ (.caseOf ⟨"strong", "s33"⟩ (.call ⟨"strong", "s34"⟩ 0 [(.loc ⟨"strong", "s35"⟩ 5), (.lit ⟨"strong", "s36"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"strong", "s37"⟩ (.call ⟨"strong", "s38"⟩ 0 [(.loc ⟨"strong", "s39"⟩ 6), (.lit ⟨"strong", "s40"⟩ (.nat 2))]) ⟨"truth", 2⟩ [(0, (.call ⟨"strong", "s41"⟩ 0 [(.loc ⟨"strong", "s42"⟩ 7), (.lit ⟨"strong", "s43"⟩ (.nat 4))])), (1, (.lit ⟨"strong", "s44"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none)), (1, (.lit ⟨"strong", "s45"⟩ (.case ⟨"truth", 2⟩ 1 (.tuple []))))] none) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s46"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s47"⟩ (.call ⟨"strong", "s48"⟩ 1 [(.loc ⟨"strong", "s49"⟩ 5), (.loc ⟨"strong", "s50"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s51"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s52"⟩ (.call ⟨"strong", "s53"⟩ 0 [(.prim ⟨"strong", "s54"⟩ .add (.prim ⟨"strong", "s55"⟩ .add (.loc ⟨"strong", "s56"⟩ 6) (.loc ⟨"strong", "s57"⟩ 6)) (.loc ⟨"strong", "s58"⟩ 7)), (.loc ⟨"strong", "s59"⟩ 13)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s60"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s61"⟩ (.call ⟨"strong", "s62"⟩ 1 [(.lit ⟨"strong", "s63"⟩ (.nat 0)), (.loc ⟨"strong", "s64"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s65"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s66"⟩ (.call ⟨"strong", "s67"⟩ 2 [(.lit ⟨"strong", "s68"⟩ (.nat 0)), (.loc ⟨"strong", "s69"⟩ 4)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s70"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s71"⟩ (.call ⟨"strong", "s72"⟩ 0 [(.len ⟨"strong", "s73"⟩ (.loc ⟨"strong", "s74"⟩ 7)), (.loc ⟨"strong", "s75"⟩ 5)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s76"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s77"⟩ (.call ⟨"strong", "s78"⟩ 8 [(.loc ⟨"strong", "s79"⟩ 12), (.loc ⟨"strong", "s80"⟩ 7), (.loc ⟨"strong", "s81"⟩ 15)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s82"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s83"⟩ (.call ⟨"strong", "s84"⟩ 22 [(.loc ⟨"strong", "s85"⟩ 15), (.loc ⟨"strong", "s86"⟩ 13), (.loc ⟨"strong", "s87"⟩ 16), (.loc ⟨"strong", "s88"⟩ 17), (.loc ⟨"strong", "s89"⟩ 8), (.lit ⟨"strong", "s90"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s91"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s92"⟩ (.call ⟨"strong", "s93"⟩ 25 [(.loc ⟨"strong", "s94"⟩ 16), (.loc ⟨"strong", "s95"⟩ 17), (.loc ⟨"strong", "s96"⟩ 18), (.loc ⟨"strong", "s97"⟩ 13)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s98"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s99"⟩ (.call ⟨"strong", "s100"⟩ 34 [(.loc ⟨"strong", "s101"⟩ 12), (.loc ⟨"strong", "s102"⟩ 11), (.loc ⟨"strong", "s103"⟩ 15), (.loc ⟨"strong", "s104"⟩ 10), (.loc ⟨"strong", "s105"⟩ 18), (.loc ⟨"strong", "s106"⟩ 13), (.loc ⟨"strong", "s107"⟩ 9), (.lit ⟨"strong", "s108"⟩ (.nat 0)), (.lit ⟨"strong", "s109"⟩ (.tuple []))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s110"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"strong", "s111"⟩ (.call ⟨"strong", "s112"⟩ 35 [(.loc ⟨"strong", "s113"⟩ 13), (.loc ⟨"strong", "s114"⟩ 12), (.loc ⟨"strong", "s115"⟩ 10), (.lit ⟨"strong", "s116"⟩ (.nat 0)), (.lit ⟨"strong", "s117"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"strong", "s118"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"strong", "s119"⟩ ⟨"code", 4⟩ 2 (.lit ⟨"strong", "s120"⟩ (.tuple []))))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none)))))))))] none)

def «definition_strong» : Def := ⟨"strong", 5, .plain «body_strong»⟩

-- check(input)

def «body_check» : Expr :=
  (.caseOf ⟨"check", "s0"⟩ (.call ⟨"check", "s1"⟩ 0 [(.len ⟨"check", "s2"⟩ (.loc ⟨"check", "s3"⟩ 0)), (.lit ⟨"check", "s4"⟩ (.nat 6))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s5"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s6"⟩ (.get ⟨"check", "s7"⟩ (.loc ⟨"check", "s8"⟩ 1) (.lit ⟨"check", "s9"⟩ (.nat 0))) (.letIn ⟨"check", "s10"⟩ (.get ⟨"check", "s11"⟩ (.loc ⟨"check", "s12"⟩ 2) (.lit ⟨"check", "s13"⟩ (.nat 1))) (.letIn ⟨"check", "s14"⟩ (.get ⟨"check", "s15"⟩ (.loc ⟨"check", "s16"⟩ 3) (.lit ⟨"check", "s17"⟩ (.nat 2))) (.letIn ⟨"check", "s18"⟩ (.get ⟨"check", "s19"⟩ (.loc ⟨"check", "s20"⟩ 4) (.lit ⟨"check", "s21"⟩ (.nat 3))) (.letIn ⟨"check", "s22"⟩ (.get ⟨"check", "s23"⟩ (.loc ⟨"check", "s24"⟩ 5) (.lit ⟨"check", "s25"⟩ (.nat 4))) (.letIn ⟨"check", "s26"⟩ (.get ⟨"check", "s27"⟩ (.loc ⟨"check", "s28"⟩ 6) (.lit ⟨"check", "s29"⟩ (.nat 5))) (.letIn ⟨"check", "s30"⟩ (.len ⟨"check", "s31"⟩ (.loc ⟨"check", "s32"⟩ 4)) (.caseOf ⟨"check", "s33"⟩ (.call ⟨"check", "s34"⟩ 1 [(.lit ⟨"check", "s35"⟩ (.nat 0)), (.loc ⟨"check", "s36"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s37"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s38"⟩ (.call ⟨"check", "s39"⟩ 1 [(.lit ⟨"check", "s40"⟩ (.nat 0)), (.loc ⟨"check", "s41"⟩ 1)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s42"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s43"⟩ (.call ⟨"check", "s44"⟩ 1 [(.lit ⟨"check", "s45"⟩ (.nat 0)), (.loc ⟨"check", "s46"⟩ 6)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s47"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s48"⟩ (.call ⟨"check", "s49"⟩ 1 [(.loc ⟨"check", "s50"⟩ 6), (.lit ⟨"check", "s51"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s52"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s53"⟩ (.call ⟨"check", "s54"⟩ 8 [(.loc ⟨"check", "s55"⟩ 9), (.loc ⟨"check", "s56"⟩ 4), (.loc ⟨"check", "s57"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s58"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s59"⟩ (.call ⟨"check", "s60"⟩ 0 [(.loc ⟨"check", "s61"⟩ 8), (.lit ⟨"check", "s62"⟩ (.nat 3))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"check", "s63"⟩ (.call ⟨"check", "s64"⟩ 2 [(.lit ⟨"check", "s65"⟩ (.nat 0)), (.loc ⟨"check", "s66"⟩ 10)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s67"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.letIn ⟨"check", "s68"⟩ (.call ⟨"check", "s69"⟩ 13 [(.loc ⟨"check", "s70"⟩ 12), (.loc ⟨"check", "s71"⟩ 7), (.loc ⟨"check", "s72"⟩ 13), (.loc ⟨"check", "s73"⟩ 9)]) (.caseOf ⟨"check", "s74"⟩ (.call ⟨"check", "s75"⟩ 2 [(.lit ⟨"check", "s76"⟩ (.nat 0)), (.loc ⟨"check", "s77"⟩ 0)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s78"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s79"⟩ (.call ⟨"check", "s80"⟩ 0 [(.loc ⟨"check", "s81"⟩ 12), (.lit ⟨"check", "s82"⟩ (.nat 1))]) ⟨"truth", 2⟩ [(0, (.caseOf ⟨"check", "s83"⟩ (.call ⟨"check", "s84"⟩ 0 [(.loc ⟨"check", "s85"⟩ 2), (.loc ⟨"check", "s86"⟩ 14)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s87"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s88"⟩ (.call ⟨"check", "s89"⟩ 0 [(.loc ⟨"check", "s90"⟩ 14), (.lit ⟨"check", "s91"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.call ⟨"check", "s92"⟩ 36 [(.loc ⟨"check", "s93"⟩ 17), (.loc ⟨"check", "s94"⟩ 18), (.loc ⟨"check", "s95"⟩ 12), (.loc ⟨"check", "s96"⟩ 16), (.loc ⟨"check", "s97"⟩ 13)])), (1, (.call ⟨"check", "s98"⟩ 19 [(.loc ⟨"check", "s99"⟩ 17), (.loc ⟨"check", "s100"⟩ 18), (.loc ⟨"check", "s101"⟩ 12), (.loc ⟨"check", "s102"⟩ 16), (.loc ⟨"check", "s103"⟩ 13)]))] none))] none)), (1, (.caseOf ⟨"check", "s104"⟩ (.call ⟨"check", "s105"⟩ 0 [(.len ⟨"check", "s106"⟩ (.loc ⟨"check", "s107"⟩ 11)), (.lit ⟨"check", "s108"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s109"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s110"⟩ (.call ⟨"check", "s111"⟩ 2 [(.loc ⟨"check", "s112"⟩ 3), (.loc ⟨"check", "s113"⟩ 15)]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s114"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"check", "s115"⟩ ⟨"code", 4⟩ 1 (.lit ⟨"check", "s116"⟩ (.tuple []))))] none))] none))] none))] none)))] none)), (1, (.caseOf ⟨"check", "s117"⟩ (.call ⟨"check", "s118"⟩ 0 [(.loc ⟨"check", "s119"⟩ 10), (.lit ⟨"check", "s120"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s121"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s122"⟩ (.call ⟨"check", "s123"⟩ 0 [(.len ⟨"check", "s124"⟩ (.loc ⟨"check", "s125"⟩ 9)), (.lit ⟨"check", "s126"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s127"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s128"⟩ (.call ⟨"check", "s129"⟩ 0 [(.len ⟨"check", "s130"⟩ (.loc ⟨"check", "s131"⟩ 9)), (.lit ⟨"check", "s132"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s133"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.caseOf ⟨"check", "s134"⟩ (.call ⟨"check", "s135"⟩ 10 [(.loc ⟨"check", "s136"⟩ 14), (.loc ⟨"check", "s137"⟩ 15), (.loc ⟨"check", "s138"⟩ 9), (.lit ⟨"check", "s139"⟩ (.nat 0))]) ⟨"truth", 2⟩ [(0, (.lit ⟨"check", "s140"⟩ (.case ⟨"truth", 2⟩ 0 (.tuple [])))), (1, (.cas ⟨"check", "s141"⟩ ⟨"code", 4⟩ 3 (.lit ⟨"check", "s142"⟩ (.tuple []))))] none))] none))] none))] none))] none))] none))] none))] none))] none))] none)))))))))] none)

def «definition_check» : Def := ⟨"check", 1, .plain «body_check»⟩

def program : Program := ⟨[⟨"code", 4⟩], [«definition_eq», «definition_le», «definition_lt», «definition_xor», «definition_bridge», «definition_vecScan», «definition_vec», «definition_matrixScan», «definition_matrix», «definition_weight», «definition_zeroRows», «definition_colParity», «definition_wordScan», «definition_wordProof», «definition_pow2», «definition_plainWord», «definition_plainPair», «definition_pairLoop», «definition_blocks», «definition_plain», «definition_dot», «definition_orthRow», «definition_orth», «definition_residue», «definition_resRows», «definition_divisible», «definition_subsetLoop», «definition_subset», «definition_sequence», «definition_pivot», «definition_sameSuccessor», «definition_successor», «definition_subsetParity», «definition_syndrome», «definition_setScan», «definition_sortScan», «definition_strong», «definition_check»], 37⟩

theorem «eq_value» (vs : List Value) : program.value 0 vs = (ev program.value vs «body_eq») :=
  value_plain (d := «definition_eq») rfl rfl

#print axioms «eq_value»

theorem «le_value» (vs : List Value) : program.value 1 vs = (ev program.value vs «body_le») :=
  value_plain (d := «definition_le») rfl rfl

#print axioms «le_value»

theorem «lt_value» (vs : List Value) : program.value 2 vs = (ev program.value vs «body_lt») :=
  value_plain (d := «definition_lt») rfl rfl

#print axioms «lt_value»

theorem «xor_value» (vs : List Value) : program.value 3 vs = (ev program.value vs «body_xor») :=
  value_plain (d := «definition_xor») rfl rfl

#print axioms «xor_value»

theorem «bridge_value» (vs : List Value) : program.value 4 vs = (ev program.value vs «body_bridge») :=
  value_plain (d := «definition_bridge») rfl rfl

#print axioms «bridge_value»

theorem «vecScan_value» (vs : List Value) : program.value 5 vs = (ev program.value vs «body_vecScan») :=
  value_plain (d := «definition_vecScan») rfl rfl

#print axioms «vecScan_value»

theorem «vec_value» (vs : List Value) : program.value 6 vs = (ev program.value vs «body_vec») :=
  value_plain (d := «definition_vec») rfl rfl

#print axioms «vec_value»

theorem «matrixScan_value» (vs : List Value) : program.value 7 vs = (ev program.value vs «body_matrixScan») :=
  value_plain (d := «definition_matrixScan») rfl rfl

#print axioms «matrixScan_value»

theorem «matrix_value» (vs : List Value) : program.value 8 vs = (ev program.value vs «body_matrix») :=
  value_plain (d := «definition_matrix») rfl rfl

#print axioms «matrix_value»

theorem «weight_value» (vs : List Value) : program.value 9 vs = (ev program.value vs «body_weight») :=
  value_plain (d := «definition_weight») rfl rfl

#print axioms «weight_value»

theorem «zeroRows_value» (vs : List Value) : program.value 10 vs = (ev program.value vs «body_zeroRows») :=
  value_plain (d := «definition_zeroRows») rfl rfl

#print axioms «zeroRows_value»

theorem «colParity_value» (vs : List Value) : program.value 11 vs = (ev program.value vs «body_colParity») :=
  value_plain (d := «definition_colParity») rfl rfl

#print axioms «colParity_value»

theorem «wordScan_value» (vs : List Value) : program.value 12 vs = (ev program.value vs «body_wordScan») :=
  value_plain (d := «definition_wordScan») rfl rfl

#print axioms «wordScan_value»

theorem «wordProof_value» (vs : List Value) : program.value 13 vs = (ev program.value vs «body_wordProof») :=
  value_plain (d := «definition_wordProof») rfl rfl

#print axioms «wordProof_value»

theorem «pow2_value» (vs : List Value) : program.value 14 vs = (ev program.value vs «body_pow2») :=
  value_plain (d := «definition_pow2») rfl rfl

#print axioms «pow2_value»

theorem «plainWord_value» (vs : List Value) : program.value 15 vs = (ev program.value vs «body_plainWord») :=
  value_plain (d := «definition_plainWord») rfl rfl

#print axioms «plainWord_value»

theorem «plainPair_value» (vs : List Value) : program.value 16 vs = (ev program.value vs «body_plainPair») :=
  value_plain (d := «definition_plainPair») rfl rfl

#print axioms «plainPair_value»

theorem «pairLoop_value» (vs : List Value) : program.value 17 vs = (ev program.value vs «body_pairLoop») :=
  value_plain (d := «definition_pairLoop») rfl rfl

#print axioms «pairLoop_value»

theorem «blocks_value» (vs : List Value) : program.value 18 vs = (ev program.value vs «body_blocks») :=
  value_plain (d := «definition_blocks») rfl rfl

#print axioms «blocks_value»

theorem «plain_value» (vs : List Value) : program.value 19 vs = (ev program.value vs «body_plain») :=
  value_plain (d := «definition_plain») rfl rfl

#print axioms «plain_value»

theorem «dot_value» (vs : List Value) : program.value 20 vs = (ev program.value vs «body_dot») :=
  value_plain (d := «definition_dot») rfl rfl

#print axioms «dot_value»

theorem «orthRow_value» (vs : List Value) : program.value 21 vs = (ev program.value vs «body_orthRow») :=
  value_plain (d := «definition_orthRow») rfl rfl

#print axioms «orthRow_value»

theorem «orth_value» (vs : List Value) : program.value 22 vs = (ev program.value vs «body_orth») :=
  value_plain (d := «definition_orth») rfl rfl

#print axioms «orth_value»

theorem «residue_value» (vs : List Value) : program.value 23 vs = (ev program.value vs «body_residue») :=
  value_plain (d := «definition_residue») rfl rfl

#print axioms «residue_value»

theorem «resRows_value» (vs : List Value) : program.value 24 vs = (ev program.value vs «body_resRows») :=
  value_plain (d := «definition_resRows») rfl rfl

#print axioms «resRows_value»

theorem «divisible_value» (vs : List Value) : program.value 25 vs = (ev program.value vs «body_divisible») :=
  value_plain (d := «definition_divisible») rfl rfl

#print axioms «divisible_value»

theorem «subsetLoop_value» (vs : List Value) : program.value 26 vs = (ev program.value vs «body_subsetLoop») :=
  value_plain (d := «definition_subsetLoop») rfl rfl

#print axioms «subsetLoop_value»

theorem «subset_value» (vs : List Value) : program.value 27 vs = (ev program.value vs «body_subset») :=
  value_plain (d := «definition_subset») rfl rfl

#print axioms «subset_value»

theorem «sequence_value» (vs : List Value) : program.value 28 vs = (ev program.value vs «body_sequence») :=
  value_plain (d := «definition_sequence») rfl rfl

#print axioms «sequence_value»

theorem «pivot_value» (vs : List Value) : program.value 29 vs = (ev program.value vs «body_pivot») :=
  value_plain (d := «definition_pivot») rfl rfl

#print axioms «pivot_value»

theorem «sameSuccessor_value» (vs : List Value) : program.value 30 vs = (ev program.value vs «body_sameSuccessor») :=
  value_plain (d := «definition_sameSuccessor») rfl rfl

#print axioms «sameSuccessor_value»

theorem «successor_value» (vs : List Value) : program.value 31 vs = (ev program.value vs «body_successor») :=
  value_plain (d := «definition_successor») rfl rfl

#print axioms «successor_value»

theorem «subsetParity_value» (vs : List Value) : program.value 32 vs = (ev program.value vs «body_subsetParity») :=
  value_plain (d := «definition_subsetParity») rfl rfl

#print axioms «subsetParity_value»

theorem «syndrome_value» (vs : List Value) : program.value 33 vs = (ev program.value vs «body_syndrome») :=
  value_plain (d := «definition_syndrome») rfl rfl

#print axioms «syndrome_value»

theorem «setScan_value» (vs : List Value) : program.value 34 vs = (ev program.value vs «body_setScan») :=
  value_plain (d := «definition_setScan») rfl rfl

#print axioms «setScan_value»

theorem «sortScan_value» (vs : List Value) : program.value 35 vs = (ev program.value vs «body_sortScan») :=
  value_plain (d := «definition_sortScan») rfl rfl

#print axioms «sortScan_value»

theorem «strong_value» (vs : List Value) : program.value 36 vs = (ev program.value vs «body_strong») :=
  value_plain (d := «definition_strong») rfl rfl

#print axioms «strong_value»

theorem «check_value» (vs : List Value) : program.value 37 vs = (ev program.value vs «body_check») :=
  value_plain (d := «definition_check») rfl rfl

#print axioms «check_value»

end Generated

namespace Dump
def atom (s : String) : String := toString s.utf8ByteSize ++ ":" ++ s
def row (xs : List String) : String := String.join (xs.map atom) ++ "\n"
def c (x : Choice) : List String := [x.name,toString x.count]
partial def value : Value → String
  | .nat n => row ["nat",toString n]
  | .tuple vs => row ["tuple",toString vs.length] ++ String.join (vs.map value)
  | .case ch j v => row (["case"] ++ c ch ++ [toString j]) ++ value v
def at_ (s : Site) := [s.definition,s.occurrence]
def op : PrimOp → String | .add => "add" | .sub => "sub" | .compare => "compare"
partial def walk : Expr → String
  | .loc s i => row (at_ s ++ ["local",toString i])
  | .lit s v => row (at_ s ++ ["literal"]) ++ value v
  | .letIn s x y => row (at_ s ++ ["let"]) ++ walk x ++ walk y
  | .call s f es => row (at_ s ++ ["call",toString f,toString es.length]) ++ String.join (es.map walk)
  | .tup s es => row (at_ s ++ ["tuple",toString es.length]) ++ String.join (es.map walk)
  | .cas s ch j e => row (at_ s ++ ["case"] ++ c ch ++ [toString j]) ++ walk e
  | .caseOf s e ch arms els =>
    row (at_ s ++ ["case_of"] ++ c ch ++ [toString arms.length,if els.isSome then "1" else "0"])
    ++ walk e ++ String.join (arms.map fun (j,b) => row ["arm",toString j] ++ walk b)
    ++ (match els with | some b => walk b | none => "")
  | .prim s o l r => row (at_ s ++ ["prim",op o]) ++ walk l ++ walk r
  | .len s t => row (at_ s ++ ["length"]) ++ walk t
  | .get s t i => row (at_ s ++ ["get"]) ++ walk t ++ walk i
def pattern : Pattern → String
  | .var => row ["var"]
  | .con0 ch j => row (["con0"] ++ c ch ++ [toString j])
  | .con1 ch j p => row (["con1"] ++ c ch ++ [toString j]) ++ pattern p
def rule (r : Rule) : String := row ["rule",toString r.patterns.length] ++ String.join (r.patterns.map pattern) ++ walk r.body
def defn (d : Def) : String := row ["definition",d.name,toString d.arity] ++ match d.body with
  | .plain e => row ["plain"] ++ walk e
  | .ruled rs => row ["ruled",toString rs.length] ++ String.join (rs.map rule)
def program (p : Program) : String :=
  row ["entry",toString p.entry,toString p.declared.length,toString p.defs.length] ++
  String.join (p.declared.map fun x => row ("declared" :: c x)) ++ String.join (p.defs.map defn)
end Dump


def main : IO Unit := IO.print (Dump.program Generated.program)
