# Twelve programs

Language: edition 3. `⟨…⟩` forms a tuple, `⟨⟩` the empty one, `opt.1(e)` forms the case `option.1`, and `e+f`, `e-f` (0 if f is larger), `cmp(e,f)` (`order.0` less, `.1` equal, `.2` greater), `len(t)`, `t[i]` (field i from 0) are the operations. A number standing in an expression is a written literal. "one site" says that both operands are the same place in the text, which runs twice. Everything else that looks equal is written twice. In `case s of c {k(b) → e} else f` the binder b is the content of the case. A definition with several lines is a definition by rules, tried from the top.

| No | Program | Input x |
|---|---|---|
| 1 | `main(x) = f(x) + f(f(x))`; `f(y) = y+1` | 3 |
| 2 | `main(x) = ⟨p(x), let t = p(x) in q(t), q(p(x))⟩`; `p(a) = ⟨a,a⟩`; `q(b) = len(b)` | 5 |
| 3 | `main(x) = sw(x)[k(x)]`; `sw(p) = ⟨p[1],p[0]⟩`; `k(p) = case cmp(p[0],p[1]) of order {0(l) → 0} else 1` | ⟨6,9⟩ |
| 4 | `main(x) = S+S` (one site); `S = T+T` (one site); `T = f(x)`; `f(y) = y+1` | 0 |
| 5 | `main(x) = ⟨x+1, case wrap(x) of option {1(b) → ⟨g(b),b⟩} else 0⟩`; `wrap(y) = opt.1(⟨y,y⟩)`; `g(p) = len(p)` | 4 |
| 6 | `main(x) = ⟨x+x, un(⟨x⟩, opt.0(⟨⟩))⟩` (x+x: two reads); `un(opt.1(v), w) = v`; `un(a, opt.1(u)) = u` | 1 |
| 7 | `main(x) = go(x,⟨⟩)`; `go(opt.1(v), acc) = go(v, ⟨v, len(acc)⟩)`; `go(z, acc) = acc` | opt.1(opt.1(0)) |
| 8 | `main(x) = sum(x)`; `sum(n) = case cmp(n,0) of order {1(e) → 0} else n + sum(n-1)` | 3 |
| 9 | `main(x) = let a = ⟨x+1, len(x)⟩ in let b = a[0] in ⟨b, a[5], a+a, x-b⟩` (a+a: one site) | 6 |
| 10 | `main(x) = f(x,x)`; `f(n,k) = let d = n-1 in case cmp(d,0) of order {1(e) → ⟨d,k⟩} else f(d, k+d)`. Once with L enough, once with L one less than needed | 3 |
| 11 | `main(x) = k3(⟨x⟩, let u = x+x in k3(x,u,u), k3(⟨x,x⟩, x, ⟨⟩))` (x+x: two reads); `k3(a,b,c) = ⟨b, id(c)⟩`; `id(z) = z` | 1 |
| 12 | `main(x) = ev(opt.1(opt.1(x)))`; `ev(opt.1(v)) = od(v)`; `ev(z) = truth.1(z)`; `od(opt.1(v)) = ev(v)`; `od(z) = truth.0(z)` | 0 |
