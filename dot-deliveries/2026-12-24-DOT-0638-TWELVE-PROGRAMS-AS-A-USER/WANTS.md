# Before seeing translator messages (first-written friction)

01: I wanted shorter min(n,10) as an ordinary predefined helper, but explicit if reads easily; page gives no min.
02: I'd like main(<a,b>) tuple destructuring; page says one parameter then index. Used two lets. Truncated subtraction made the branch necessary.
03: I wanted 2*(a+b) inline. Page says adjacent arithmetic needs parentheses and does not show identifier underscore rule; split half_perimeter into let and use multiplication as table shows. I hope underscore is legal.
04: direct divmod feels good. Page calls it pair, I have to remember quotient index0 and remainder1 later. No extra naming needed.
05: I wanted a while/loop syntax and tuple accumulator without explicit function. Self-call is clear enough; unsure whether 10000/1000 sufficient since page estimates small loop work but not width-dependent operations. and() is bit-and rather than boolean.
06: I'd prefer a fold/max reduction. I wanted next=if directly as call argument (page allows that), but used let for readability. I don't know whether comparison to length(t) parses directly; the page says if asks a question between two numbers.
07: I wanted if x>3 and x<8 then add 1 else 0. Page says no boolean and; guard branches duplicate recursive call and the increment. A helper in a language without condition composition would tidy it, but this first program intentionally follows page.
08: I'd like n % 3 = 0 rather than divmod pair + slot. Need one named quotient/remainder value; page explicitly gives divmod only. Guard plus option.1(n) expresses found value nicely.
09: I want names zero/even/odd instead of numeric cases (self-documenting). Page only gives choice leaf 3 and integer alternatives; comment could help. Named custom choice itself easy.
10: Rules are concise for option elimination. I wanted maybe|default as an operator but rule pair is readable. The page permits if-else inside expressions; I hope let initializer can be an if. The variable old occurs in one rule but is unused in another, which I think is legal.
11: A zip/fold would be natural. I used nested tuples with two indices in the main and indexed accumulation. Assumption equal length in question; no explicit shape validation requested. Page doesn't say how whitespace around nested brackets is tokenized.
12: I wanted built-in gcd, quot/rem aliases, and tuple destructuring. Natural truncating subtraction isn't a division. Six definitions are manageable but nested call and tuple construction may make cost hard to guess. Using proper via a call keeps structural if away from tuple fields; page says tuple builds cost. No test-run feedback yet.
