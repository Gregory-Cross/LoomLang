# Which programs come onto the shelf

PROPOSED, and written before anything was joined. Facts are SOURCE, from the reports and tables of the inputs, unless marked.

**Four new programs and one second form. Not six.** The question for each: what does a visitor see here that no other program of the shelf shows?

| Folder | From | What only this one shows |
|---|---|---|
| `16-proth-prime` | proth-and-parity (0595) | A claim about a number of 50 or 100 digits, shown by one power. The certificate is one number, and why it is enough fits into one paragraph. It is also the only program of the shelf whose price is a proved formula for every input |
| `17-binary-equations` | program and proofs of proth-and-parity (0596, 0609), readable input and the rival of good-for | A certificate that there is **no** solution. Two kinds of yes that say opposite things, and a no that says nothing |
| `18-sorting-network` | honest-rivals (0600) | A statement about all inputs, answered without a certificate. Its no is proved too: it hands over an input that comes out wrong |
| `19-primes-below` | count-flow-shelf (18 there) | An answer computed, not checked: the sieve that everybody learned at school |
| `10-pell-least-solution/edition-4` | count-flow-shelf | No new entry in the table: the same question on the same page, once for each edition |

**Numbers.** 16, 17 and 18 were each given to more than one program. 16, 17 and 18 stay with the branch whose proofs name them, and the sieve, which came last, becomes 19.

## What stays out, and why

- **`16-large-prime` (good-for).** One of two primes is enough. It is program 08 with the operations of edition 4, so a visitor sees the same certificate once more. Proth's is shorter to explain, has a proved price, and costs a quarter on the same prime of 100 digits. What is lost: it takes any prime whose n − 1 can be factored, Proth's only n = k·2^e + 1. Program 08 still shows the general way, and its form for edition 4 stays proved in `reference/lean/E4-shelf`.
- **`17-rows-as-numbers` (good-for).** The same question as binary-equations, and all but two of its eight definitions are the same (compared by `same.py`): it takes the digits of a row one by one where the other folds. The shorter one has the proofs. Its two good ideas come along: equations written `110=1`, which refuse a wrong number of unknowns, and the program for edition 3 beside it.
- **The matching (0605).** It doesn't earn a place.
  - *What it shows is there already.* "No larger one exists, and here are a few numbers from which that follows" is program 09 with another picture, and 17 has rows as numbers.
  - *What it gains depends on the graph.* On the full graph with 64 + 64 points it pays 153,381 work where the reader's program for edition 3 pays 315,676; on the sparse one with 128 + 128 points 335,239 against 57,467. Up to 8 + 8 points, which is what a person can check by eye, edition 3 is cheaper in every run of its table. The page would have to explain when to use it, not what it does.
  - *Its allowance is argued by hand only.*
  - It would come back if somebody wants a page on "the best form of the data depends on the data". So 0605 isn't read here, and stays unread.
- **The largest flow (count-flow-shelf B).** Its own reader says no: edition 3 does it for half.
- **New forms of 03 and 12.** Same reader: 03 is about a definition that calls itself, and the new one doesn't. 12 has no proof on edition 4.

## What a visitor could rightly object

INFERENCE. Three of the five entries pay **more** work than a program for edition 3 (17 for "no solution", 18, 19). They are on the shelf for the question and for the shorter record, and each page has to say so beside the prices.
