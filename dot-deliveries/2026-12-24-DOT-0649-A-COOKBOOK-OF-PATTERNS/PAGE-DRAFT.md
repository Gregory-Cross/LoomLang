# Ten patterns to copy (proposed written form)
Use ASCII, indentation by spaces, one unary main, final input and grant lines. `python3 loomtext.py doc p.loom > p.json` turns text into today's JSON; open/run that start. Use `input 3` and `grant 100000 10000` unless shown otherwise. Read today's JSON form in the accompanying files. Text form is proposed; standard edition 3 unless `edition 4` is the first line.

1. **Read a value:** `main(x) = x`. Names stand for one value; two local sites may name it.
2. **Arithmetic:** `main(x) = x + x`. Minus stops at zero. For multiplication use edition 4.
3. **Compare:** `main(x) = compare(x, 4)`. Results order.0 less, order.1 equal, order.2 greater.
4. **Choose:** `main(x) = if x < 4 then 4 else x`. Only chosen branch pays. A wrong-kind question gives none.
5. **Call:** two definitions, main and twice.
```
main(x) = twice(x)
twice(n) = n + n
```
6. **Read a tuple:** `main(t) = t[1]`; `input <2, 5>`. Index begins at zero.
7. **Length:** `main(t) = length(t)`; same input. Use before indexing.
8. **Name a computed result:**
```
main(n) =
  let double = n + n
  double + double
```
9. **Give an optional answer:** `main(x) = option.1(x)` (has value); `option.0` means none.
10. **Loop with total:** call yourself in last place with updated count and total.
```
main(n) = sum(n, 0)
sum(n, acc) = if n = 0 then acc else sum(n - 1, acc + n)
input 4
grant 100000 10000
```
A sum over a list uses an index and length guard, e.g.
```
main(t) = walk(t, 0, 0)
walk(t, i, acc) =
  if i = length(t) then acc
  else walk(t, i + 1, acc + t[i])
input <2, 5>
grant 100000 10000
```
Do not put an `if` directly inside arithmetic or tuple access; use let or a helper. Do not access past the last field.
