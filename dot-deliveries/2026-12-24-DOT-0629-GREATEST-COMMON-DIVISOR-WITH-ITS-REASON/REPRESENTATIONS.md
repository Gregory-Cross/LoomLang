# Like-for-like source line count (PROPOSED notation)
 
One nonempty body line per guard, named multiplication, or final relationship. Same entry decoder, contract, zero convention and divisibility guards; no counted declarations or comments. These are readings of the real resolved moved graph and of an unimplemented signed version, not surface Loom syntax. For the signed version u and v are signed coefficients rather than magnitudes.
 
## Moved body
 
```text
if g = 0: return (a = 0 and b = 0)
if rem(a,g) ≠ 0: return no
if rem(b,g) ≠ 0: return no
p := a*u
t := b*v
if s = 0: return p = t+g
if s = 1: return t = p+g
return no
```
 
## Signed body
 
```text
if g = 0: return (a = 0 and b = 0)
if rem(a,g) ≠ 0: return no
if rem(b,g) ≠ 0: return no
p := a*u
t := b*v
return p+t = g
```
 
Sign source deltas: one extra field with moved sides; 8 versus 6 body lines, and 2 versus 1 linear-divisibility branches. These are not measurements of implementation length, readability in all cases, or a future price. Core Lean soundness proof lengths are also counted separately, including theorem headers. Those include casts into and out of Int in the signed proof.
