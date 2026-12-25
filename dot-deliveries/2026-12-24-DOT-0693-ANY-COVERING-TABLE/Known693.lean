import Complete693
namespace Cover693
open CoverFib690
def knownA : Nat := 106276436867
def knownB : Nat := 35256392432
def knownRows : List CoverFib690.Row := [⟨2,1,3⟩,⟨3,3,4⟩,⟨5,4,5⟩,⟨7,5,8⟩,⟨11,6,10⟩,⟨17,2,9⟩,⟨19,14,18⟩,⟨23,17,24⟩,⟨31,0,30⟩,⟨41,18,20⟩,⟨47,9,16⟩,⟨61,12,15⟩,⟨107,8,36⟩,⟨181,80,90⟩,⟨541,62,90⟩,⟨1103,33,48⟩,⟨2521,48,60⟩]
set_option maxHeartbeats 50000000
set_option maxRecDepth 100000
theorem known_checked : tableCheck knownA knownB 720 knownRows=true:=by decide +kernel
theorem known_gcd : Nat.gcd knownA knownB=1:=by decide +kernel
theorem known_no_prime (n:Nat):¬PrimeNat (term knownA knownB n):=check_no_prime known_checked n
theorem known_general:generalCheck knownA knownB 720 knownRows=true:=
 generalCheck_complete (tableCheck_sound known_checked)
#print axioms known_no_prime
#print axioms known_gcd
#print axioms known_general
end Cover693
