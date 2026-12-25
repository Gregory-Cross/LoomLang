import MainNone24
namespace LoomE4.Inequalities
open ExactBody668
set_option maxRecDepth 30000
set_option maxHeartbeats 30000000
def bestBaseOps (m n g:Nat):Pair:=frontOps m m+(addQuote n 1).price+
 lenCost 5+(compareQuote 5 5).price+pickCost 0+pickCost 2+pickCost 3+pickCost 4+
 lenCost g+(addQuote n 1).price+(compareQuote g (n+1)).price
def bestBefore (m n:Nat):Pair:=bestBaseOps m n (n+1)+lenCost m+(compareQuote m m).price
def bestGoalBad (m n g:Nat)(p:Pair):Pair:=⟨33,0⟩+bestBaseOps m n g+p
def bestYBad (m n y:Nat)(p:Pair):Pair:=⟨35,0⟩+bestBaseOps m n (n+1)+lenCost y+(compareQuote y m).price+p
def bestMainPrice (m n K:Nat)(G:Value)(pf rf:Bool)(p q r s:Pair):Pair:=
 (if pf then (if rf then ⟨60,0⟩ else ⟨48,0⟩) else ⟨42,0⟩)+bestBefore m n+p+q+
 (if pf then r else ⟨0,0⟩)+
 (if pf && rf then pickCost 1+pickCost 1+(tupleQuote [G,.nat K]).price+qCase+(addQuote 1 K).price+s else ⟨0,0⟩)
end LoomE4.Inequalities
