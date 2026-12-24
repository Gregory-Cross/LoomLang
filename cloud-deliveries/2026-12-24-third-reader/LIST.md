# The one list

Made from `plan.json` by a script; `apply.py` reads the same file. PROPOSED; nothing is installed.

It begins on main at `9100b7f1` with the eight patches of last-lines-four, `e3/01` to `e3/05` of proofs-joined and the freeze of edition 4. *Tree*: `git rev-parse HEAD^{tree}` after the patch, on the stand-in for the freeze, with a yes to all. After the real freeze the trees are others; `apply.py` then compares file by file.

## The series: no question of the owner's

| | Patch | SHA-256 | Needs | Tree after it | Who has seen it |
|---:|---|---|---|---|---|
| 1 | `series/01-guard-of-the-proofs` | `a0428dfb5a0807e77e4036d39a7d30aeb7224b6dd09050e4d68a8cc02e91faae` | the base | `a028a4a3016987a3b8314c635425795c05656cb7` | read before (after-the-freeze, last-reader) |
| 2 | `series/02-proofs-08-10-13` | `0c674dd01c9748ae339de426a0e407fe5c6c7de70535654b46a78b2ee0879adb` | the one before | `0ab8601f34ee0da02512dc3819b0ef3ab9b08d70` | read before (after-the-freeze, last-reader) |
| 3 | `series/03-proofs-16` | `4f87fd68cf3e8a7ac7481d666e2bcda91685d2dec6ce29502d5f60b3db120267` | the one before | `50968a7d751efc04f3532b9fea7e83de2d72d5ee` | read before (after-the-freeze, last-reader) |
| 4 | `series/04-proofs-17` | `b04c8e4c034392425555866bf1af9f80b03e54cb1e67dd2f4abd8ae5b3220de4` | the one before | `8760c73bb85bfe1bc20557c971c8730a1f157fb6` | read before (after-the-freeze, last-reader) |
| 5 | `series/05-proofs-18` | `8848178706fd972e287305778753247697249b37f3e7016ab47c2f77c6dd546f` | the one before | `dea96be9ff47bbfa7e1058f1b631731b4c423d13` | read before (after-the-freeze, last-reader) |
| 6 | `series/06-proofs-19` | `5e7879d25e5e5184673ad5c8fc9aa87f7db5f5b617735f099bb088c79b9c2ca8` | the one before | `2b77d6c11c6e20f82799b05109a7edbb6a90d4d9` | read before (after-the-freeze, last-reader) |
| 7 | `series/07-check-of-edition-4` | `b1877fe2ffd8080b1dc4869e2995d4394cafa16094d31f88ae7aa70eed9eb4f8` | the one before | `d7090c7f15ee87da9ad3a98fa4c6b073b1f70f2d` | read before (after-the-freeze, last-reader) |
| 8 | `series/08-second-writer` | `40edec29c847d8dfa33dd55dd18dbac08396e7de1bb2afba50af5a697f9d1b92` | the one before | `c7414f78f3fb9961fe9fe6fdc90a878d4b27dd20` | read before (after-the-freeze, last-reader) |
| 9 | `series/09-kept-starts` | `ff1f9f046727ad6cde1a483a6be734df0a382cbceb90c4b03b61d942fff192af` | the one before | `632b95317487f0457d0613c39f4ed5032987f9ca` | read before (after-the-freeze, last-reader) |
| 10 | `series/10-compile-on-linux` | `b7930e466f313140e652be9fca63f83f3add5c8c9bc63be8f5068b23fc0009a2` | the one before | `570a91e4186b0886aac0d18127168254621c60f0` | read before (after-the-freeze, last-reader) |
| 11 | `series/11-check-of-the-pages` | `f845163c16c4e7b8bbd0a0f74ef823e270c820767083ba8dce94ab0d79dca010` | the one before | `7abf5fd2c76804e09ac0d6e6bd58e409ef22fc7e` | read before (after-the-freeze, last-reader) |
| 12 | `series/12-proofs-01-to-05` | `c949732599a2d215d15eaba832de079fc8a4a829ac7a90236ee08da53f6c24cb` | the one before | `3161f764f8818048fc6dd71e53abf36efb638a51` | read before (after-the-freeze, last-reader) |
| 13 | `series/13-axioms-from-outside` | `807006f0e1a45ce528dcd4c513edc07ad9a990eabf6bbcfc6ed8d7430d57f850` | 12 | `4403fb41b4dee12a5ec8bc5336044bb40e3d7ba2` | last-reader wrote it, read here |
| 14 | `series/14-proof-20` | `a76016307b38b8981ef2b02f63be5ff0a7097702e145041863af43939322ad09` | 07 | `b1d7f9bb67d242a2c1e2251de041acc22101e7dc` | last-reader wrote it, read here |
| 15 | `series/15-lists-of-theorems` | `3110e1be76d16bff4fffeac5a74d677a4fcf940655d43350535ae79a1d7a6f75` | 12, 14 | `ed637a3a23f8b057cbad13f40e35f9b30956607f` | last-reader wrote it, read here |
| 16 | `series/16-checks-that-missed` | `75aee61386e9fd1db29e892094527a6cb82dc34b96224ba6466971ed0d4b1a33` | 08, 10, 11 | `c051b056c685932c657537673f4aa2e89248b517` | last-reader wrote it, read here |
| 17 | `series/17-one-name-in-two-files` | `be10e5c98d2210d9c8b66c87ceccfea14ca0f6f43710d632da55f693928deab5` | 13 | `c4070cc15a4db606411ab1fe6ccc7121eda4c15a` | written by the reader of 13 and 16, read here |
| 18 | `series/18-links-to-headings` | `6d273db3ee6adb6f5747bd67a9e315b5c266a5566af860103b6bee73697e0dcb` | 16 | `06a0a600433cb6012a1cb6308372757d12059b28` | written by the reader of 13 and 16, read here |
| 19 | `series/19-proofs-21-22` | `fb2e71944004fb3579aaeb3d4b63bc7853301fdc132108c17c912f3790227c2a` | 15 | `e860f6f8b5bb3d30924e75977368acc6d72754ad` | read here; the fitting by a second reader |
| 20 | `series/20-enters` | `cbda59436e9ddb587964b3ec9b3309febe3e166affca896f2f82872349c20ffd` | 12, 19 | `aebd87d172fc92d04fed9c63bac1c217f24f7a55` | read here; the fitting by a second reader |

