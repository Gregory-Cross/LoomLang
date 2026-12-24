# The twelve jobs of 0599 against new rivals

SOURCE unless marked: runs on an evaluator that I built from the base with the eight patches (OCaml 4.14.1). A's programs are run from its own `jobs.py`; its prices came out as it reports them. All 255 runs gave the right answer. Every number, also record lines, megabytes, seconds and construction, at 8, 16 and 32: `results/twelve.md`. Seconds were taken with up to two runs beside, all are below 0.6.

My programs were written and pushed (commit ad748b8) before I opened A's. The converters, which make one shape of the input from another, were completed afterwards.

## Which ratios stand (n = 32, work)

"Same input": a rival that gets what A's new program gets. "+ n" is the price of making the other shape.

| Job | A says | Rival for edition 3, same input | In another shape | Verdict |
|---|---|---|---|---|
| gcd | 3,577 → 331, −91 % | 620 | 34, chains (+ 2,169) | **shrinks**: −47 %. My program for edition 4 pays 142, so −77 % is possible |
| powmod | 16,898 → 1,949, −88 % | 9,435 | 1,695, chains (+ 2,084) | **shrinks**: 3,779 with the chains made, so −48 %; as good as nothing if chains come in |
| sqrt | 6,584 → 5,396, −18 % | 2,737 | 741, chain (+ 2,192) | **turns round** for A's program. Mine for edition 4 pays 959, −65 % |
| digits10 | 86,081 → 706, −99 % | 2,695 | 246, chain (+ 2,909) | **shrinks**: −74 %. Turns round if the chain comes in |
| ones | 3,952 → 6,485 | 1,948, tuple | 227, chain | A claims no gain, and is right |
| parity | 4,132 → 1,875, −55 % | none better than 12,376, chain made from the number | 1,789, tuple; 68, chain | **turns round** from the tuple that A's old program gets; stands for a packed row |
| testset | 10,381 → 444, −96 % | 9,728 | 65, tree | **stands** for a packed row, in and out. From the tuple: 7,470 with packing against 7,673, nothing |
| membership | 2,024 → 137, −93 % | – | 18, tuple of 0 and 1; 902, linked list | **turns round** |
| reverse, max | equal | equal | – | right; both can be cheaper in both editions (1,928 and 2,899; as linked lists 634 and 1,637) |
| dot | 14,523 → 7,025, −52 % | 10,947 | 5,037, second list as chains | **shrinks**: −36 %; mine for edition 4 pays 5,759, −47 % |
| lex | 3,828 → 178, −95 % | 178: A's new program itself | 106, chains | **no gain of edition 4**: the program uses only `compare` and runs on edition 3 at the same price |

So of nine gains one stands as it is, four shrink, and four are gone (sqrt, parity from a tuple, membership, lex). The largest, 99 %, was mostly the slowness of subtracting ten a few hundred times.

**A stroke of luck in the data.** At these sizes n is a power of 2, which makes gcd and roots easy. On five random numbers each (`results/wide.txt`), work:

| Digits | gcd, E3 | gcd, E3 chains | gcd, E4 | root, E3 | root, E3 chain | root, E4 | decimal, E3 | decimal, E3 chain | decimal, E4 |
|---|---|---|---|---|---|---|---|---|---|
| 16 | 6,050 | 1,160 | 1,767 | 4,890 | 1,420 | 1,635 | 3,765 | 342 | 850 |
| 32 | 16,610 | 4,389 | 5,640 | 14,083 | 3,740 | 5,436 | 11,525 | 1,068 | 2,619 |
| 64 | 60,489 | 17,261 | 15,801 | 46,624 | 10,806 | 20,925 | 37,088 | 3,657 | 8,687 |

Number in, number out: edition 4 pays 2 to 4 times less. Chains in: edition 3 pays about the same or less. In the record edition 4 leads everywhere: gcd at 64 has 474 lines against 2,563 and 18,286.

## A's rules

| Rule | As it stands |
|---|---|
| 1 `divmod` once instead of subtracting often | **true**. The other way out, for edition 3, is to subtract doubled divisors; it isn't mentioned |
| 2 halve the exponent, square | **true**; its example compares 16,898, which nobody has to pay |
| 3 a tiny root: subtract odd numbers before a binary search | **false as advice**. Two digits at a time beats both at every size (n = 4: 278 against A's 599 and 1,632) |
| 4 count ones on a tuple, not by shifts | **true, but** a state machine on a chain pays a tenth |
| 5 a small known set: index it directly | **true**, and not only for small sets |
| 6 a packed row: shift, mask, fold | **true** as it says, for a row that is packed already |
| 7 equal lengths, highest digit first: compare the numbers | **true, but** no rule of edition 4 |
| 8 leave reversal and maximum alone | **true**; "native multiplication cuts the bill roughly half" is 36 to 47 % against a better rival |

A's closing sentence, that making another shape must be charged, is right. Its page sets a tuple beside a packed row in two of four lines without that charge. The mended page is `page-a/PAGE.md`; the shapes and rivals stand in its table.

## Tests

60 entries on 60 random inputs each, none wrong (`results/rivals-random.txt`). One or two changed sites planted in most of them: 63 of 65 noticed, on 12 inputs each for the jobs. The two silent ones sit in rare places (`results/planted.txt`). Programs without a site of the kinds I change have no plant.
