# Frozen ordinary mathematics jobs (before writing or reading the tool)

The question set is deliberately independent of the shelf. These are single inputs, not universal correctness claims. Forecast public mathematical answers below. Any returned no-value, failure, pre-entry, resource stop or wrong answer remains a distinct outcome.

| ID | Question and input | Expected answer |
|---|---|---|
|01|Cap a number at 10; input 17.|10|
|02|Absolute difference of two natural numbers, input tuple <3,11>.|8|
|03|Return rectangle perimeter and area in that order, sides <7,4>.|<22,28>|
|04|Quotient and remainder of 137 divided by 12, <137,12>.|<11,5>|
|05|Count set binary digits, input 45 (101101).|4|
|06|Maximum of a nonempty tuple, input <3,8,2,9,7>.|9|
|07|Count values strictly between 3 and 8 in tuple <0,3,4,7,8,5,11>.|3|
|08|First number divisible by 3 in ordered tuple <8,10,12,15>; return option.1(value) or option.0 if none; do not return an index.|option.1(12)|
|09|Classify natural as zero (parity.0), positive even (parity.1), positive odd (parity.2); input18.|parity.1(⟨⟩)|
|10|Take a nonempty first optional value or default 10, then add one, using a rule definition; the optional value is generated as present iff input n>0; input8.|9|
|11|Dot product of equal-length tuples, input <<2,4,6>,<3,5,7>>.|68|
|12|Reduce natural fraction a/b to lowest terms, return option.0 if denominator zero, otherwise option.1 of tuple reduced numerator, reduced denominator, truth.1 if proper fraction else truth.0; input <18,24>. Use six meaningful definitions (main,remainder,quotient,gcd,proper,reduce).|option.1(<3,4,truth.1(⟨⟩)>)|

All questions written on the basis of the page WRITE-TEXT.md only; no tool read/test yet. Expected mathematical values by hand. Use generous finite work/construction grants within ordinary small jobs (predefined 10000/1000 or 50000/5000 for longer loops). The page says E4 line for bit and division operations. No hidden source/test answers.
