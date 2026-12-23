# The twelve, by hand from PAGE.md

Worked out before anything else on the branch alive-one-page was opened. One entry for each LiveCheck: `event: values+calls+g = sum`. After `;` stands what is alive (values+calls) before the next event if something ended.

| No | Steps | `largest_alive` | End |
|---|---|---:|---|
| 1 | entry 0+0+1=1 · call f 0+1+2=3 · add4 0+3+3=6; 3+1 · inner f 3+1+3=7 · add4 3+4+3=10; 6+1 · outer f 6+1+3=10 · add5 6+4+3=13; 6+1 · add9 6+1+4=11 | 13 | 9 |
| 2 | entry 0+0+1=1 · p 0+1+2=3 · tuple 0+3+3=6; 3+1 · p 3+1+3=7 · tuple 3+4+3=10; 6+1 · q(t) 6+1+4=11 · len 6+5+2=13; let ends, 5+1 · p 5+1+4=10 · tuple 5+5+3=13; 8+1 · q 8+1+4=13 · len 8+5+2=15; 7+1 · tuple 7+1+4=12 | 15 | ⟨⟨5,5⟩,2,2⟩ |
| 3 | entry 1 · sw 0+1+2=3 · tuple 0+3+3=6; 3+1 · k 3+1+3=7 · cmp 3+4+2=9; subject ends 3+4, return 3+1 · get, none | 9 | 9, a value of the start |
| 4 | entry 1 · f 0+1+2=3 · add 0+3+1=4; 1+1 · f 1+1+3=5 · add 1+4+1=6; 2+1 · S 2+1+2=5; 2+1 · f 2+1+3=6 · add 2+4+1=7; 3+1 · f 3+1+4=8 · add 3+5+1=9; 4+1 · S 4+1+2=7; 4+1 · add4 4+1+3=8 | 9 | 4 |
| 5 | entry 1 · add5 0+1+3=4 · wrap 3+1+3=7 · tuple 3+4+3=10 · case 6+4+2=12; 8+1, choice 6+1 · g 6+1+4=11 · len 6+5+2=13; 8+1 · tuple 8+1+3=12 · tuple 11+1+3=15 | 15 | ⟨5,⟨2,⟨4,4⟩⟩⟩ |
| 6 | entry 1 · add2 0+1+2=3 · ⟨x⟩ 2+1+2=5 · ⟨⟩ 4+1+1=6 · case 5+1+2=8 · call un 7+1+3=11 | 11 | failure, ⟨1⟩ and opt.0(⟨⟩) |
| 7 | entry 1 · ⟨⟩ 0+1+1=2 · go 1+1+2=4 · len0 1+3+1=5 · tuple 2+3+3=8; jump 4+3 · len2 4+3+2=9 · tuple 6+3+3=12; jump 5+3 | 12 | ⟨0,2⟩ |
| 8 | entry 1 · sum 0+1+2=3 · cmp 0+3+2=5; 0+3 · sub2 0+3+2=5 · sum 2+3+3=8 · cmp 2+6+2=10; 2+6 · sub1 2+6+1=9 · sum 3+6+3=12 · cmp 3+9+2=14; 3+9 · sub0 3+9+1=13 · sum 4+9+3=16 · cmp 4+12+2=18; 4+12, return 3+9 · add1 3+9+1=13; 3+6 · add3 3+6+2=11; 2+3 · add6 2+3+3=8 | 18 | 6 |
| 9 | entry 1 · add7 0+1+3=4 · len of 6, none · tuple 3+1+3=7 · get, get, a+a, none · sub0 6+1+1=8 · tuple 7+1+5=13 | 13 | ⟨7,none,none,0⟩ |
| 10 | entry 1 · f 0+1+2=3 · sub2 0+3+2=5 · cmp 2+3+2=7; 2+3 · add5 2+3+3=8; jump 5+3 · sub1 5+3+1=9 · cmp 6+3+2=11; 6+3 · add6 6+3+3=12; jump 4+3 · sub0 4+3+1=8 · cmp 5+3+2=10; 5+3 · tuple 5+3+3=11 | 12 | ⟨0,6⟩. With L = 11 the run ends at the second k+d: values 6, calls 3, growth 3, limit 11, deficit 1; `largest_alive` 11 |
| 11 | entry 1 · ⟨x⟩ 0+1+2=3 · add2 2+1+2=5 · k3 4+1+4=9 · id 4+5+5=14; 4+5 · tuple 4+5+3=12; 7+1 · ⟨x,x⟩ 7+1+3=11 · ⟨⟩ 10+1+1=12 · k3 11+1+4=16 · id 11+5+5=21; 11+5 · tuple 11+5+3=19; 11+1 · k3 11+1+2=14 · id 11+3+5=19; 11+3 · tuple 11+3+3=17 | 21 | ⟨⟨2,2⟩,⟨1,⟨⟩⟩⟩ |
| 12 | entry 1 · case 0+1+2=3 · case 2+1+2=5 · ev 4+1+2=7 · od 4+3+3=10 · ev 4+6+3=13 · case 4+9+2=15 | 15 | truth.1(0) |

## Questions to the page met on the way

1. Which calls are jumps is E3-c's matter; the page alone doesn't say that a let body and a chosen branch are in tail position (10).
2. "the empty tuple inside a comparison" counts 0, but `⟨⟩` written in a program is formed and counts 1. The page says so only by leaving it out of the list (6, 7).
3. In 4 the INFERENCE under "Open calls" speaks of one child for both positions. Two such operations one inside the other give 1, 2, 2 and 3 kept places for the one place `f(x)`.
4. A stray `,,` stands in A-e.5.