## The owner's questions

| Letter | Question | Needs | Letter until now |
|---|---|---|---|
| **a** | May the pages say that there are two editions? Only on the day of the freeze, not before | – | a |
| **b** | May five more programs go on the shelf (16 to 20)? | – | b |
| **c** | May the shelf be ordered by what a visitor wants to see? | b | c |
| **d** | May there be a page to check one's own shortest walk? | – | d |
| **e** | May the page on writing give two comparisons to copy? | – | e |
| **f** | May a page say what edition 4 is good for? | b | f |
| **g** | May visitors be told how to compile on Linux, as a trial? | – | g |
| **h** | May a visitor's run cost a hundred times more? | b | h |
| **i** | May a page explain what "proved" means? | – | i |
| **j** | May the pages of the programs lead to their theorems? | – | j |
| **k** | May program 21 go on the shelf: how many colours a map needs? | b | j |
| **l** | May program 22 go on the shelf: do two circuits always say the same? | b | k |
| **m** | May visitors be told how to repeat the run on 42 points? | b | l |
| **n** | May the page in the browser run edition 4 too? | a | none, INSTALL step 2 |
| **o** | May the pages advise to begin with edition 4? | a, n | --begin-with-4 |

## The patches that hang on them, in this order

*With* and *without*: the letters that must be there, or must not. The script chooses by itself.

