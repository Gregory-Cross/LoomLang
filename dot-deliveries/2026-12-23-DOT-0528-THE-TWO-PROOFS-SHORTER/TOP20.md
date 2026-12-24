# Largest source declarations (baseline 0522)

Measured bytes of declaration region from declaration keyword up to next declaration/namespace/print boundary; comments and blanks between are included. This is a text-region measure, not proof term size.

|File|Declaration|Bytes|Main source of bulk|
|---|---|---:|---|
|Pell10/BadEntry.lean|badEntry|888,133|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Turn.lean|interior|471,666|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Reject1.lean|reject1|200,180|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Reject0.lean|reject0|199,997|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Entry.lean|positiveEntry|184,063|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Turn.lean|lastTransfer|113,911|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Ladder.lean|ladder|95,581|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Finish.lean|finishPositive|63,830|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Ladder.lean|multiply|46,660|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Shelf10.lean|loopDef|24,400|literal program AST / restated subtree|
|Pell10/Ladder.lean|pairPositive|22,464|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Reject2.lean|reject2|22,398|generated local computation evidence; repeated site/env/price patterns|
|Pell10/Shelf10.lean|finishDef|11,184|literal program AST / restated subtree|
|Pell10/Shelf10.lean|mainDef|8,643|literal program AST / restated subtree|
|Shortest/FiniteGuards.lean|finiteTailComputes|7,231|local guard computation, with semantic branch composition|
|Shortest/ShortestShelf.lean|finiteBody|5,987|literal program AST / restated subtree|
|Shortest/FiniteGuards.lean|finiteTail|4,885|literal program AST / restated subtree|
|Shortest/ShortestShelf.lean|negativeBody|4,786|literal program AST / restated subtree|
|Inverse.lean|plan_back|4,580|explicit mathematical/operational reasoning|
|Shortest/OuterGuards.lean|checkForward|3,674|local guard computation, with semantic branch composition|

The ten biggest entries total most of the byte budget; reducing local proof expression repetition, not re-proving Pell number theory, gives the largest effect.
