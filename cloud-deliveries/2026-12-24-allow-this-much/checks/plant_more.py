FAULTS['gcd']=('GcdProof.lean',[('d ∣ a → d ∣ b → d ∣ g := by\n  have','d ∣ a → d ∣ g := by\n  have','every divisor of a alone'),
 ('s * a = g + t * b then yes','s * a = t * b then yes','a wrong equation in what the program is said to do'),
 ('theorem yesRun {a b g u v s t : Nat} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs program σ (input a b g u v s t) k o)\n    (hy : o.result = .returned yes)','theorem yesRun {a b g u v s t : Nat} {σ : Schedule} {k : Pair} {o : Outcome} (h : Runs program σ (input a b g u v s t) k o)\n    (hy : o.result = .returned no)','no in place of yes')])
FAULTS['net']=('Shelf4/Network/Price.lean',[('s*(2*n+9) + 30','s*(2*n+7) + 30','the coefficient of the comparators too small'),
 ('2^n*(8*n + 3*s + 7) + ','','construction without its large part'),('(hv : valid n cs) (k : Pair) (hk','(k : Pair) (hk','networks that are not valid')])
FAULTS['count']=('Shelf4/Count/Allowance.lean',[('  ⟨N * (r + 43 * q','  ⟨N * (r + 20 * q','20 for each prime in place of 43'),
 ('N * (12 * q + 12 * L + 6) + 2 * T⟩','N * (12 * q + 6) + 2 * T⟩','the count at the end forgotten'),
 ('theorem enough {N r q : Nat} {k : Pair} (hr : N ≤ r * r) (hq','theorem enough {N r q : Nat} {k : Pair} (hr : N ≤ 2 * (r * r)) (hq','r smaller than the root')])
FAULTS['price19']=('Shelf4/Count/Price.lean',[('fee 9 +','fee 8 +','one read of a turn not paid'),('fee 5+r.2','fee 4+r.2','the call of strike not paid'),
 ('(mulQuote p p).price','(mulQuote p n).price','the product of the wrong numbers')])
FAULTS['0620sum']=('SumAllowance620.lean',[('14*D+15+12*P D','14*D+15+11*P D','eleven powers in place of twelve'),('⟨3+(n+1)*turnW','⟨3+n*turnW','one turn left out'),('bits (n*(n+1)+2)','bits (n+2)','the sum taken as no longer than n')])
FAULTS['0620rem']=('PolyRem620.lean',[('(hd:0<d) :\n ∃','(hd:0≤d) :\n ∃','division by 0 admitted'),('(bits n+1)*turnC','(bits n)*turnC','one turn less'),('p ∧ r≤n','p ∧ r<n','a remainder smaller than n')])
FAULTS['0623cost']=('CostRun623.lean',[('(acc+q.price)','(q.price)','the sum starts anew at each step'),('| .halt e=>some (e,acc)','| .halt e=>some (e,⟨0,0⟩)','the price dropped at the end'),('(hf:o.result.finished=true)','(_hf:True)','also for a run that was cut off')])
FAULTS['0623net']=('NetPrice623.lean',[('(rawExact x).1=.returned v ∧','(rawExact x).1=.returned yes ∧','always yes'),('b≤1 ∧ program.value 10','b≤0 ∧ program.value 10','the check of the comparators always says no'),('∃ v,program.value 16 [x]=some v := by','program.value 16 [x]=some invalid := by','no input gets an answer')])
