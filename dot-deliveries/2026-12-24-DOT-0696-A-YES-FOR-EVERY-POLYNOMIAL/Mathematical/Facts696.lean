import Final692
namespace LoomE4.Poly682.Appearance696
open LoomE4 LoomE4.Poly682 LoomE4.Poly682.Final LoomE4.Poly682.Arithmetic
def D696 (n p a Fp Fm H:Nat):Nat:=sourceA n p a Fp Fm*(H+1)^n
def B696 (n p a Fp Fm H:Nat):Nat:=2*D696 n p a Fp Fm H+2*H+3
def N696 (n p a Fp Fm H:Nat):Nat:=
 evaluateCode Fp (sourceT n p a) (B696 n p a Fp Fm H) (n+1)-
 evaluateCode Fm (sourceT n p a) (B696 n p a Fp Fm H) (n+1)
def Facts696 (n p a Fp Fm H:Nat)(fs:List Value):Prop:=
 let M:=sourceM p a
 let T:=sourceT n p a
 let B:=B696 n p a Fp Fm H
 let X:=evaluateCode Fp T B (n+1)
 let Y:=evaluateCode Fm T B (n+1)
 2≤n ∧ 2≤p ∧ 0<a ∧
 program.value 6 [.nat p,.nat 2]=some (.nat 1) ∧
 0<fs.length ∧
 digitsCode Fp T M 1 n=1 ∧ digitsCode Fm T M 0 n=1 ∧
 2*H<M ∧
 program.value 12 [.tuple fs,.nat 0,.nat fs.length,.nat 0,.nat 1,.nat n,.nat p,.nat M,.nat T,
   .nat (subCode Fp Fm T M (n+1))]=some (.nat 1) ∧
 Y<X ∧
 program.value 16 [.tuple fs,.nat 0,.nat fs.length,.nat 0,.nat 1,.nat n,.nat T,.nat M,.nat H,.nat B,.nat (X-Y)]=some (.nat 1)
end LoomE4.Poly682.Appearance696
