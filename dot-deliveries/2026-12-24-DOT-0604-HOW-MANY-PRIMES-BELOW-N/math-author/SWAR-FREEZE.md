SWAR theorem target from lead's exact FoldSpec604.lean:
fold z 1 N = bitCount N z for z<2^N.  Prove on list lanes:
pack h [a0,a1,...]=a0+2^h pack h tail, each lane <= h,
pair sums become width 2h without carry (2h < 2^(2h)).
The periodic low mask selects even lanes; after shift h it selects odd
lanes. Exact pair packing and sum conservation. Initial 1-bit lanes
sum to bitCount N z. At h>=N there is at most one lane.
The actual repeatMask covers a multiple of 2h at least N; because
the input lanes are exactly ceil(N/h), every occupied lane is covered.
If kernel proof of the bitwise/packing bridge doesn't close, preserve
the explicit missing theorem as a premise and give paper proof, no
sorry or admitted stand-in in delivered source.
