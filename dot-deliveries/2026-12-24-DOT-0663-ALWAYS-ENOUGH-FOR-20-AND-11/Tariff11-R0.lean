import LoomE3.Width
import LoomE3.Rules
namespace LoomE3.Tariff663
def cap (B:Nat):Pair:=⟨5*B+4*bits (4*B+4)+3,B+1⟩
theorem adds {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B)(hz:bits (x+y)≤B+1) :
 (addQuote x y).price≤cap B := by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by unfold pw; omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 simp [addQuote,Quote.price,cap,Pair.le_def];omega
theorem subs {B x y:Nat}(hx:bits x≤B)(hy:bits y≤B):
 (subQuote x y).price≤cap B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by unfold pw;omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 have hz:bits (x-y)≤B:=Nat.le_trans (bits_mono (Nat.sub_le x y)) hx
 simp [subQuote,Quote.price,cap,Pair.le_def];omega
theorem compares {B x y:Nat}(hB:1≤B)(hx:bits x≤B)(hy:bits y≤B):
 (compareQuote x y).price≤cap B:=by
 have hp:pw (bits x) (bits y)≤bits (4*B+4):=bits_mono (by unfold pw;omega)
 have hm:max (bits x) (bits y)≤B:=by omega
 unfold compareQuote
 dsimp only
 split <;> simp [Quote.price,Quote.known,cap,Pair.le_def] <;> omega
theorem wrongs {B:Nat}{a b:Value}{r:Row}(ha:a.h≤B)(hb:b.h≤B):
 (wrongQuote r a b).price≤cap B:=by simp [wrongQuote,Quote.price,Quote.known,cap,Pair.le_def];omega
theorem cases_cap {B:Nat}{v:Value}(hB:1≤B)(hv:v.h≤B):
 (caseQuote v).price≤cap B:=by simp [caseQuote,Quote.price,Quote.known,cap,Pair.le_def];omega
theorem nat_length {B:Nat}{vs:List Value}(hv:bits vs.length≤B) :
 (lengthEvent (.tuple vs)).1.price≤cap B:=by simp [lengthEvent,Quote.price,Quote.known,cap,Pair.le_def];omega
theorem get_cap {B:Nat}{t i:Value}(ht:t.h≤B)(hi:i.h≤B):
 (getEvent t i).1.price≤cap B:=by
 cases t <;> cases i <;> simp [getEvent,Quote.price,Quote.known,Pair.le_def,cap,Value.h] at * <;> try omega
 split <;> simp [Quote.price,Quote.known,Pair.le_def,cap,Value.h] at * <;> omega
#print axioms adds
#print axioms subs
#print axioms compares
#print axioms wrongs
#print axioms cases_cap
#print axioms nat_length
#print axioms get_cap
end LoomE3.Tariff663
