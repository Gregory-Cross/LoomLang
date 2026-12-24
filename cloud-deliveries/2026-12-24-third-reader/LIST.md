# The one list

Made from `plan.json` by a script; `apply.py` reads the same file. PROPOSED; nothing is installed.

It begins on main at `8ba9ad83` with the 25 patches that after-the-freeze names and the freeze of edition 4. *Tree*: `git rev-parse HEAD^{tree}` after the patch, on the stand-in for the freeze, with a yes to all. After the real freeze the trees are others; `apply.py` then compares file by file.

## The series: no question of the owner's

| | Patch | SHA-256 | Needs | Tree after it | Who has seen it |
|---:|---|---|---|---|---|
| 1 | `series/01-guard-of-the-proofs` | `a0428dfb5a0807e77e4036d39a7d30aeb7224b6dd09050e4d68a8cc02e91faae` | the base | `e96ae17500e162bc9b8599a40016c5bb5fe0c5ca` | read before (after-the-freeze, last-reader) |
| 2 | `series/02-proofs-08-10-13` | `0c674dd01c9748ae339de426a0e407fe5c6c7de70535654b46a78b2ee0879adb` | the one before | `6a0ac68f4ba39810898aab767db1518aee1ac4d3` | read before (after-the-freeze, last-reader) |
| 3 | `series/03-proofs-16` | `4f87fd68cf3e8a7ac7481d666e2bcda91685d2dec6ce29502d5f60b3db120267` | the one before | `707cf1163bdd7bc9651e0bfe3cfe7b9437d8fd77` | read before (after-the-freeze, last-reader) |
| 4 | `series/04-proofs-17` | `b04c8e4c034392425555866bf1af9f80b03e54cb1e67dd2f4abd8ae5b3220de4` | the one before | `0d9ac20b03dbb3c13b647d58864120321610c93a` | read before (after-the-freeze, last-reader) |
| 5 | `series/05-proofs-18` | `8848178706fd972e287305778753247697249b37f3e7016ab47c2f77c6dd546f` | the one before | `319e8d79f4344f5305d251096e7619bcd3d4fe6d` | read before (after-the-freeze, last-reader) |
| 6 | `series/06-proofs-19` | `5e7879d25e5e5184673ad5c8fc9aa87f7db5f5b617735f099bb088c79b9c2ca8` | the one before | `df51a8dab1d49553262a8c36c64dad409bf5e4c6` | read before (after-the-freeze, last-reader) |
| 7 | `series/07-check-of-edition-4` | `b1877fe2ffd8080b1dc4869e2995d4394cafa16094d31f88ae7aa70eed9eb4f8` | the one before | `b8929248f22c9622c44794a5249bb5d687bfb413` | read before (after-the-freeze, last-reader) |
| 8 | `series/08-second-writer` | `40edec29c847d8dfa33dd55dd18dbac08396e7de1bb2afba50af5a697f9d1b92` | the one before | `1cafa58aa199227c146ed2713c6b45a4b3f28a69` | read before (after-the-freeze, last-reader) |
| 9 | `series/09-kept-starts` | `ff1f9f046727ad6cde1a483a6be734df0a382cbceb90c4b03b61d942fff192af` | the one before | `8b81905a2b936884aba32e3170947968133bef45` | read before (after-the-freeze, last-reader) |
| 10 | `series/10-compile-on-linux` | `b7930e466f313140e652be9fca63f83f3add5c8c9bc63be8f5068b23fc0009a2` | the one before | `15031703a52480329e74d3da4556212efca51558` | read before (after-the-freeze, last-reader) |
| 11 | `series/11-check-of-the-pages` | `f845163c16c4e7b8bbd0a0f74ef823e270c820767083ba8dce94ab0d79dca010` | the one before | `747a924f0ee7ac0eef13efc7831bc630812231ff` | read before (after-the-freeze, last-reader) |
| 12 | `series/12-proofs-01-to-05` | `c949732599a2d215d15eaba832de079fc8a4a829ac7a90236ee08da53f6c24cb` | the one before | `5f4968931be1862026bf76c4da5d86c092803488` | read before (after-the-freeze, last-reader) |
| 13 | `series/13-axioms-from-outside` | `807006f0e1a45ce528dcd4c513edc07ad9a990eabf6bbcfc6ed8d7430d57f850` | 12 | `7739edcc21fa9c358cd90d1b959ebad9564e90bf` | last-reader wrote it, read here |
| 14 | `series/14-proof-20` | `a76016307b38b8981ef2b02f63be5ff0a7097702e145041863af43939322ad09` | 07 | `400ca22c8f12618925ebaaa45d498dfc6f647fd4` | last-reader wrote it, read here |
| 15 | `series/15-lists-of-theorems` | `3110e1be76d16bff4fffeac5a74d677a4fcf940655d43350535ae79a1d7a6f75` | 12, 14 | `3701ac8ef89e298b1b866f31569f35d9c1895379` | last-reader wrote it, read here |
| 16 | `series/16-checks-that-missed` | `75aee61386e9fd1db29e892094527a6cb82dc34b96224ba6466971ed0d4b1a33` | 08, 10, 11 | `c7cf64e937569ecddf6f2bc1b72e967d85b9947a` | last-reader wrote it, read here |
| 17 | `series/17-proofs-21-22` | `6575701f7185aaa1fb89c7a0944e78223f8cbabbfb9ebb284bd484589d99a326` | 15 | `6c52d8920f50a520b7d47ede26d438d1f05f507c` | read here; the fitting by a second reader |
| 18 | `series/18-enters` | `eaa169a6589ef4c763ac7aba57328f4f4fdf39b974e96f35035f8cb7df0ceafe` | 12, 17 | `4f993ecbee5966c4a313225dba7df182bbb6b220` | read here; the fitting by a second reader |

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
| 19 | `owner/a-two-editions` | `9fad41143de1e6d5f7bbe5e1b493b5c8383371b8345998b77733e71b487389d5` | a | – | `a68888783ddd52b2ad7515bcbcad09735c22f866` | read before; last-reader's words read here |
| 20 | `owner/b-five-programs` | `0fdac321cb0c5d2a961988388c3a03f9834c133414812fdaab306bfd52d76b41` | b | – | `5868d9f2ec6d4a1bb1cc6e9019de694d3ec50d36` | read before; last-reader's words read here |
| 21 | `owner/c-shelf-by-interest` | `1e81a74575231e2c6043a9eebe95f83e99a04930a939bf02a60d4d29e40b099b` | c | – | `bb48e9b2def8d355e3d926daeaba96dec4162d5c` | read before; last-reader's words read here |
| 22 | `owner/d-your-own-solution` | `7027fbf0fb24302b0421c63f17507a5f3837cf19215712493a3b205cdff1ba71` | d | – | `b3280e369e4fa60f832a378d59a240c79b8df6e7` | read before; last-reader's words read here |
| 23 | `owner/e-two-comparisons` | `58984299f706fd401ab17977c9992bad52de2cef0da3f3c62406cf2f6eea7213` | e | – | `84f568b3fb6f49f455c76268128742743ba7712b` | read before; last-reader's words read here |
| 24 | `owner/f-what-edition-4-is-for` | `e7463aefa6e21a82ddd2c1d1b73cf84bcfa374dc0222aae123d00b1d447f70b1` | f | – | `e6bf60c00c13abfeee02c2c857f34e1cfb1ff2a0` | read before; last-reader's words read here |
| 25 | `owner/g-compiling-for-visitors` | `9e2fb91213a308202749c54a4a2ceed34a7c35560b8c2af6bf03fde044907673` | g | – | `f35c7d5a3343f8b9f6ec42e207544d1cba43599d` | read before; last-reader's words read here |
| 26 | `owner/h-larger-grants` | `a707d21915207064cfb35f1d6d3a9e9cd9edf5492999cefd521a804031eb4724` | h | – | `623b57ee03a9d702ffa7c7e70cb2e40acba25857` | read before; last-reader's words read here |
| 27 | `owner/i-what-a-proof-is` | `e56fcae76119e57b769784ea94dbb55449219b1a8b194f8db11c7cacff9515b6` | i | – | `ca1ed5a8903215053e21cfbfcdf9612d25fc2ded` | read before; last-reader's words read here |
| 28 | `owner/i-2-proved-page` | `a64bed046547dc987247c1f0032fc8ade9c47fb87c7b42ab31b07bbe972eb050` | i | – | `2d142291a083c8f4c77c07e6620f3413fd477968` | read here; the fitting by a second reader |
| 29 | `owner/j-way-to-the-proofs` | `b2c15103db3228e78c818c212e5351e15be89fdcf69ecb9c36c1a153c8c77bac` | j | – | `ab3410b591794397c411db60f39237d391aa3b75` | read before; last-reader's words read here |
| 30 | `owner/n-1-page-engine-delivered` | `ff6e41489acb7c90b705a856928cfce016ee2a475c38e6fe4910deb7bd34ce05` | n | – | `e90be07137dd16dc8b5e9471335f72046ed72165` | read before (second-lines) |
| 31 | `owner/n-2-page-delivered` | `da6c9fa82af8e18ff7a28054cd6a9e320581b5922e60b75c6d67b709945f3079` | n | – | `50efa5b6fc47602b82514c09f09fbcf469233d22` | read before (second-lines) |
| 32 | `owner/n-3-page-engine` | `503e6e26f93c09353bc2c34039ffd6d057d503e77b082663183d33a7a36582e3` | n | – | `891bcf0121dfdc9384f2821d1dfa520ed5a04e39` | read before (second-lines) |
| 33 | `owner/n-4-page-words` | `5cf0891d243e1f5bdc6b65d09efb650784f2627da0084db8becf23da39f06042` | n | – | `91a969f3ba102850469605c2d02b38eddeded311` | read before (second-lines) |
| 34 | `owner/n-5-page-tests` | `fedd195326fda420098b821ec8966e885e4317ff0f6d8d63b166a3c13b1a393d` | n | – | `d3d55ae2e74cc5d9627db505f250c6fba9681a5c` | read before (second-lines) |
| 35 | `owner/n-6-page-mends` | `3ba9c67703bb05d76a52fe8c172aaea83a7098f0be4e8b73dda34c56a98d8a4a` | n | – | `dfc5349b3a8ae1badec6ac0312157f4ae8ed8649` | read here |
| 36 | `owner/n-7-browser-runs-both` | `a7b92ce18be2acffbbf0671c173b0e41ef7d7bc133f4a5934ae744a4163e6786` | g, n | – | `5779e9026537482d3f0c57e0ce03e1b787e6997c` | read here; the fitting by a second reader |
| 37 | `owner/n-7-browser-runs-both.without-g` | `d12c68a4506dc1a656ccd56d4acdf149618684f453479d07e49608226c43c03e` | n | g | not used when all are yes | read here; the fitting by a second reader |
| 38 | `owner/n-8-browser-runs-both-shelf` | `d82ed2da657ca47be808482f9975d251e8431fca4a7ab10b36faedb569b55779` | b, n | – | `d2fc0fd5aa6a55bf1f3a5eeaa443a1904d36c317` | read here |
| 39 | `owner/n-9-limits-tested` | `f8111291f617b57ebb8a71625a9cb9bfdb9703eff5c295f0f41c32acda4edb9c` | n | – | `65dc2b0ef5c874f15aa3c1e230faccd3fd9f4360` | read here; the fitting by a second reader |
| 40 | `owner/nf-edition-4-in-the-browser` | `7349af4f13c037e11e6f2f4809c01f7dcd38e3985d6034bc702223c4a8549016` | f, n | – | `99605bbb274bcc0c5220f9a8562ece87c8e10bc0` | read here; the fitting by a second reader |
| 41 | `owner/o-begin-with-4` | `bd55400348e5be20aae46a61a996c6b49a832d16641ebe9865eab41596e0bd39` | o | – | `ebc4bd0ddfbb88802c6490706296679dfc955309` | read here |
| 42 | `owner/k-1-colours` | `7ce421f596cc8a312aa324ee0270e1029cd5ed53b55ad2c28dbc149fca5d08c5` | k | – | `530c63f53dafbb2e04d29bf6925c4cf01eb516a2` | read here; the fitting by a second reader |
| 43 | `owner/l-1-circuits` | `3dfeaca460d9b6c193f5e0e9b0a1bc4941288f2adf65342ea524555ad5bfcd9b` | l | – | `cb6295b0161abd6e95e4b849aaa75d1722405d06` | read here; the fitting by a second reader |
| 44 | `owner/kl-2-rows.k` | `c9d06b9c1cb7d8447cb60b94e0dc47eaae556417061fb8282b98690e1ee89952` | k | l | not used when all are yes | read here; the fitting by a second reader |
| 45 | `owner/kl-3-page.k.with-c` | `30a581d2af71ccee85f9aeab2425d1837150987027900d59eacf1cf4875eb88f` | k, c | l | not used when all are yes | read here; the fitting by a second reader |
| 46 | `owner/kl-3-page.k.without-c` | `f84c6dff06b095a42e42b57a81bd2f0c2da5c2ab1384e30f213090911ee29c12` | k | l, c | not used when all are yes | read here; the fitting by a second reader |
| 47 | `owner/kl-4-browser.k.without-n` | `ff928a56111dbce32f15bbe77f2975401dc4728f7a603c435fd2f92cb8f4ea5f` | k | l, n | not used when all are yes | read here; the fitting by a second reader |
| 48 | `owner/kl-2-rows.l` | `c1fd1f8ba05e30be72a76a7df4f2613768aa4cc8f525fa54d59d8ce539fe2da5` | l | k | not used when all are yes | read here; the fitting by a second reader |
| 49 | `owner/kl-3-page.l.with-c` | `580c792fe43cd116555bb56c35d70ba9a6775ef7152b7fdac805e80659f7f167` | l, c | k | not used when all are yes | read here; the fitting by a second reader |
| 50 | `owner/kl-3-page.l.without-c` | `e3783e1ad761f2fea32becc97b8d8653e637399c9aae14f91e273237b8c9dd9c` | l | k, c | not used when all are yes | read here; the fitting by a second reader |
| 51 | `owner/kl-4-browser.l.without-n` | `a21403cbb53fb9be383bf72448c71b5b82ca80985e3d621101d2e69ddf841e3a` | l | k, n | not used when all are yes | read here; the fitting by a second reader |
| 52 | `owner/kl-2-rows.kl` | `369d3c203faf3430c2b0535921ae5a0ce435d674836393279f3e7e4514461bde` | k, l | – | `3bfd6bc7f75bc3d7ae20d6db1910f9e7a23c547e` | read here; the fitting by a second reader |
| 53 | `owner/kl-3-page.kl.with-c` | `5f1042373f52ca8142eeb03e6bba4aaafb562deae2a557caaa0f568feb1568f5` | k, l, c | – | `ac3e6d5e32dc3b13b06106c6f381007504390a12` | read here; the fitting by a second reader |
| 54 | `owner/kl-3-page.kl.without-c` | `36c834a613f322a8f3c27f1451ce3efc66e9444f871d2b7de996a2d03ba93c27` | k, l | c | not used when all are yes | read here; the fitting by a second reader |
| 55 | `owner/kl-4-browser.kl.without-n` | `e2baebab5dd47f7062ddca1f521828ec8f429dfe08277b39f532c0271734ad5e` | k, l | n | not used when all are yes | read here; the fitting by a second reader |
| 56 | `owner/m-repeat-42-points` | `12502f766e4b32f326d80e71b730ded0b0d6e934c81ae607a6ee96a65a58c78d` | m | – | `b3566cbee99d93681a7e98455c7aac78264ae6f5` | read here; the fitting by a second reader |

All 8320 choices that the needs allow were applied; `plan.json` holds what the pages must be after each.
