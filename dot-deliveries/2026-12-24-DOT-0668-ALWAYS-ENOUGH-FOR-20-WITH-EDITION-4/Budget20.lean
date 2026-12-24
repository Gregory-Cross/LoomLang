import Neighbors20
import Tree20
namespace LoomE4.Ramsey668
open Tariff668 ExactBody668
def rowV (rows:List Nat):Value := .tuple (rows.map Value.nat)
def scale668 (k:Nat)(p:Pair):Pair := ⟨k*p.W,k*p.C⟩
def symBill (B n:Nat):Pair := scale668 32 ⟨1,0⟩ + scale668 4 (qCmp B) + scale668 2 (qGet B) + qAB B + scale668 2 (qBit B) + scale668 2 (qShr B n)
def validBill (B n:Nat):Pair := scale668 40 ⟨1,0⟩ + scale668 7 (qCmp B) + scale668 2 (qGet B) + qAB B + qBit B + qShl n + qShr B n
def searchBill (B n:Nat):Pair := scale668 86 ⟨1,0⟩ + scale668 14 (qCmp B) + qGet B + scale668 5 (qAB B) + scale668 4 (qBit B) + scale668 2 (qShl n) + scale668 2 (qShr B n)
def mainBill (B n:Nat):Pair := scale668 76 ⟨1,0⟩ + scale668 13 (qCmp B) + scale668 4 (qGet B) + scale668 2 (qLen B) + qShl n + scale668 2 (qAB B) + qCase B
def validTotal (B n:Nat):Pair := scale668 (n+1) (validBill B n) + scale668 (n*(n+1)) (symBill B n)
def searchTotal (B n s i:Nat):Pair := scale668 (Tree667.nodes (n-i) s) (searchBill B n)
def wholeBudget (B n s t:Nat):Pair := entryQuote.price + mainBill B n + validTotal B n + searchTotal B n s 0 + searchTotal B n t 0
end LoomE4.Ramsey668
