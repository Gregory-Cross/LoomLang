import Shelf4.Colours.Price.CE
set_option linter.all false
set_option linter.deprecated false
namespace LoomE4.ColourBound639
open Allow639 ColourPrice631
def U := (⟨1,0⟩:Pair)
def G (n:Nat):Pair:=nKTariffs n .get
def L (n:Nat):Pair:=nKTariffs n .len
def X (n:Nat):Pair:=nKTariffs n .cmp
def Y (n:Nat):Pair:=nKTariffs n .rowCmp
def S (n:Nat):Pair:=nKTariffs n .sub
def H (n:Nat):Pair:=nKTariffs n .shr
def D (n:Nat):Pair:=nKTariffs n .band
def sc (i:Nat)(p:Pair):Pair:=⟨i*p.W,i*p.C⟩
@[simp] theorem sc_W (i:Nat)(p:Pair):(sc i p).W=i*p.W:=rfl
@[simp] theorem sc_C (i:Nat)(p:Pair):(sc i p).C=i*p.C:=rfl
def tri : Nat→Nat | 0=>0 | i+1=>tri i+i
def base (n:Nat):Pair:=sc 3 U+X n
def rowSeg (n:Nat):Pair:=sc 29 U+sc 3 (G n)+sc 6 (X n)+Y n+S n+H n
def graphSeg (n:Nat):Pair:=sc 31 U+G n+sc 5 (X n)+S n+H n+D n
def symSeg (n:Nat):Pair:=sc 32 U+sc 2 (G n)+sc 3 (X n)+S n+sc 2 (H n)+sc 2 (D n)
def colourSeg (n:Nat):Pair:=sc 20 U+G n+sc 5 (X n)+S n
def edgeSeg (n:Nat):Pair:=sc 34 U+sc 3 (G n)+sc 6 (X n)+S n+H n+D n
def outerSeg (n:Nat):Pair:=sc 19 U+sc 3 (X n)+S n
def pairSeg (n:Nat):Pair:=sc 33 U+sc 3 (G n)+sc 5 (X n)+S n+H n+D n
def edgeBill (n:Nat):Pair:=sc 4 U+G n+H n+D n
def rowsBill (n i:Nat):Pair:=sc i (rowSeg n)+base n
def symBill (n i:Nat):Pair:=sc i (symSeg n)+base n
def graphBill (n i:Nat):Pair:=sc i (graphSeg n)+sc (tri i) (symSeg n)+sc (i+1) (base n)
def coloursBill (n i:Nat):Pair:=sc i (colourSeg n)+base n
def edgesBill (n i:Nat):Pair:=sc i (edgeSeg n)+base n
def colourGraphBill (n i:Nat):Pair:=sc i (outerSeg n)+sc (tri i) (edgeSeg n)+sc (i+1) (base n)
def pairsBill (n i:Nat):Pair:=sc i (pairSeg n)+base n
def cliqueGraphBill (n i:Nat):Pair:=sc i (outerSeg n)+sc (tri i) (pairSeg n)+sc (i+1) (base n)
end LoomE4.ColourBound639