| | Patch | SHA-256 | With | Without | Tree after it | Who has seen it |
|---:|---|---|---|---|---|---|
| 21 | `owner/a-two-editions` | `e59fac66d7a862c62330386bbe481a89daf4f2d1291feef3da8aaf8e40fe4815` | a | – | `801b4dad77658b7cf6198fe7c0094d4cfaf1a32e` | read before; last-reader's words read here |
| 22 | `owner/b-five-programs` | `dc36b401e12487ca8a9c86758d590068befc49fd016887141c3c903c231f9413` | b | – | `1674d2f28b442d535384f275429b6023f198a54b` | read before; one mend by a reader, read here |
| 23 | `owner/c-shelf-by-interest` | `1e81a74575231e2c6043a9eebe95f83e99a04930a939bf02a60d4d29e40b099b` | c | – | `f6539ec7bf00c7a1c81b68dc8744149173c50980` | read before; last-reader's words read here |
| 24 | `owner/d-your-own-solution` | `7027fbf0fb24302b0421c63f17507a5f3837cf19215712493a3b205cdff1ba71` | d | – | `af7baa7c50e8f013b3a1f1680732e5baa1caf0d0` | read before; last-reader's words read here |
| 25 | `owner/e-two-comparisons` | `58984299f706fd401ab17977c9992bad52de2cef0da3f3c62406cf2f6eea7213` | e | – | `3c9763978ea4d29f931984b04116271432e44742` | read before; last-reader's words read here |
| 26 | `owner/f-what-edition-4-is-for` | `e7463aefa6e21a82ddd2c1d1b73cf84bcfa374dc0222aae123d00b1d447f70b1` | f | – | `1d343f5fc84cda574fca6f74aa45494bf8b38cff` | read before; last-reader's words read here |
| 27 | `owner/g-compiling-for-visitors` | `9e2fb91213a308202749c54a4a2ceed34a7c35560b8c2af6bf03fde044907673` | g | – | `5c1123b57b06ce02928d92095c3740ae26dbddd6` | read before; last-reader's words read here |
| 28 | `owner/h-larger-grants` | `a707d21915207064cfb35f1d6d3a9e9cd9edf5492999cefd521a804031eb4724` | h | – | `13309b6194e99c35f581adcb15acbfe1c2331910` | read before; last-reader's words read here |
| 29 | `owner/i-what-a-proof-is` | `e56fcae76119e57b769784ea94dbb55449219b1a8b194f8db11c7cacff9515b6` | i | – | `3d3689a821ff9963b462f495bf9bc9eea614f843` | read before; last-reader's words read here |
| 30 | `owner/i-2-proved-page` | `c7407f42a5ecf231366dbb5ab94d35741b26695a11b83b6095bcb3398984c0a4` | i | – | `a969862da2e685a4793babc789d731e2e3c86ce6` | read here; the fitting by a second reader |
| 31 | `owner/j-way-to-the-proofs` | `93ce877a51793f440e839e1c1147424716f8308496b3b77b85ab139e836956ab` | j | – | `a71ccada104cb7fd6ac6cc1eada363e86331363e` | read before; one mend by a reader, read here |
| 32 | `owner/n-1-page-engine-delivered` | `ff6e41489acb7c90b705a856928cfce016ee2a475c38e6fe4910deb7bd34ce05` | n | – | `f7dd35e0e74beb43d376fa954a2f634bf8395b59` | read before (second-lines) |
| 33 | `owner/n-2-page-delivered` | `da6c9fa82af8e18ff7a28054cd6a9e320581b5922e60b75c6d67b709945f3079` | n | – | `aa1037e9171d684129a9130b8b70ffe3a2b1ee9e` | read before (second-lines) |
| 34 | `owner/n-3-page-engine` | `503e6e26f93c09353bc2c34039ffd6d057d503e77b082663183d33a7a36582e3` | n | – | `581f471f772c817aa928ad732685d7c3986aec91` | read before (second-lines) |
| 35 | `owner/n-4-page-words` | `5cf0891d243e1f5bdc6b65d09efb650784f2627da0084db8becf23da39f06042` | n | – | `76798d743737f372a5f9aa416283a20879f7cffa` | read before (second-lines) |
| 36 | `owner/n-5-page-tests` | `fedd195326fda420098b821ec8966e885e4317ff0f6d8d63b166a3c13b1a393d` | n | – | `efc487fc6483fbdce354f0e3f3c76938b8d0f543` | read before (second-lines) |
| 37 | `owner/n-6-page-mends` | `3ba9c67703bb05d76a52fe8c172aaea83a7098f0be4e8b73dda34c56a98d8a4a` | n | – | `1cc8bb7c57c66bf111a3cca5dac004b4179defd2` | read here |
| 38 | `owner/n-7-browser-runs-both` | `a7b92ce18be2acffbbf0671c173b0e41ef7d7bc133f4a5934ae744a4163e6786` | g, n | – | `3392825a16bb6e696673b1a0cd22d518fa573810` | read here; the fitting by a second reader |
| 39 | `owner/n-7-browser-runs-both.without-g` | `d12c68a4506dc1a656ccd56d4acdf149618684f453479d07e49608226c43c03e` | n | g | not used when all are yes | read here; the fitting by a second reader |
| 40 | `owner/n-8-browser-runs-both-shelf` | `d82ed2da657ca47be808482f9975d251e8431fca4a7ab10b36faedb569b55779` | b, n | – | `d8ba98c7330716756a0dbe013099b40bebdb20e0` | read here |
| 41 | `owner/n-9-limits-tested` | `f8111291f617b57ebb8a71625a9cb9bfdb9703eff5c295f0f41c32acda4edb9c` | n | – | `35211b31633bee35cebc64da90d7bd2ac6cf9f33` | written by the reader of n-6, read here |
| 42 | `owner/nf-edition-4-in-the-browser` | `7349af4f13c037e11e6f2f4809c01f7dcd38e3985d6034bc702223c4a8549016` | f, n | – | `d46bbc16e2c9b8928929d611ab48185840f09ab7` | written by the reader of n-6, read here |
| 43 | `owner/o-begin-with-4` | `bd55400348e5be20aae46a61a996c6b49a832d16641ebe9865eab41596e0bd39` | o | – | `ef0575e2060a88ef9d5d31b215796de8c8792764` | read here |
| 44 | `owner/k-1-colours` | `7ce421f596cc8a312aa324ee0270e1029cd5ed53b55ad2c28dbc149fca5d08c5` | k | – | `ad2c35a8a2194bf82534b065e2a6ec920ac90e62` | read here; the fitting by a second reader |
| 45 | `owner/l-1-circuits` | `9ecdf1928575c568abca72cb8dbd53eddbc81c1587cf7c2c670ff0a2cb1e2d72` | l | – | `2f52e6f796134b8d10b814d66202a393ae1e2342` | read here; the fitting by a second reader |
| 46 | `owner/kl-2-rows.k` | `63672561941e3e026e210a0fd551444d0f9d4e50a553c8f8f5da223f60400e5e` | k | l | not used when all are yes | read here; the fitting by a second reader |
| 47 | `owner/kl-3-page.k.with-c` | `30a581d2af71ccee85f9aeab2425d1837150987027900d59eacf1cf4875eb88f` | k, c | l | not used when all are yes | read here; the fitting by a second reader |
| 48 | `owner/kl-3-page.k.without-c` | `f84c6dff06b095a42e42b57a81bd2f0c2da5c2ab1384e30f213090911ee29c12` | k | l, c | not used when all are yes | read here; the fitting by a second reader |
| 49 | `owner/kl-4-browser.k.without-n` | `ff928a56111dbce32f15bbe77f2975401dc4728f7a603c435fd2f92cb8f4ea5f` | k | l, n | not used when all are yes | read here; the fitting by a second reader |
| 50 | `owner/kl-2-rows.l` | `289edf828f84ac339237f25c70a30e3124f25f226054cbe785dda36f74c9d084` | l | k | not used when all are yes | read here; the fitting by a second reader |
| 51 | `owner/kl-3-page.l.with-c` | `580c792fe43cd116555bb56c35d70ba9a6775ef7152b7fdac805e80659f7f167` | l, c | k | not used when all are yes | read here; the fitting by a second reader |
| 52 | `owner/kl-3-page.l.without-c` | `e3783e1ad761f2fea32becc97b8d8653e637399c9aae14f91e273237b8c9dd9c` | l | k, c | not used when all are yes | read here; the fitting by a second reader |
| 53 | `owner/kl-4-browser.l.without-n` | `a21403cbb53fb9be383bf72448c71b5b82ca80985e3d621101d2e69ddf841e3a` | l | k, n | not used when all are yes | read here; the fitting by a second reader |
| 54 | `owner/kl-2-rows.kl` | `5f0095945570c5ece9482a782a89c90cc2145c0ae47ea83de2530eeb0a97b360` | k, l | – | `de6ac166d50f4c45c6e659d664641a4a2c5615a1` | read here; the fitting by a second reader |
| 55 | `owner/kl-3-page.kl.with-c` | `5f1042373f52ca8142eeb03e6bba4aaafb562deae2a557caaa0f568feb1568f5` | k, l, c | – | `55b6a421834e91a79dee410116e4e5d159592fb9` | read here; the fitting by a second reader |
| 56 | `owner/kl-3-page.kl.without-c` | `36c834a613f322a8f3c27f1451ce3efc66e9444f871d2b7de996a2d03ba93c27` | k, l | c | not used when all are yes | read here; the fitting by a second reader |
| 57 | `owner/kl-4-browser.kl.without-n` | `e2baebab5dd47f7062ddca1f521828ec8f429dfe08277b39f532c0271734ad5e` | k, l | n | not used when all are yes | read here; the fitting by a second reader |
| 58 | `owner/m-repeat-42-points` | `12502f766e4b32f326d80e71b730ded0b0d6e934c81ae607a6ee96a65a58c78d` | m | – | `f978fc01dc946b303a99acef1c4c4e1ddb9e7c4f` | read here; the fitting by a second reader |

All 8320 choices that the needs allow were applied; `plan.json` holds what the pages must be after each.
