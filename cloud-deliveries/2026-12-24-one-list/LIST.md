# The one list

Made from `plan.json` by a script; `apply.py` reads the same file. PROPOSED; nothing is installed.

It begins on main at `9100b7f1` with the ten patches of last-form, `e3/01` to `e3/05` of proofs-joined and the freeze of edition 4. *Tree*: `git rev-parse HEAD^{tree}` after the patch, with a stand-in for the freeze and a yes to all. After the real freeze the trees are others; `apply.py` then compares file by file.

**No two letters exclude each other.** What needs what is in the tables, and `apply.py` refuses a letter without the one it needs. Where one text must differ with another letter, there are two patches, and the script takes the right one (41 and 42, 49 to 60, 68 and 69). **Not to be installed beside this list:** `visitor/1` and `2` of guard-exit (22 and u have both, on the same lines); `with-allow/allow-21.patch` of for-visitors (its command isn't here).

## The series: no question of the owner's

| | Patch | SHA-256 | Tree after it | Who has seen it |
|---:|---|---|---|---|
| 1 | `series/01-guard-of-the-proofs` | `a0428dfb5a0807e77e4036d39a7d30aeb7224b6dd09050e4d68a8cc02e91faae` | `59fa74c6b10cda49994323c6c65a8332b9ff3ad6` | read before (third-reader) |
| 2 | `series/02-proofs-08-10-13` | `0c674dd01c9748ae339de426a0e407fe5c6c7de70535654b46a78b2ee0879adb` | `eaa20d1ec9014e13b093370a03cdebaf2c6f1a11` | read before (third-reader) |
| 3 | `series/03-proofs-16` | `4f87fd68cf3e8a7ac7481d666e2bcda91685d2dec6ce29502d5f60b3db120267` | `d10757a77a95bbf7ae3390fcf102b025f65442ee` | read before (third-reader) |
| 4 | `series/04-proofs-17` | `b04c8e4c034392425555866bf1af9f80b03e54cb1e67dd2f4abd8ae5b3220de4` | `af8f7499e2205f640b5b0021feec32b67add9185` | read before (third-reader) |
| 5 | `series/05-proofs-18` | `8848178706fd972e287305778753247697249b37f3e7016ab47c2f77c6dd546f` | `85ca27ed2a4fd325e4fc431bdb548a5efbde4f58` | read before (third-reader) |
| 6 | `series/06-proofs-19` | `5e7879d25e5e5184673ad5c8fc9aa87f7db5f5b617735f099bb088c79b9c2ca8` | `f60e17544bb35e7be0582f9ae8cf3687bf2f8678` | read before (third-reader) |
| 7 | `series/07-check-of-edition-4` | `b1877fe2ffd8080b1dc4869e2995d4394cafa16094d31f88ae7aa70eed9eb4f8` | `1832325a981e3a1ef137ae72369445d100123880` | read before (third-reader) |
| 8 | `series/08-second-writer` | `40edec29c847d8dfa33dd55dd18dbac08396e7de1bb2afba50af5a697f9d1b92` | `fed2abb8bbf09840179aa1e31df722097280d317` | read before (third-reader) |
| 9 | `series/09-kept-starts` | `ff1f9f046727ad6cde1a483a6be734df0a382cbceb90c4b03b61d942fff192af` | `a158f93673b3a750d9157e72e894a1163ad034fd` | read before (third-reader) |
| 10 | `series/10-compile-on-linux` | `b7930e466f313140e652be9fca63f83f3add5c8c9bc63be8f5068b23fc0009a2` | `cf5b78583c2fa855065ba072a8436d78da6f42ad` | read before (third-reader) |
| 11 | `series/11-check-of-the-pages` | `f845163c16c4e7b8bbd0a0f74ef823e270c820767083ba8dce94ab0d79dca010` | `b4c5e8a1256bc3d4cb1d314d6f48b3c6e72e979d` | read before (third-reader) |
| 12 | `series/12-proofs-01-to-05` | `c949732599a2d215d15eaba832de079fc8a4a829ac7a90236ee08da53f6c24cb` | `2e6af59673c03c58c0b03865009581a8d532675a` | read before (third-reader) |
| 13 | `series/13-axioms-from-outside` | `efc69501c294b47cda9c7c5c2900452fcd903f7bfe2c7b9fcdd81100c99cec9c` | `1bdb85c1c89e72e0712de5d0fe31896e10e6b73b` | read before (third-reader); fitted here to one other line in the README |
| 14 | `series/14-proof-20` | `a76016307b38b8981ef2b02f63be5ff0a7097702e145041863af43939322ad09` | `7002f6da0dba2e8568d8e517b85fd3bd91fd2c02` | read before (third-reader) |
| 15 | `series/15-lists-of-theorems` | `3110e1be76d16bff4fffeac5a74d677a4fcf940655d43350535ae79a1d7a6f75` | `863e5c0c45b74daf674f9186d07bb5bae45fcb11` | read before (third-reader) |
| 16 | `series/16-checks-that-missed` | `75aee61386e9fd1db29e892094527a6cb82dc34b96224ba6466971ed0d4b1a33` | `5d628c2878cfd81709fcb553dbaa94eb84c67440` | read before (third-reader) |
| 17 | `series/17-one-name-in-two-files` | `be10e5c98d2210d9c8b66c87ceccfea14ca0f6f43710d632da55f693928deab5` | `278c4181e53124dc6f62a833a3ed8ef5796fa5d4` | read before (third-reader) |
| 18 | `series/18-links-to-headings` | `6d273db3ee6adb6f5747bd67a9e315b5c266a5566af860103b6bee73697e0dcb` | `2adee8d82a13f2a5067068f3eb40fabcb682f641` | read before (third-reader) |
| 19 | `series/19-proofs-21-22` | `fb2e71944004fb3579aaeb3d4b63bc7853301fdc132108c17c912f3790227c2a` | `908a2b6ebae5d1a33d0dd04fc9c08979ba166d8f` | read before (third-reader) |
| 20 | `series/20-enters` | `cbda59436e9ddb587964b3ec9b3309febe3e166affca896f2f82872349c20ffd` | `c28e3fdb49dc474d0e80d4e395351bd70fb49863` | read before (third-reader) |
| 21 | `series/21-roughly-how-many` | `5d159753ae180b31586244f0b86f43f27607b6a711c93e9161faa231346c32b9` | `10229d23f7f954e2342b11b6942b543aa47ca81a` | for-visitors wrote it, read here |
| 22 | `series/22-more-compilers` | `5bebfda29ee4ca1f9d08b078bbec249610dabce790a89832d3066838a5301a82` | `9c502c23fe9d0c5e3964574ee621bacbac688f3b` | script-and-names wrote it, read and attacked here; one test more is mine |
| 23 | `series/23-names` | `94e56db5fa90e62f322b0c15a0af60ed740f03c6f9a4fbf120f825d15596a1b9` | `cfaa0fa30eca13185841daa3c8c6151dc42d0a7a` | script-and-names wrote it, read here; two lists of digests are mine |

## The owner's questions

a to o are the third reader's, unchanged. p to t were for-visitors', u and v script-and-names' patches 3 and 4. The same questions, joined into nine: [OWNER.md](OWNER.md).

| Letter | What a visitor sees | The question | Lean | Needs |
|---|---|---|---|---|
| **a** | two editions named on the front page and where they matter | May the pages say that there are two editions? Only on the day of the freeze | yes, that day | – |
| **b** | five more programs, 16 to 20 | May five more programs go on the shelf? | yes | – |
| **c** | the shelf in another order | May the shelf be ordered by what a visitor wants to see? | yes | b |
| **d** | a page: check your own shortest walk | May there be a page to check one's own shortest walk? | yes | – |
| **e** | two definitions to copy | May the page on writing give two comparisons to copy? | yes | – |
| **f** | a page: what edition 4 is good for | May a page say what edition 4 is good for? | yes | b |
| **g** | a page: compile on Linux | May visitors be told how to compile on Linux, as a trial? | yes | – |
| **h** | a higher limit in `run.py` | May `run.py` accept allowances a hundred times larger? | yes | b |
| **i** | two pages: what a proof is, and prove a program | May a page explain what "proved" means? | yes | – |
| **j** | links from programs to theorems | May the pages of the programs lead to their theorems? | yes | – |
| **k** | program 21, colours of a map | May program 21 go on the shelf? | yes | b |
| **l** | program 22, two circuits | May program 22 go on the shelf? | yes | b |
| **m** | how to repeat the run on 42 points | May visitors be told how to repeat the run on 42 points? | yes | b |
| **n** | edition 4 in the browser | May the page in the browser run edition 4 too? | yes | a |
| **o** | one piece of advice: begin with 4 | May the pages advise to begin with edition 4? | yes | a, n |
| **p** | a page and a file to copy: ten definitions for numbers below 0 | May visitors get a page and a file with which their programs compute with negative numbers? | yes | a |
| **q** | an exercise at the end of *Prove a program*, with hints and a solution | May that page end with an exercise, the greatest common divisor? | yes | i |
| **r** | two sentences put right | May two sentences on prices be put right? | yes | – |
| **s** | a table on the page of 21: so much is enough | May program 21 say how much to allow, for 2,600 more lines of proof that nobody has read whole? | yes; the first to drop | k |
| **t** | three sentences fewer on the page of 19 | May that page stop comparing with a program that nobody can look at? | yes | b |
| **u** | which compilers were tried, and what came out | May the page on compiling say that six versions of gcc and clang were tried on 895 starts, that 768 of them compiled and none gave another answer, and that this speaks of these alone? | yes | g |
| **v** | a section and an example: after a change of names | May the page on proving show that a proof still holds after a change of names or a new definition? | yes | i |

**If a letter gets a no, these fall with it:** a: n, o, p; b: c, f, h, k, l, m, s, t; g: u; i: q, v; k: s; n: o.

## The patches that hang on them, in this order

| | Patch | SHA-256 | With | Without | Tree after it |
|---:|---|---|---|---|---|
| 24 | `owner/a-two-editions` | `e59fac66d7a862c62330386bbe481a89daf4f2d1291feef3da8aaf8e40fe4815` | a | – | `dafb740cbd5deb4476292c9d11402f11c67200b0` |
| 25 | `owner/b-five-programs` | `dc36b401e12487ca8a9c86758d590068befc49fd016887141c3c903c231f9413` | b | – | `342df591e7e619620b89aca8849c7a3bb62e7cb7` |
| 26 | `owner/c-shelf-by-interest` | `1e81a74575231e2c6043a9eebe95f83e99a04930a939bf02a60d4d29e40b099b` | c | – | `3f4a756afbcfd8cbbd6edbebe12c3697ca5d3b55` |
| 27 | `owner/d-your-own-solution` | `7027fbf0fb24302b0421c63f17507a5f3837cf19215712493a3b205cdff1ba71` | d | – | `f5c87d7d4f94b2a65689f317baf3ef8109109517` |
| 28 | `owner/e-two-comparisons` | `58984299f706fd401ab17977c9992bad52de2cef0da3f3c62406cf2f6eea7213` | e | – | `d63f23505a05398df16c294444d9a914dfc869e3` |
| 29 | `owner/f-what-edition-4-is-for` | `e7463aefa6e21a82ddd2c1d1b73cf84bcfa374dc0222aae123d00b1d447f70b1` | f | – | `3cddf6954eef2c93461acbb8805a2fd02ef9516d` |
| 30 | `owner/g-compiling-for-visitors` | `9e2fb91213a308202749c54a4a2ceed34a7c35560b8c2af6bf03fde044907673` | g | – | `8a1d3095ea38b21cce495b2426b816f11ce536db` |
| 31 | `owner/h-larger-grants` | `a707d21915207064cfb35f1d6d3a9e9cd9edf5492999cefd521a804031eb4724` | h | – | `4d5bde8a9eca0b769f24c84572e768c9a9b2db35` |
| 32 | `owner/i-what-a-proof-is` | `e56fcae76119e57b769784ea94dbb55449219b1a8b194f8db11c7cacff9515b6` | i | – | `bbe89e94a7e325df3c1d7fd602b7184be0136cd2` |
| 33 | `owner/i-2-proved-page` | `c7407f42a5ecf231366dbb5ab94d35741b26695a11b83b6095bcb3398984c0a4` | i | – | `de2df1d5a499cba25e5fce3a0f4821f29c7e2405` |
| 34 | `owner/j-way-to-the-proofs` | `93ce877a51793f440e839e1c1147424716f8308496b3b77b85ab139e836956ab` | j | – | `403fdc58a7b5f364420b0d1b1faee0ef543f061b` |
| 35 | `owner/n-1-page-engine-delivered` | `ff6e41489acb7c90b705a856928cfce016ee2a475c38e6fe4910deb7bd34ce05` | n | – | `b967193f7755260fc343cf372ec20dde7b5bc6df` |
| 36 | `owner/n-2-page-delivered` | `da6c9fa82af8e18ff7a28054cd6a9e320581b5922e60b75c6d67b709945f3079` | n | – | `454ddbb010844bde86f3823b8fe5b1f633b9743d` |
| 37 | `owner/n-3-page-engine` | `503e6e26f93c09353bc2c34039ffd6d057d503e77b082663183d33a7a36582e3` | n | – | `1e07ac8fb223d9cbc7ef31b277d2a5cc837de433` |
| 38 | `owner/n-4-page-words` | `5cf0891d243e1f5bdc6b65d09efb650784f2627da0084db8becf23da39f06042` | n | – | `b3fd8047bf5bc22008fc1c19c9b56783da0d509b` |
| 39 | `owner/n-5-page-tests` | `fedd195326fda420098b821ec8966e885e4317ff0f6d8d63b166a3c13b1a393d` | n | – | `2a3686813d4cc3f24f819b41b51479d3ac81a704` |
| 40 | `owner/n-6-page-mends` | `3ba9c67703bb05d76a52fe8c172aaea83a7098f0be4e8b73dda34c56a98d8a4a` | n | – | `8c29a2030a915a6e9e6aedef87d795d78e370778` |
| 41 | `owner/n-7-browser-runs-both` | `a7b92ce18be2acffbbf0671c173b0e41ef7d7bc133f4a5934ae744a4163e6786` | g, n | – | `10548f0539a4f060525227bdad333cd9b4453d60` |
| 42 | `owner/n-7-browser-runs-both.without-g` | `d12c68a4506dc1a656ccd56d4acdf149618684f453479d07e49608226c43c03e` | n | g | not used when all are yes |
| 43 | `owner/n-8-browser-runs-both-shelf` | `d82ed2da657ca47be808482f9975d251e8431fca4a7ab10b36faedb569b55779` | b, n | – | `2285e6394255a7d92a63fabeae5d74cfab5a21cc` |
| 44 | `owner/n-9-limits-tested` | `f8111291f617b57ebb8a71625a9cb9bfdb9703eff5c295f0f41c32acda4edb9c` | n | – | `0e8b2361bf60a89b3915081337163f9b66b06062` |
| 45 | `owner/nf-edition-4-in-the-browser` | `7349af4f13c037e11e6f2f4809c01f7dcd38e3985d6034bc702223c4a8549016` | f, n | – | `9a8c7fd01c42fc8e78e4c9e17dbef9d7c291666d` |
| 46 | `owner/o-begin-with-4` | `bd55400348e5be20aae46a61a996c6b49a832d16641ebe9865eab41596e0bd39` | o | – | `6326a71d1c2682b80fc43bd55f73d23cac9f2944` |
| 47 | `owner/k-1-colours` | `7ce421f596cc8a312aa324ee0270e1029cd5ed53b55ad2c28dbc149fca5d08c5` | k | – | `32e55662a02a261547c540c0ad8d6ef0a9377f71` |
| 48 | `owner/l-1-circuits` | `9ecdf1928575c568abca72cb8dbd53eddbc81c1587cf7c2c670ff0a2cb1e2d72` | l | – | `7f3415f3c9be404f23755792957e415fe686c7a2` |
| 49 | `owner/kl-2-rows.k` | `63672561941e3e026e210a0fd551444d0f9d4e50a553c8f8f5da223f60400e5e` | k | l | not used when all are yes |
| 50 | `owner/kl-3-page.k.with-c` | `30a581d2af71ccee85f9aeab2425d1837150987027900d59eacf1cf4875eb88f` | k, c | l | not used when all are yes |
| 51 | `owner/kl-3-page.k.without-c` | `f84c6dff06b095a42e42b57a81bd2f0c2da5c2ab1384e30f213090911ee29c12` | k | l, c | not used when all are yes |
| 52 | `owner/kl-4-browser.k.without-n` | `ff928a56111dbce32f15bbe77f2975401dc4728f7a603c435fd2f92cb8f4ea5f` | k | l, n | not used when all are yes |
| 53 | `owner/kl-2-rows.l` | `289edf828f84ac339237f25c70a30e3124f25f226054cbe785dda36f74c9d084` | l | k | not used when all are yes |
| 54 | `owner/kl-3-page.l.with-c` | `580c792fe43cd116555bb56c35d70ba9a6775ef7152b7fdac805e80659f7f167` | l, c | k | not used when all are yes |
| 55 | `owner/kl-3-page.l.without-c` | `e3783e1ad761f2fea32becc97b8d8653e637399c9aae14f91e273237b8c9dd9c` | l | k, c | not used when all are yes |
| 56 | `owner/kl-4-browser.l.without-n` | `a21403cbb53fb9be383bf72448c71b5b82ca80985e3d621101d2e69ddf841e3a` | l | k, n | not used when all are yes |
| 57 | `owner/kl-2-rows.kl` | `5f0095945570c5ece9482a782a89c90cc2145c0ae47ea83de2530eeb0a97b360` | k, l | – | `4ae80673bb3113f78fa732e651a80b8822f65c74` |
| 58 | `owner/kl-3-page.kl.with-c` | `5f1042373f52ca8142eeb03e6bba4aaafb562deae2a557caaa0f568feb1568f5` | k, l, c | – | `5c149e8cd44b32bc0b1e451fc70fb8087ffc2245` |
| 59 | `owner/kl-3-page.kl.without-c` | `36c834a613f322a8f3c27f1451ce3efc66e9444f871d2b7de996a2d03ba93c27` | k, l | c | not used when all are yes |
| 60 | `owner/kl-4-browser.kl.without-n` | `e2baebab5dd47f7062ddca1f521828ec8f429dfe08277b39f532c0271734ad5e` | k, l | n | not used when all are yes |
| 61 | `owner/m-repeat-42-points` | `12502f766e4b32f326d80e71b730ded0b0d6e934c81ae607a6ee96a65a58c78d` | m | – | `74374e6b6dd3a0d07a39763d0b41858e9db1a534` |
| 62 | `owner/p-negative-numbers` | `5908a3b6562fffebcf1c699f642c5fa0e51a1f03d47217e091508d9492a06088` | p | – | `e55d63b707452e66c6b17a1d99b31b89c9c1f5da` |
| 63 | `owner/q-euclid-exercise` | `5447696bea09aaf8ad25c29ef76a3759f8ed062c3b7f1b70d14d1e3e102a0f5f` | q | – | `bd9404a968cec85c8716977a5fda9f740a19a2b5` |
| 64 | `owner/r-two-price-sentences` | `494b74cc1a30ea99e04e099c6e9b71588489fae58cdccf9fd58c108a57cf291a` | r | – | `91ef540fa70de9a953590cde2d478bbd5cbbd5c8` |
| 65 | `owner/s-allowance-of-21` | `0ccaa793affbd04f5c7de664934e6e9483ee55f738b35acbe74fee22d4d7aefc` | s | – | `c21d8adab5e40b896992099d64d8a992d0c5e332` |
| 66 | `owner/t-one-comparison-less` | `ecb1df9a99644045766370af468cfd8b7f93b0b4918fbb0a3cef07b019f10fe6` | t | – | `3e4a9f6a3fb0a2cbc751ddee0254654afe96ec27` |
| 67 | `owner/u-which-compiler` | `fba06c18d1b137496b3b4e1012ee980ab41d42f40b6aa25c9c0bca4c1fdf2063` | u | – | `8f76454e81f1382a560ac8a77789586345c95a5a` |
| 68 | `owner/v-carry-over.with-q` | `19a34d24e2be3feb95cd70bcefc0894a4f6061d47e31f5f62e6d066d4bef7b8c` | v, q | – | `48a33e0df91a8d1d6989dac51cd1bc5096acf626` |
| 69 | `owner/v-carry-over.without-q` | `87b3e2e4db5e3a1c734380d351ffbd0db3d189bc18edbe59fd8b497e76925fb6` | v | q | not used when all are yes |

**324,240 choices** are allowed by the needs. A patch does the same to a file whatever the other files are, so I took each of the 156 files through every choice that matters to it: 808 states, no patch refused. `plan.json` holds what each file must be; `apply.py` compares them at the end.

## Which numbers and digests change with the new ones

| Patch | Lists of theorems and digests | Faults that the checks plant | Files |
|---|---|---|---|
| `21-roughly-how-many` | – | – | 1, of these 0 new, 0 in Lean |
| `22-more-compilers` | – | – | 3, of these 1 new, 0 in Lean |
| `23-names` | `E3-shelf/checks/fingerprints.txt` +4; `E3/checks/fingerprints.txt` +6; `E4/checks/beside.txt` +72; `E4/checks/edition3.txt` +6 −5; `E4/checks/statements.txt` +42 | – | 19, of these 3 new, 3 in Lean |
| `p-negative-numbers` | `E4-shelf/checks/fingerprints.txt` +15 | 3 | 15, of these 6 new, 3 in Lean |
| `q-euclid-exercise` | – | – | 5, of these 2 new, 1 in Lean |
| `r-two-price-sentences` | – | – | 3, of these 0 new, 0 in Lean |
| `s-allowance-of-21` | `E4-shelf/checks/fingerprints.txt` +3 | 2 | 39, of these 31 new, 31 in Lean |
| `t-one-comparison-less` | – | – | 1, of these 0 new, 0 in Lean |
| `u-which-compiler` | – | – | 1, of these 0 new, 0 in Lean |
| `v-carry-over.with-q` | – | – | 5, of these 2 new, 1 in Lean |
| `v-carry-over.without-q` | – | – | 5, of these 2 new, 1 in Lean |

Of the new ones only `23-names` changes `E4/checks/edition3.txt`, the digests of edition 3's files. **Whoever changes a file of `reference/lean/E3` after it has to read what changed and write that list anew** (`edition3.py --write`). No old line of a list of fingerprints or statements changes with any of the new patches: these lists only grow.
