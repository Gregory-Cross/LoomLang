"""Wrong texts: each must be refused, with the right line and with the words that say what to do."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else __file__.rsplit('/', 2)[0] + '/tool')
import loomtext as L
WRONG = [  # what is wrong, the line, words of the message, the text
 ('a hidden line in a comment', 1, 'U+2028', '# the bound is 2\u2028two = 9\nmain(x) = x\n'),
 ('a name that turns the writing', 1, 'U+202E', 'main(x) = x + 12\u202e34\n'),
 ('a no-break space', 2, 'U+00A0', 'main(x) =\n  x +\u00a01\n'),
 ('an else in the wrong column', 5, 'column', 'main(x) =\n  if x > 1 then\n    let a = x\n    if a > 2 then a\n  else 3\n'),
 ('an else that could belong to two ifs', 2, 'parentheses', 'main(x) =\n  if x > 1 then if x > 2 then 3 else 4\n  5\n'),
 ('a guard with nothing after it', 2, 'no else', 'main(x) =\n  if x > 1 then 3\n'),
 ('the line after a guard is moved', 3, 'same column', 'main(x) =\n  if x > 1 then 3\n    x\n'),
 ('minus and plus side by side', 1, 'need parentheses', 'main(x) = x - 3 + 2\n'),
 ('two questions in one if', 2, 'a second if', 'main(x) =\n  if x > 1 and x < 9 then 3\n  x\n'),
 ('a chain of comparisons', 2, 'a second if', 'main(x) =\n  if 1 < x < 9 then 3\n  x\n'),
 ('== for =', 2, 'write = once', 'main(x) =\n  if x == 1 then 3\n  x\n'),
 ('a negative number', 1, 'no negative numbers', 'main(x) = x + -1\n'),
 ('a fraction', 1, 'no fractions', 'main(x) = x + 1.5\n'),
 ('a sign from a book', 2, 'write >=', 'main(x) =\n  if x ≥ 1 then 3\n  x\n'),
 ('* without edition 4', 1, 'edition 4', 'main(x) = x*x\n'),
 ('an if below a plus', 2, 'let', 'main(x) =\n  x + (if x = 0 then 1 else 2)\n'),
 ('a constant and a parameter of one name', 3, 'const x', 'x = 5\n\nmain(x) = x\n'),
 ('one name for two lets', 4, 'line 3', 'main(x) =\n  if x = 0 then\n    let a = 1; a\n  let a = 2\n  a\n'),
 ('a let that covers a parameter', 2, 'choose another', 'f(option.1(v)) =\n  let v = 3\n  v\nmain(x) = f(x)\n'),
 ('too many operands', 2, 'takes 2 operands, not 1', 'main(x) =\n  f(x)\nf(a, b) = a\n'),
 ('a word that means nothing', 2, 'no meaning', 'main(x) =\n  n + 1\n'),
 ('a case that does not exist', 1, 'counted from 0', 'main(x) = truth.2\n'),
 ('a choice that nobody declared', 1, 'choice leaf', 'main(x) = leaf.0(x)\n'),
 ('a case that is not covered', 2, 'add the others', 'main(x) =\n  case x\n    option.0 -> 1\n'),
 ('two constants with one value', 3, 'one name', 'main(x) = x + one\none = 1\nuno = 1\n'),
 ('a definition without a parameter', 1, 'for a constant', 'k() = 3\nmain(x) = x\n'),
 ('a rule after one that takes all', 2, 'never be used', 'f(x) = x\nf(option.1(v)) = v\nmain(x) = f(x)\n'),
 ('a bracket that stays open', 1, 'expected ,', 'main(x) = f(x\nf(a) = a\n'),
 ('no main', 1, 'no definition main', 'f(x) = x\n'),
 ('= for a let is missing', 2, 'expected =', 'main(x) =\n  let a 3\n  a\n'),
 ('a zero in front', 1, 'zero in front', 'main(x) = x + 007\n'),
 ('one name twice on the left', 1, 'the same name', 'f(a, a) = a\nmain(x) = f(x, x)\n'),
 ('one name twice in a rule', 1, 'cannot ask whether two values are equal', 'f(option.1(a), a) = a\nmain(x) = f(x, x)\n'),
]
bad = 0
for what, line, words, text in WRONG:
    try: L.Program(text); said = 'ACCEPTED'
    except L.Refused as e: said = str(e)
    ok = said.startswith(f'line {line}: ') and words in said; bad += not ok
    if '-v' in sys.argv or not ok: print('ok ' if ok else 'BAD', f'{what}: {said}')
print(len(WRONG) - bad, 'of', len(WRONG), 'wrong texts are refused with the right line and words'); sys.exit(bad > 0)
