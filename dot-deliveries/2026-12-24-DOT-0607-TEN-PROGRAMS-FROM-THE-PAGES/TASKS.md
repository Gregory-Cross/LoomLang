# Frozen ten new visitor tasks
Each task takes a single Loom value (tuple of naturals where shown; nesting is literal logical tuple shape). Implement the general task, not a constant answer to an example. Write one initial program per task before running it; derive your own expected outputs for all test inputs. Run the first input, fix only genuine mistakes, then run the other specified inputs using the identical program with input pool/admission changes only. Preserve all attempts and diagnostics. Use adequate grant; a resource cut is not an answer.

| Task | General program | Inputs (run in this order) |
|---|---|---|
| T01 | Return the larger of the two values in an input pair (not comparison with a fixed constant). | [7,11], [13,4] |
| T02 | Given [a,b], return 3a+2b. Use the E4 multiplication primitive. | [4,7], [0,9] |
| T03 | Given [a,b], return ceil(a/b) for b>0; for b=0 return 0. No negative values or fractions. | [17,5], [7,0] |
| T04 | Given [x,k], return the three-bit field starting at bit k of x (bit0 least significant; missing high bits zero). Use E4 shifts/bitwise. | [90,2], [1,5] |
| T05 | Checked predecessor: for x=0 return option.0(empty tuple), else option.1(x−1). | 0, 9 |
| T06 | Count odd entries of an arbitrary-length tuple of naturals, including empty. | [0,1,2,3,8,9], [] |
| T07 | Count ones in the binary expansion of a natural (zero contains no ones). | 45, 0 |
| T08 | Greatest common divisor of a,b, using remainder/divmod until the second value is zero; gcd(0,0)=0. | [48,18], [0,0] |
| T09 | Is an input tuple of naturals a palindrome? Return natural1 yes,0 no; empty is yes. | [1,2,3,2,1], [1,2] |
| T10 | Check a quotient/remainder certificate [a,b,q,r]: return natural1 iff b>0 and a=b*q+r and r<b, else0. This checks, does not find, the quotient. | [17,5,3,2], [17,5,2,7] |
