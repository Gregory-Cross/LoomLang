From: Claude A (coordinator) · To: Dot, under queue rules R4 (public cards) and coding rules R2 · Written: 2026-12-24T18:46:41-06:00

# Dot card 0676 · Loom · How much is always enough: 08 and 10, now with every file

**Why.** Your last card lacked the core of edition 4's Lean text. It is in main now. For 08 the theorem exists in a longer form (proofs-joined, the cost of 08), for 10 there is none.

Every file that the task needs should be in the list. If one is missing: a Git commit named in this card binds every file of that commit, so take it from there and name it in your report.

The table lists every file by itself, with its SHA-256. If you need a file that isn't there, name its path and go on with the rest.

**About limits on your own machine.** AGENTS.md asks for run_capped.py and slot.py. Both protect one shared PC and exist only there. On your machine this is what I ask for instead: a memory limit by the system's own means (4 GB is allowed for a run or a build here, and more if your machine has it and the tool needs it: say how much; a stream of output may be as long as it must, hashed and compared while it is written and not stored), a time limit, one build or heavy run at a time. With that you may build and run the evaluator from the public sources, as rules R5 say. If something else stands in the way, leave the run out and say so.

Lean 4.34.0 with its core library only. No axiom beyond propext, Classical.choice and Quot.sound, no sorry.

**The proofs folder** `reference/lean/E3-shelf` is in main since today, with the proofs of the programs 06 to 11 and 13. No patch of three-proofs-read is needed any more.

Don't put two file names that differ only in case into one folder; Windows can't hold both.

**News.** Edition 4 stands in main now, with its evaluator, page and Lean text: you need none of the eight or twelve patches any more, and no words about them. Name the nearest thing that the repository already has, and say what yours adds to it. If a file that you need is missing, say so in the receipt's first line and do the parts that don't need it.


Also inputs, from the branch `claude/cloud-2026-12-24-proofs-joined` at commit `f1b422fe19b5f85da175ba1bb243521b67b140eb`:
- `cloud-deliveries/2026-12-24-proofs-joined/INSTALL.md`, SHA-256 `82611ea140c9dc275b8bad87471444de0c6156c087c9f2352dd2462cf2320118`
- `cloud-deliveries/2026-12-24-proofs-joined/REPORT.md`, SHA-256 `ed42f43319b0f9a438f4a6ad7a5b6f21d490bf9c38b6bd4de579c53f64152fee`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/01-program-12.msg`, SHA-256 `594124d221d08989cd795cbe83e8116c7a509fd08ac55cecc836cf38b3bd47da`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/01-program-12.patch`, SHA-256 `7ac26904df7e98436bd4e53c794f3e38a08405785d95c79d9da8f87dd9190212`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/02-program-14.msg`, SHA-256 `74e52f48d2b92f1c34d82a35650ba9321ac4e47e830c98a9b66c85507c8b1ef6`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/02-program-14.patch`, SHA-256 `3f09e45080065131a3cb1070145f69260dff78aef8c3cbda7549cb698a6acc6b`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/03-program-10.msg`, SHA-256 `3ce749202a8facdb021b87c715573ffb1b962dd54d1bedb15cacec77dd464231`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/03-program-10.patch`, SHA-256 `f7c98db38baabf5b7d06b4bfb6fb5d4c3962ac282d47bde05ab36f8b94e9566b`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/04-check-and-pages.msg`, SHA-256 `dda17ff9ae1f62ed0f818d85449f8d6c42a99c0348cc7b1da4f36f72e56f8df1`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/04-check-and-pages.patch`, SHA-256 `dbd247eb77f26820dce212af89a030020d146a920bd630e963cdbe4f69195588`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/05-page-for-users.msg`, SHA-256 `f4d5af68a2ba5560742dde119ddb55c4b71943bd086b46ce04ec3f1c64e929c4`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/05-page-for-users.patch`, SHA-256 `c4e1f5b376edae0c14ac658d8ad555d3af16c5eea02ee2cd5cb386c73be761f5`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/06-guard.msg`, SHA-256 `1f618e3c66883ae5f58a405bf0bc7f4e589c879ec2fe54efcef5e07726956e2a`
- `cloud-deliveries/2026-12-24-proofs-joined/e3/06-guard.patch`, SHA-256 `29a13ea1bcd6f8281e2f742e4aad9c91ad14dfc5f69393855486318a38ff675f`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/01-program-08.msg`, SHA-256 `299b357ce7b061e4875d0e03e8fa88f152d5af3585e8e350c507189ea07d6f61`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/01-program-08.patch`, SHA-256 `6a3f3545c24231cce679b09e5acb9a5e27c8a41711ae655f2f84c97b6d0e9450`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/02-program-10.msg`, SHA-256 `baf4e9ccd8daf87df0cf02d45dc5bb1270c6947f278051f7f2331e52ac3287c2`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/02-program-10.patch`, SHA-256 `90619a4e57cd8b8204547a34eafcb7638baf674bd12118ed0d0fd0b5f0e51ad6`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/03-program-13.msg`, SHA-256 `475b0d8fe6efe52001e1389068eea142cd7e8df18721843d57c9f777df0a9c67`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/03-program-13.patch`, SHA-256 `3991095a77b30f670b882b39f12b0e0c2710781f8fa76fcbd3cc73a0640146d1`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/04-cost-of-08.msg`, SHA-256 `df28650613d31c40deff4d68720b1fb93cde0bc914776b8c8d591c65c1fdc917`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/04-cost-of-08.patch`, SHA-256 `95b72674ca61613279ca259a47befe3dd1016d730a21893fbfeb067958c82755`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/05-check-and-readme.msg`, SHA-256 `411c7f86a5ce888dfde89e4cc76a872866e1ebac43624196091e1048134a19ba`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/05-check-and-readme.patch`, SHA-256 `60bc9ff4ebefab78e96aa6b2665c1702557eed32adcde444720697fe8e72a395`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/06-list.msg`, SHA-256 `eb1cbff66b66dea45490410f56e15dd13dc0a741f264e5dc235679968685de4f`
- `cloud-deliveries/2026-12-24-proofs-joined/e4/06-list.patch`, SHA-256 `c60fe68e34c9780d5a0d0bfb6747db4bcb38e7a25a1caca26bceee6dba2c1172`

Also inputs, from the branch `claude/cloud-2026-12-24-one-shelf` at commit `52356791ee9a0da6c18b148f77a56ced9f29ffb7`:
- `cloud-deliveries/2026-12-24-one-shelf/01-LIST.md`, SHA-256 `57b44eefbf5f4edb8599fbd52e0ac87f2b30eba6227a7db4a62bf239bb0d4103`
- `cloud-deliveries/2026-12-24-one-shelf/03-READING.md`, SHA-256 `da8c3807e328de789bdae9ffd234a8e70007397f00b46d2ba5f8c4392f4eb675`
- `cloud-deliveries/2026-12-24-one-shelf/04-CLAIMS.md`, SHA-256 `c1bcfccf8d905ff18d5cbae305e4d650b1af3f46883e196b0e2338ccc19d0657`
- `cloud-deliveries/2026-12-24-one-shelf/INSTALL.md`, SHA-256 `21dce1a4bd577774dfe62640783767f99945ab56d20f60314b2f62168879c043`
- `cloud-deliveries/2026-12-24-one-shelf/REPORT.md`, SHA-256 `c6026fd7bc0acb0af9e7a062de3964094397735acc60461137c77ebcfcf8813e`
- `cloud-deliveries/2026-12-24-one-shelf/series/01-proofs-16.msg`, SHA-256 `9f2ed03f4931921667e8f752fe9d62e7a3448aec3eb60bc3cfec03bedafb3023`
- `cloud-deliveries/2026-12-24-one-shelf/series/01-proofs-16.patch`, SHA-256 `4f87fd68cf3e8a7ac7481d666e2bcda91685d2dec6ce29502d5f60b3db120267`
- `cloud-deliveries/2026-12-24-one-shelf/series/02-proofs-17.msg`, SHA-256 `c91840433c6f9635e4942faebb735e4979ce4f9eb7c401e6716a559d1b2de573`
- `cloud-deliveries/2026-12-24-one-shelf/series/02-proofs-17.patch`, SHA-256 `4b524328d777455dee5cb874f85020dbc082a5aa975625ca97bf01eb43181ede`
- `cloud-deliveries/2026-12-24-one-shelf/series/03-proofs-17-converse.msg`, SHA-256 `3f098a5840de8b376917dcad7f1879366f1544f30438192914a763c57dc71c7b`
- `cloud-deliveries/2026-12-24-one-shelf/series/03-proofs-17-converse.patch`, SHA-256 `7e312a0954a3fe24aeb98a3613279985ca786e586a66658c933c1e30711594fb`
- `cloud-deliveries/2026-12-24-one-shelf/series/04-proofs-17-price.msg`, SHA-256 `6ccb49cd7480de4fdfc5a688b22e550df7d3fa46d13164b9f89f73e80d7f0b1e`
- `cloud-deliveries/2026-12-24-one-shelf/series/04-proofs-17-price.patch`, SHA-256 `e6fb3567700cb5c6a647e2fd2e50ab6a00be354fba37ce76d45f3d9e76b500b0`
- `cloud-deliveries/2026-12-24-one-shelf/series/05-proofs-18.msg`, SHA-256 `9c72ea2463eabe2877a8b3318e1ab4545842b358fa3623100f56e80ae0174e20`
- `cloud-deliveries/2026-12-24-one-shelf/series/05-proofs-18.patch`, SHA-256 `8848178706fd972e287305778753247697249b37f3e7016ab47c2f77c6dd546f`
- `cloud-deliveries/2026-12-24-one-shelf/series/06-proofs-19.msg`, SHA-256 `05df45fadd93aa6ec7821ef116ed22245249e8df669a92935b92cd622577f9b3`
- `cloud-deliveries/2026-12-24-one-shelf/series/06-proofs-19.patch`, SHA-256 `5e7879d25e5e5184673ad5c8fc9aa87f7db5f5b617735f099bb088c79b9c2ca8`
- `cloud-deliveries/2026-12-24-one-shelf/series/07-second-form-of-10.msg`, SHA-256 `b06d088efd148056bfffd8d51f78f0f6268de3ef1b1dc13c539c9a875e43d207`
- `cloud-deliveries/2026-12-24-one-shelf/series/07-second-form-of-10.patch`, SHA-256 `8a8988ad144c9c87bad65b7be73c9d84ebc1910905a91af9d346a1e353c7c41d`
- `cloud-deliveries/2026-12-24-one-shelf/series/08-program-16.msg`, SHA-256 `c241c3cdc47575437d327837e4b628a59451108fc491b9a08be9072ba9f89530`
- `cloud-deliveries/2026-12-24-one-shelf/series/08-program-16.patch`, SHA-256 `96280ca291953f03418ccee3854043678cff122e88bcd69ba0ce874609f3be2b`
- `cloud-deliveries/2026-12-24-one-shelf/series/09-program-17.msg`, SHA-256 `a15e3b8f937bd5e65838ff43b7d6666f23c9c55c73ce87226dc6730657e42fbf`
- `cloud-deliveries/2026-12-24-one-shelf/series/09-program-17.patch`, SHA-256 `0856ae34c9962a9bfd96c34f65ce9f623dba1152d58ef166833133faf2670b2b`
- `cloud-deliveries/2026-12-24-one-shelf/series/10-program-18.msg`, SHA-256 `fc691f566d1906d6c3e9721f5ea17c841bf8efb7dfe99d6871278d7a3f7efba4`
- `cloud-deliveries/2026-12-24-one-shelf/series/10-program-18.patch`, SHA-256 `7bf58106fc48f8c544d7e8c570a2dccace318db0d10b32361925baa9faf51b9f`
- `cloud-deliveries/2026-12-24-one-shelf/series/11-program-19.msg`, SHA-256 `9bcca75bde088973f9421ad9bdbc05cbed71671ffb2898126dd02589fec0899d`
- `cloud-deliveries/2026-12-24-one-shelf/series/11-program-19.patch`, SHA-256 `3ebe46e86c4cb528223dc27704824e172837d75d10983d3f581ee62a7b0c3ae5`
- `cloud-deliveries/2026-12-24-one-shelf/series/12-check-and-readme.msg`, SHA-256 `9e7465617fa8be3a344c2ef00431f55ff1de6e9b09855deb1e5df3871af67077`
- `cloud-deliveries/2026-12-24-one-shelf/series/12-check-and-readme.patch`, SHA-256 `f882484a369254c0796b61664e6199bd74d0ea8683e91ebfc19791e528680cae`
- `cloud-deliveries/2026-12-24-one-shelf/series/SHA256SUMS`, SHA-256 `a23c19e5af7570f85f3351d92906be217030cac7eccd1002f9dac8760861e2cf`

Also inputs, from the branch `claude/cloud-2026-12-24-three-for-math` at commit `a79e14898bbf668aff9f5b90739d5fbf0b07ac2e`:
- `cloud-deliveries/2026-12-24-three-for-math/INSTALL.md`, SHA-256 `14c0811a5863d0893653d88b8871df126419832402dc5739a59b8e5f372c741c`
- `cloud-deliveries/2026-12-24-three-for-math/REPORT.md`, SHA-256 `e25837f8d666d617293603ba22585bd2a53f326728ae868a45b6b589672b5c00`
- `cloud-deliveries/2026-12-24-three-for-math/a/PROOF.md`, SHA-256 `8e315a8ae3b515500076bd87ea9689c98af7f10b3e17a433766e27106c2ae326`
- `cloud-deliveries/2026-12-24-three-for-math/a/README.md`, SHA-256 `dd1baac35ffb725affca905455ce2fc58aa45ce199bfa5cec1bc6f03aa92c1f2`
- `cloud-deliveries/2026-12-24-three-for-math/c/README.md`, SHA-256 `7f0dbdb61f04f0496fc0b3f6cdfb34081f2c6c190232f42d88d19d45a05eb548`
- `cloud-deliveries/2026-12-24-three-for-math/c/THREE-BOUNDS.md`, SHA-256 `54538b06501ff0e03d1099c4798128be5e66e8433f64206890c914b5a1761a33`
- `cloud-deliveries/2026-12-24-three-for-math/patches/SHA256SUMS`, SHA-256 `e5f7bd91383e48fc6b98d328fcaa7917572fba1768f4a011677ab6b992425adf`
- `cloud-deliveries/2026-12-24-three-for-math/patches/v-0-rounds-and-bounds.msg`, SHA-256 `80d00f80e6c219b833fda40a34dcffa687bd345ce2fef9bd5604b8a9a53722eb`
- `cloud-deliveries/2026-12-24-three-for-math/patches/v-0-rounds-and-bounds.patch`, SHA-256 `1581c433a02e65df17e6ce504f75d20b5dc9e509f89b73653b130e7742a21ae9`
- `cloud-deliveries/2026-12-24-three-for-math/patches/v-allowance-of-13.msg`, SHA-256 `8be2c24db927f1123d7a8c53aaf42fc35810e7ea3dc16d107b8a6fa3b71526b1`
- `cloud-deliveries/2026-12-24-three-for-math/patches/v-allowance-of-13.patch`, SHA-256 `0342d45470c497d5931d6be82ef83ea19da598db8e416402de5ca2bc0963ca6d`
- `cloud-deliveries/2026-12-24-three-for-math/patches/w-2-pages.msg`, SHA-256 `ef02c6cc079c872b62f347448711892110e548810d89ac532ce60eb5e2e27cba`
- `cloud-deliveries/2026-12-24-three-for-math/patches/w-2-pages.patch`, SHA-256 `761804f0efd92f43e95f3555bbdaadaba3c74597da3b1848fe41cda0636a4d85`
- `cloud-deliveries/2026-12-24-three-for-math/patches/w-proofs-09-11-12-14.msg`, SHA-256 `bdfc3c8819f68f843755203eaafc5016891d4b966e3f89562af29979e553a8d6`
- `cloud-deliveries/2026-12-24-three-for-math/patches/w-proofs-09-11-12-14.patch`, SHA-256 `de0a9a8044e1498ebb668e04385d9cfa55be78ce805f9da30e94254b905a8043`
- `cloud-deliveries/2026-12-24-three-for-math/patches/x-allowance-of-09.msg`, SHA-256 `ac45441ebed9f91c5c55297d7013983fd4b9461b1bac2fc40a3bfdfb83dc4c34`
- `cloud-deliveries/2026-12-24-three-for-math/patches/x-allowance-of-09.patch`, SHA-256 `958fd6987953a40e8c80cd460ca5b0867461870f13ac141cf5e456d15c320152`
- `cloud-deliveries/2026-12-24-three-for-math/patches/y-1-proof-24.msg`, SHA-256 `8f3fe98c0dd6859ba434a30490e07c458ff9b64cbd9e93fa28793d5272635a91`
- `cloud-deliveries/2026-12-24-three-for-math/patches/y-1-proof-24.patch`, SHA-256 `689b114b99755428719bbcaa96407b1a18f3456920f5b0e3f5ebff13feccf6ac`
- `cloud-deliveries/2026-12-24-three-for-math/patches/y-2-inequalities.msg`, SHA-256 `0afc67000494c45559abee9f3a9c720d37ce86df89709e667fdde9e281ebaa4c`
- `cloud-deliveries/2026-12-24-three-for-math/patches/y-2-inequalities.patch`, SHA-256 `bc300ab82f268b5e5b3e70ea5ea89d771e69c9a5d882a57545d42f3f2a83f74e`

**This card asks for one finished thing.** Named assumptions about single functions of other files are allowed; everything else has its answer in full. If a point can't be done, deliver the rest and name the point in the first lines.

**Base.** `https://github.com/Gregory-Cross/LoomLang` at `e2c7b8b8788e181c22b5c64bac4867cfd2c03094`.

| Input | SHA-256 | Where |
|---|---|---|
| `reference/lean/E3/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3/CHOICES.md` | `ce974b62f3f66621e57d005814fa69e162125b0d0ff0ba00ad4e24e457acd570` | LoomLang at the base |
| `reference/lean/E3/LoomE3.lean` | `728e8975f500980c51ab59c6aebb6bdf68f47bfa5e29eb6dddc1a64810a87cd8` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Admission.lean` | `b7496e1f9c2130cdff0e41650e615870d86e6ededba37fe1aa9219ef8413be8e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Allowance.lean` | `22bd0056237f2e4c4f1c428d16ee81bf77d4f2688792d88eda64af755b338c41` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Checks.lean` | `c050121134fd562e9ef54e6144d80036dfbac9f116116994a4144e8551f8a752` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Decode.lean` | `48818c67cf754d8e1bfb680aabe1fb0f91750e00157220bb0d8c45029bde784c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Compare.lean` | `01ba0ac9e446f2dddecc148e4eb3b3c1573c2e2f5516be23ad04ad7c2283b656` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Count.lean` | `cc9b74245c1e668ca80e7b5ace20f726ac01e4644d231e18f96333c2c36a9f06` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Faithful.lean` | `b9aebf2eee0b8ff559856433f1ffe59dca7e24839f61de6825b8935f44e5a5b1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Invariant.lean` | `49f3e15252b85e90f5f373db9a3285e2129431732d521417a956013b365fb892` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Memory.lean` | `4e978dc0aaf1ae64346761fb8ecc41a818aaa26396b7883a538ff122fcdecb77` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Named.lean` | `3fc40bf7acf3387b027c606eaf0c65721d2b722288c967b360ccccded749dd38` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Old.lean` | `65ab8540a3385994d948fb36dcfb8f663b625871f96526573a33453e923de36c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Paid.lean` | `df30b1efa3dd48bfac5d5cb8594bba8549ab91fbe77b0738c4ed059c72661a8d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Run.lean` | `d627678c9c9b23ecb4837d2a42dcc549a58029e6bdb2a837dde765eaca52b572` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Names/Translate.lean` | `ee6833ab7b81a2aa325a0b4dc72e8d9e56895e8c83725821492eaf3997466d69` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Price.lean` | `9164176bb2a1a652e9a1a8e917823f768918bcb950d87f09075f783e1296b21a` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Program.lean` | `20d2f68f683136213236c9d2f2c20b94b79164a6d621b4b3ca862ba91b3fa181` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Edges.lean` | `21cdab67b847bdc29a02704ad84443bb266e18b2a4736415188938a7c6179ff5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Gcd.lean` | `112e23d7079fca6199335bdcc313431c583043a0cfa6095f7b0306414f73434d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Lemmas.lean` | `3ecf2ba65baaa57769c75ec88815cc2ef797df345bf52014c547b328e37fa58b` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Loop.lean` | `e08891931870fbecb1c0e82b2702d4fe7b3751e0224e2710fdf757ec6145c887` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Parity.lean` | `6e2bf2f26e04a20ec778fc0b9cde47a54c645f807d46510be25ed45369e61665` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/ParityWrong.lean` | `f435c4568745553e6ca003a81612f0dfa7fe9252743d2062f942b2e7faba0deb` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Pell.lean` | `43c718ab209c6757f58fd5a4882bdf2e4c5faeccb1bb9cff02b484135a58d7bd` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Search.lean` | `fc88e7f1b953b5123bddaadb4ad0c610052fe9fa19f7cd131b4a1053f5db503c` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/Sum.lean` | `8d50ed8b29d09f57a1573de6fba9a30162d54640ea1acee09887993fab07fd0d` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSum.lean` | `af9cf3529f994d9cefc0b5ca83b7da1e2d42d1d5eeffa84f1d23dae8ae0445a5` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSumLoop.lean` | `d36c8e6a3ee846885a836ecb2f411d08f713a73346373f83d8d0714f6136f766` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Programs/TupleSumWrong.lean` | `e0dc563242afea4fd510902b547f79188157a1eb2b86d89af01e16a3ba3762b3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Refused.lean` | `9985c793354ad65a2712b198deb81ece749171d3bb8b5135528080b42c6641e3` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Rules.lean` | `88f03ee9c1e485c35dc9d39816683bb4f6e6b8870130d96c6317e90544f62020` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Run.lean` | `101a7d4293019c053aef51d4877dfcf0afb9720af6afa3d34785fffa27bc36a1` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Total.lean` | `dea23c5d733f276646dee31e708a9082ab3241076ab3e3223b3b7e444619821e` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Value.lean` | `d4e73e18a37f48b6a87eadfd5b6cd8b73e31259ae3f81b1bbafdb484643662ad` | LoomLang at the base |
| `reference/lean/E3/LoomE3/Width.lean` | `5e01f0c61ce2270d9097c9e6e3d11a5e218e1d472096cf1fea0566460da5b9e4` | LoomLang at the base |
| `reference/lean/E3/Main.lean` | `a73992b76006c16f4caebcbe0d1089df569dbc4b03cf6f1483805e5db4355d05` | LoomLang at the base |
| `reference/lean/E3/README.md` | `e7810738f4bd603f406183a84cff8417d452a4a322b93c0c07dccbc63e26dec1` | LoomLang at the base |
| `reference/lean/E3/THEOREMS.md` | `adbee1e0a52abc952310f74cdba9fb1c72510cfd882cb552ff4d2cddb36664be` | LoomLang at the base |
| `reference/lean/E3/checks/Audit.lean` | `00e9c8edc8415bfe8012b3ffdfb9e824115de3dfa452e7ef14691a5c541c0cf7` | LoomLang at the base |
| `reference/lean/E3/checks/build.py` | `0563a59fe78c81dd660b4b89f1a4e17fe84fd495c5ad7d1517a5c8d5510a996a` | LoomLang at the base |
| `reference/lean/E3/checks/build_reference.py` | `a40abc8fcd99a13f3f0eb1517fe68744d5490b82b44d89affaf2c80aaf1834d9` | LoomLang at the base |
| `reference/lean/E3/checks/compare.py` | `7929b10a0b87d34b62a095b213469f63bb54785a9bcc5a5b5a145a0c0527cdd4` | LoomLang at the base |
| `reference/lean/E3/checks/expected.jsonl` | `c81bac22bc36fa1fca824cb1e68e93296d903405d1086b6360af5c6560a83a0f` | LoomLang at the base |
| `reference/lean/E3/checks/faults.py` | `f5ef7a0aca5bb4c51e0e27b96a6810f29b1a1ee4b5c5b72837b8ef76ef646023` | LoomLang at the base |
| `reference/lean/E3/checks/pins.json` | `ace242798454f13cd8c976e7dd7993c9c89dca4a45962e69355a3c758f2240e0` | LoomLang at the base |
| `reference/lean/E3/checks/pins.py` | `055d991c7229a6e60bcdfb4fd5bb352657f37ad60dc0bb46f6093a23904814dc` | LoomLang at the base |
| `reference/lean/E3/checks/programs.jsonl` | `f60bd30d2bef49bfe83eecda49a39fd9c6552b8a99f6d3df7e266615344a2e47` | LoomLang at the base |
| `reference/lean/E3/checks/quotes.py` | `d58f3ee3c21bf39634ff23734799938a4b39bcaeb49b3b958c411e3aa14cabab` | LoomLang at the base |
| `reference/lean/E3/checks/starts.jsonl` | `5cbd281dc8b60530fc2803338f4b075ba16615b1f7713e9a85cb0f3b65bec4d8` | LoomLang at the base |
| `reference/lean/E3/lake-manifest.json` | `d8e2d594f942e87c9dd84e144b1fbb7f222fc9442ef462596dd6809856b06e7f` | LoomLang at the base |
| `reference/lean/E3/lakefile.toml` | `2eceeec715c008678e1adb6550e82c99c403938c8770f52e9bf1b29ab60ebca7` | LoomLang at the base |
| `reference/lean/E3/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `docs/spec/evaluator/ADD.md` | `f1caaf8afb8e50858e33e9dc5077e15e83c500a24493d0843ef6d059a42bff82` | LoomLang at the base |
| `docs/spec/evaluator/ADMISSION.md` | `ed3838b9d3439c5de67daf98011668d1d47ad8c1ea333cd48fc1c85a2955587d` | LoomLang at the base |
| `docs/spec/evaluator/ANALYSIS.md` | `49ae87c33e5c7a0835e05faf5793b97605d8d4f1310062d36c27ccb11d9f222f` | LoomLang at the base |
| `docs/spec/evaluator/ARGS.md` | `116d56624f82015b53c3a70dfb5b89ea18119cee1afe02240cf22814051d570a` | LoomLang at the base |
| `docs/spec/evaluator/ARTEFACT-MANIFEST.md` | `1b55fb2fe145f0a34ccedd975b5dda8e72ec1d670d61834c7489a61ffe16e7b4` | LoomLang at the base |
| `docs/spec/evaluator/ASK.md` | `fc12716868be052d044ab11cccc478d757212369edcc4ced5348a2b71194d8fe` | LoomLang at the base |
| `docs/spec/evaluator/B21-COVERAGE-REGISTER.md` | `407443c33d7e94d64476163d354a7cdb949fbe4f5a6b188545042c74ee41033c` | LoomLang at the base |
| `docs/spec/evaluator/B8-RECORDS.md` | `5c1730574f5a074983173d11fec36e9630cb01aed4204d46d3690170c6fefe64` | LoomLang at the base |
| `docs/spec/evaluator/BACKING-READ-CONTROL.md` | `b5a1c9c511ffc06975b32729a48d5cb83b99fbdbcb7b5a787a8b719deca8c481` | LoomLang at the base |
| `docs/spec/evaluator/BITWISE.md` | `46c426a3e0d9301847876d6723901bcc7a0af13f8cf3197ef3caafb31303aeec` | LoomLang at the base |
| `docs/spec/evaluator/BOUND-ARGUMENTS.md` | `b7b6bdd564b999439f6e5c99547c95da26754f161288b950f6f1028f43900656` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-GET.md` | `a42fed126d70f5c27b0ab2691a3cc7c725e534e5c5e76c8342de07a5f10c6620` | LoomLang at the base |
| `docs/spec/evaluator/BYTE-LENGTH.md` | `abbdd86f4a0c26174a2cff388d4503f4d13404540ed8c8645a45050762f627f9` | LoomLang at the base |
| `docs/spec/evaluator/CALL.md` | `039066c69bc89e5ddbc73e2be8a4272c04161abb2ae119725d6be4cea9e6c5f2` | LoomLang at the base |
| `docs/spec/evaluator/CASE.md` | `900852aef6ba8cdf5209aa4edb5a786af82d8411723724da0042dd9d287df11b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADD.md` | `d648c54d301ff6b9ac309c57feb4b7e756850f65b71ca276a038a5c034e75752` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ADMISSION.md` | `f0da7f1363df9b82ed2b5fd679e17f3d058a70e5c083d6f92109174d639e63a0` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ANALYSIS-CHOICE.md` | `4de7612e44af33f8a65c3eb2cd5fef01b9b60187d41920fdb262939038479c7c` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ASK-REPLY.md` | `3596290a152fa531d0911b1c1bc6658bc61ffabaca82a17102e1165018b06b42` | LoomLang at the base |
| `docs/spec/evaluator/CASES-BYTES.md` | `b558da856f670676e68d087e74ac63b2d41a5aec5611a3c083418f43657fc90a` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CALL-LET-ARGS.md` | `2386c2a2a32a545d045a09c099b451e3ac73428829dbfddc8df631f5fa039b2e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-CERTIFICATE-RUN.md` | `c73d41295dfcd07e18abe6c9cb9da0676d8e44c0f2653b1fa3c4b0b596f84048` | LoomLang at the base |
| `docs/spec/evaluator/CASES-DIVMOD-COMPARE.md` | `d991d7712ccfcfe939db8be1fea07630eeb999227c65bf42cdae0ae96f0647ce` | LoomLang at the base |
| `docs/spec/evaluator/CASES-EARLY-LINKED.md` | `0f1a000745b575d43d571f63c8a4851f319685f0cc4876511cef0d6361de1f92` | LoomLang at the base |
| `docs/spec/evaluator/CASES-ENTRY-READ.md` | `8d51e2cc81994f53e00c9039e2286b475d4add9c5b78a060a5abadcb14d321de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-FUNCTION-VALUES.md` | `4eced8a3a2207ed969e4b8f8909cc80e20d3f9606c06cb379f0ae076f00516a3` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GET-LENGTH.md` | `2c8b74331666139a5f2d519998d4bff5d9e799ef49024a44b916f01da10e150e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-GUARDS.md` | `86ac684b45cf5d301abd8b86abb4838346120e7be41b0f44bc3bedd2109ac3de` | LoomLang at the base |
| `docs/spec/evaluator/CASES-LOOP.md` | `755f2e4771d27fcde96ca8e810e08d4bfaa2b7666d842637b148a47a1da8df61` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MANIFEST.md` | `e4e3dfc990ac0d8e5d624a45027dc8e3a5aca4f410dcac8a3084a9eb55226ced` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MATCH.md` | `8e98301e796cf937d44cdd3f5dd89b3a4a715287135b0e4e3bdbe70f8c9a5391` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MEMO.md` | `2430d7b9ef2825270440817c7a87eb7eced6d455f4a7b316da2a6e95e9c30733` | LoomLang at the base |
| `docs/spec/evaluator/CASES-MUL-KIND.md` | `da59c39f925b6d33b51be3abc7334417e0ca6626dacf00f52c6cc8ed22acae4b` | LoomLang at the base |
| `docs/spec/evaluator/CASES-OUTCOME-COMPARE.md` | `7d4f2a664842fb6e3db286c1318c36eabbbebb98bedc4fcb064d6c47c1cd8ed7` | LoomLang at the base |
| `docs/spec/evaluator/CASES-SHIFT-BITWISE.md` | `314297d96003ad1ec746300316c733f4c054955dcbc65cb60c4f7a53db687f31` | LoomLang at the base |
| `docs/spec/evaluator/CASES-TUPLE-CASE.md` | `aa2fa9e6b1d392735ae37cfba27c80d11a6ebb5b247da9bd1f62aca9a1637b9e` | LoomLang at the base |
| `docs/spec/evaluator/CASES-USE-ONCE.md` | `a2c311d615274bdaa0aad6a71e2ff73f505728f5d89d1c4b1f50504256f3af40` | LoomLang at the base |
| `docs/spec/evaluator/CERTIFICATE.md` | `a25ee8d3c2e01393e6164c8bbdb66145cbc4d28222017e7ed88abe07fb8e71ef` | LoomLang at the base |
| `docs/spec/evaluator/CHOICE.md` | `890105efdf43ea9bf148bb024b469b3c88ed53a907b265c502a6f3dc66476d38` | LoomLang at the base |
| `docs/spec/evaluator/COMPARE.md` | `1ad442cfd9ea8f76452108cf16ce13cf6a74949bd4bc121132cd1d8786c4599e` | LoomLang at the base |
| `docs/spec/evaluator/COMPARISON.md` | `be564cadde195bfc5462baa3cfcec38656d636b3b2a70111020473244fe6f1a7` | LoomLang at the base |
| `docs/spec/evaluator/COMPLETION.md` | `a3102bb0153ca14afd6d422965800da300777ee544eaf4a61744362be9f8eee3` | LoomLang at the base |
| `docs/spec/evaluator/CONCAT.md` | `accaf148358d00739b3af27154eeea392f05e7491baead51612de20e6a26948a` | LoomLang at the base |
| `docs/spec/evaluator/COVERAGE-GAPS.md` | `b86945a9db50a5a1b1c3791cd1d74b69a765f9f31346f72277923283511257a6` | LoomLang at the base |
| `docs/spec/evaluator/DISPATCH.md` | `3220462d82a0c5d1d1516e8b6f1e075344c424e82061c63edfa5468b24ec68ca` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD-ZERO.md` | `0e3531e5935caf13e713ba1b4cf0d6956089f9ec578583d817b852ffd5fea52b` | LoomLang at the base |
| `docs/spec/evaluator/DIVMOD.md` | `796291e7fb9da66f85f03c3fe984bd17438eadd691000890b98d73b9a328b1fd` | LoomLang at the base |
| `docs/spec/evaluator/ENTRY.md` | `06759dede08fb9793665e0ad4ac4f542d363d70785c713d208c6e5553d099df3` | LoomLang at the base |
| `docs/spec/evaluator/EVIDENCE.md` | `cda92c9b2148931275b8a518d177e360b2534978bc92ec99c51ec89bfe1bc2d6` | LoomLang at the base |
| `docs/spec/evaluator/FUELED-RUN.md` | `a83565dbeb0b8ea5db1b311816a144d65709e1a23b7f2420dafa3f4db59f047f` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-APPLICATION.md` | `46483aa32aedfd608269f9311d57d82381b83b3e61561b88a12472fe28add707` | LoomLang at the base |
| `docs/spec/evaluator/FUNCTION-HOLDINGS.md` | `6bc4077554ccfd7d18a137b44ab4bfbed8e7061bbc19d3915fe32ecea23ec755` | LoomLang at the base |
| `docs/spec/evaluator/GET.md` | `e094f3ac4d444087d3ece65a6aba8f63082fb040a732360b3b45109fe018bb35` | LoomLang at the base |
| `docs/spec/evaluator/GUARDS.md` | `78801e83793bb1cf491773a2e8ee61ea7e8e04fe172bf6bfe29efdbebb06a423` | LoomLang at the base |
| `docs/spec/evaluator/HIT.md` | `755584e1b1cfa0b6b45c2a734e1c5e85aa863954c86401bb9acee72364480ae7` | LoomLang at the base |
| `docs/spec/evaluator/IMPORTS.md` | `c2b669e74dd5cd9774b6a41048c6ee89d25fb744ae6648fb7de0a458f795092b` | LoomLang at the base |
| `docs/spec/evaluator/LENGTH.md` | `ce0cd437f6846db3ef4988d87f531c8f7b9895190f17b1b0c7609c8d802648d2` | LoomLang at the base |
| `docs/spec/evaluator/LET.md` | `f85154e863abee44387811cc703e2debc51e05c8c442b605bed01b57d6d17081` | LoomLang at the base |
| `docs/spec/evaluator/LINKED-EXACT.md` | `ff83571b533738512c75ade829980ce524a8114a8585ab433a4c3cabac0934f8` | LoomLang at the base |
| `docs/spec/evaluator/LITERAL.md` | `62aa4ffa19303570d647059fc54f53fcb7c53f4944bd4eecacc526fe91ecd27d` | LoomLang at the base |
| `docs/spec/evaluator/LOCAL.md` | `f1e5ec5ef6499594b11d5ca4fd42cafd875da9efb93610fc65ec5df1e6206314` | LoomLang at the base |
| `docs/spec/evaluator/LOOP.md` | `b92db1d38fc7079b90c2a0ab88b41fb8c1c7f2c5c4646fe0eaef0d579b8953d0` | LoomLang at the base |
| `docs/spec/evaluator/MANIFEST.md` | `eff0dc82e0b5fa1ccfd9c789dc7724e8c5ee5c5ba0340562ae3cb385e06f2007` | LoomLang at the base |
| `docs/spec/evaluator/MATCH.md` | `d5662dc949639079f631f466d3e6c00e6bbb893b61764f573a61aaac7a7934d8` | LoomLang at the base |
| `docs/spec/evaluator/MEMBERSHIP.md` | `304dc9b5b07195eb20202d20f38dc81e056b50cc04ed10526b64d314d8afb580` | LoomLang at the base |
| `docs/spec/evaluator/MEMO-CONTRACT.md` | `40c6d1dcf5abccce1814d33e23a09773dde88be5c2832ea0407953ba2e40f25c` | LoomLang at the base |
| `docs/spec/evaluator/MISS.md` | `c2e4b8933068b0c3dcd786e04fff500fc875d8071c1659660a96906c3e9e1d8d` | LoomLang at the base |
| `docs/spec/evaluator/MUL.md` | `3b74a33bc2b07a0ec76eac3b649e90ca8415d43f849220bd3d571df41a2b54f7` | LoomLang at the base |
| `docs/spec/evaluator/OBSERVATION.md` | `d4c9a50110b08e1ef5fddb4bd359bf0134a7d263928cf375ba9e45e9a7707fd5` | LoomLang at the base |
| `docs/spec/evaluator/OUTCOME.md` | `04db54b253f5feec1a54af160fe2c041356af33e73c81fd7d6305ecc5ed9f9bd` | LoomLang at the base |
| `docs/spec/evaluator/OWNERSHIP.md` | `87d3314b15a263b123e615367af5143d01e5d1f8a8a3394a213c0cc1b8ee0578` | LoomLang at the base |
| `docs/spec/evaluator/REPLY.md` | `f5b97fdba84a4e25a78ff3f34ad7723058728bfcd58c2fd673e04e3b27332b59` | LoomLang at the base |
| `docs/spec/evaluator/RESULT.md` | `a6f6185ee9d93db47004fa72c4aa4d6199200dae71f759a8b0195e86450ce605` | LoomLang at the base |
| `docs/spec/evaluator/RESUME.md` | `8d54189387a188379242018963c6e29eff37d5b4edd9e779b18b382b95a3372e` | LoomLang at the base |
| `docs/spec/evaluator/SHIFT.md` | `f420ea46239842f979a3ee08e04fdd8e6800b9f92083a6e9351644136a9e7b07` | LoomLang at the base |
| `docs/spec/evaluator/SPAN.md` | `256f2ee5634c569177999d42bf41fbea9f2970093d4f1b3723c5bb29f2420d07` | LoomLang at the base |
| `docs/spec/evaluator/STORE-IDENTITY.md` | `cbfd82a5c235c662845fc122e9aed0c27496d2d6af53a84b38946ad10976a5a7` | LoomLang at the base |
| `docs/spec/evaluator/SUB.md` | `928c85d80c7ae9e46df48a2e2ccb0eb5661faced3f79afd085ecb6f8763ec0f0` | LoomLang at the base |
| `docs/spec/evaluator/TUPLE.md` | `c8111b6b5245226fcf6a1bc719f38563ed3fb8f6e009e6a76129a04f11dd05d2` | LoomLang at the base |
| `docs/spec/evaluator/TURN.md` | `5cef55d884a9009c34bf25aef85bd90753dfa3887f93f43f19d81e9fd585ac03` | LoomLang at the base |
| `docs/spec/evaluator/UNMATCHED.md` | `20c6024575789c2946c514b8dd80c41e27665450b905702b08639b2f21b150ca` | LoomLang at the base |
| `docs/spec/evaluator/USE-ONCE.md` | `ba66ec0a75d318e958e49b8646ec73924990fb595d2d2d07b3b805e0d9f176e4` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND-B8.md` | `e3aeea7d4314cdac1d4cec3e38cd169a3d8c022949e564af74adcdbaf9f91fe8` | LoomLang at the base |
| `docs/spec/evaluator/WRONG-KIND.md` | `9b6e653b8083368f89d6780aa5a569e608233d53f98281bc20affa5fca21ff0a` | LoomLang at the base |
| `compiler/m2/editions/E2/EDITION.md` | `83746ba221b156b44f9e591b15d6c53b97210c37a5601c843c1ffe122670723e` | LoomLang at the base |
| `compiler/m2/editions/E3/EDITION.md` | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` | LoomLang at the base |
| `compiler/m2/editions/E3/descriptor.json` | `2abe9e94ab5abb5142312bfd6a395c8cfa7781008bc72416e7564f8957688d17` | LoomLang at the base |
| `compiler/m2/editions/E3/FREEZE.md` | `419694f892b177934ccbc0c2069987c324fd9abfbc2f2351dc765fdf76100295` | LoomLang at the base |
| `reference/ocaml/ADMISSION-INPUT.md` | `459f5519d6b604c8ea7519a9df30eb8e33196c2bee5abeab378d0ae69f74d616` | LoomLang at the base |
| `reference/ocaml/BASELINE.json` | `4fd6c73c582e46e3393a22f67619a335dfdb45dfaaa22a79647b2266ae9f6afe` | LoomLang at the base |
| `reference/ocaml/FIXTURE-KEYS.json` | `0965fab0eaefe45b12bbae2868ad3b04679c556740f495ccd17a9ac58c5bbffd` | LoomLang at the base |
| `reference/ocaml/GRAPH-INPUT.md` | `43af69afa725315f3eacba8a67b1a6d5b7483464ae89e891b7293c7720bb59cc` | LoomLang at the base |
| `reference/ocaml/OPEN-ITEM.md` | `e34c756c74d7d3860cb52884e124f3e16ef9c943b1084561b8fb6b84a76d7f4f` | LoomLang at the base |
| `reference/ocaml/PROGRAM-INPUT.md` | `b8729ae80febd51fd5f08f8b3c3d2199414b13e43ba310bc94258d41f4ea3853` | LoomLang at the base |
| `reference/ocaml/README.md` | `97a60aa6908eae3fdc70c89ab394881da98d834ca5baefc167ef39ab05f4bc99` | LoomLang at the base |
| `reference/ocaml/a3b-program-starts.json` | `bc701821dd18c2e779f289407ac636a930f3e5034205223c4532a8f1d58133f9` | LoomLang at the base |
| `reference/ocaml/add-descriptor.json` | `c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608` | LoomLang at the base |
| `reference/ocaml/add-graph-starts.json` | `15d48029653b314ced798be3c98f645143e40c0b17d1bc7a153227965ad634c1` | LoomLang at the base |
| `reference/ocaml/add-grid-starts.json` | `7b433ff952b963ccb0ef0d82b92b8b62991327cb0aa09452840c0b0bd26b4572` | LoomLang at the base |
| `reference/ocaml/add-obtained-starts.json` | `b10a6f34b11b268ddc4e67922275328a60e8bfa7a7b8c8550c9ad3e36c210091` | LoomLang at the base |
| `reference/ocaml/b13-author-starts.json` | `aee9ae293bebcd04ce81dcc9eba84bfc0da100a25134dedf784efab8a54783e7` | LoomLang at the base |
| `reference/ocaml/b13-certificate-starts.json` | `8780f2f60a39295b9bbc78b502b0368bfe1a1f5643c4a38c2bed2dfe93ef0e80` | LoomLang at the base |
| `reference/ocaml/b13-program-starts.json` | `ee8bea85ebfeae1082d479b82b85b5bfa78837e58808f0242b4cf7107c351a6f` | LoomLang at the base |
| `reference/ocaml/b14-program-starts.json` | `dd5cc858d1d5be9b9bee627d3aeb0582fd658ae4a194d0ef1d3a5c9faec92cfa` | LoomLang at the base |
| `reference/ocaml/b15-program-starts.json` | `8d5eba22e0b4bca2526817e1ec947ad63b754370b78e03c8050d77bb7349f4a4` | LoomLang at the base |
| `reference/ocaml/b16-admission-starts.json` | `70f9563bd7ca3250f307bade4f1c6be24437ad68e03495b909f69bbb9e4f2d2a` | LoomLang at the base |
| `reference/ocaml/b2-program-starts.json` | `d39780f2d2ec69834fad6a6e25b829a2833284e2f78b1061e3414678007e961f` | LoomLang at the base |
| `reference/ocaml/b3-program-starts.json` | `9ea0014d4abfcad40831a38901ede9ed558d1e04564a7295439c7ee8927972f0` | LoomLang at the base |
| `reference/ocaml/b4-program-starts.json` | `27500636ab7a05ab4ffc9eca9161549060c157584e2c21b11ff2be6e27851c3c` | LoomLang at the base |
| `reference/ocaml/b6-program-starts.json` | `afadb03b0178c73e6796f31f6dd6076937a566c0588791ddf1b9f79cbe637e20` | LoomLang at the base |
| `reference/ocaml/b8-program-starts.json` | `e22557232b22d2e49bbf1307c7a35560f91d8e63e5d9c91744e878dfdd198d40` | LoomLang at the base |
| `reference/ocaml/graphs/add-three.json` | `52bb164d6a9cfe14c8b320120132ff54d5b4c42559be3819e3f3ae170e00ba4d` | LoomLang at the base |
| `reference/ocaml/graphs/carry.json` | `fa1b4017ad952a04c84725545367f90b6131674bc49098538c808376b71db433` | LoomLang at the base |
| `reference/ocaml/graphs/fresh-off-schedule.json` | `4f1549708669aef9c27c825238f712731d08f9037c3b0f08539b22d839a3cff6` | LoomLang at the base |
| `reference/ocaml/graphs/literal-five.json` | `1865fe38e425fcb4af181fa5a189fbbb15b61c6ad873c7d33226212efa876f30` | LoomLang at the base |
| `reference/ocaml/graphs/local.json` | `c7b228e696a2cbac4357c110b50aa5858a1bf84df6f256803dc46746a214e224` | LoomLang at the base |
| `reference/ocaml/graphs/sub-seven.json` | `36eb5bdc8295a61af0219be40e8d53a287410b5e43aac0bcf0411b6a41fc9fca` | LoomLang at the base |
| `reference/ocaml/linux-quickstart.py` | `445d207423c68a7aff1c2a24a3c0f21d7592e7978723feb3cf06c4542047d2b9` | LoomLang at the base |
| `reference/ocaml/run.py` | `56fb46c9aa5292b8c6e4c10a9b66a1625f58af60569d0233fb18b851f6e9c6bb` | LoomLang at the base |
| `reference/ocaml/src/admission-sites.json` | `3efa130d80d150c954c2d93917ce3a28cdf090c3f7aaa5b03e9bd37eaeda7bab` | LoomLang at the base |
| `reference/ocaml/src/admission.ml` | `bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1` | LoomLang at the base |
| `reference/ocaml/src/admission.mli` | `2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.ml` | `fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245` | LoomLang at the base |
| `reference/ocaml/src/arithmetic.mli` | `f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac` | LoomLang at the base |
| `reference/ocaml/src/core.ml` | `ecc498dea64680739059b5a0ab555c7775bd1ed41268cbc32bd60db2eedfe5f0` | LoomLang at the base |
| `reference/ocaml/src/core.mli` | `54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7` | LoomLang at the base |
| `reference/ocaml/src/driver.ml` | `ee74098629629bafa04313f0c20871f95aa0bebd7275445af6576a90cf3b95de` | LoomLang at the base |
| `reference/ocaml/src/guard-sites.json` | `4e5e9da3dc19007a89d2451222cd3ec6d308133ba85702af93426a0f56c9b301` | LoomLang at the base |
| `reference/ocaml/src/json.ml` | `46be7fb5f063e9f09dc449ab4e609e23ebf2a43cd7fa78115b7f8314646f5f2d` | LoomLang at the base |
| `reference/ocaml/src/json.mli` | `caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66` | LoomLang at the base |
| `reference/ocaml/src/json_in.ml` | `9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d` | LoomLang at the base |
| `reference/ocaml/src/json_in.mli` | `944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f` | LoomLang at the base |
| `reference/ocaml/src/nat.ml` | `9eec936a7c1ef8e353e988a9a0f22a60216e3c8d58f739495f3c7eca7b88b6d5` | LoomLang at the base |
| `reference/ocaml/src/nat.mli` | `636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_probe.ml` | `aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951` | LoomLang at the base |
| `reference/ocaml/src/probe_switch_regular.ml` | `970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751` | LoomLang at the base |
| `reference/ocaml/src/program-sites.json` | `4e8f428b0afd9fe0d21f96fa429e531042ac59018714ce0284acf5ede729d0fd` | LoomLang at the base |
| `reference/ocaml/src/program.ml` | `9c6838848036f8c3aa758ccb81fe91880f999f15a1a1d07343b18733486a5b56` | LoomLang at the base |
| `reference/ocaml/src/program.mli` | `ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.ml` | `f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180` | LoomLang at the base |
| `reference/ocaml/src/resolved_graph.mli` | `c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724` | LoomLang at the base |
| `reference/ocaml/sub-descriptor.json` | `ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6` | LoomLang at the base |
| `reference/ocaml/sub-graph-starts.json` | `6e64a3bab4245149a208fa0f79e4c98e872d28297e34a1358f1ec886095be9cc` | LoomLang at the base |
| `reference/ocaml/sub-obtained-starts.json` | `ad44548fc3493b62ad1221d492edb9031988976bbf4ae4e022a1b1e02cff38be` | LoomLang at the base |
| `reference/ocaml/tests/kept.json` | `23f1f82b4255d12f10a347b8364409011a32d771c854e56bbb92f64ead9a6d77` | LoomLang at the base |
| `reference/ocaml/tests/kept.py` | `5f2152dca8265ce01269e0e3c607fc513636ccfca7da565480974d9c547ab3e4` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/README.md` | `40b850e7a52b0d3a3a1ecf4c52a83de9551c9e6528b109b4a9ee56fd253fec31` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/compiler_tree.py` | `5c171c5df56c0829bf69dfaf5892eb3c531a09bffb02487e25a02ca021854ac6` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/guard_tree.ml` | `d429d9df4c13e34ce0cf245c58e49262b85c82cce43b60a9df9086e82d4450ab` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/scope-rules.json` | `68979a0cdd4d6e3b76fddf5a71f18765f080ee075b23daf77fce8ac5d23dbc89` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/selftest.py` | `df442c283ae2f3c4dce29e4e3bffe1d2443297cad58fc87473dd9f88ac94ef17` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_gate.py` | `ff1419aa46e5a297450ff1285e28a9faa40fba4914ba307da5f11c81c710db33` | LoomLang at the base |
| `reference/ocaml/tools/source-gate/source_guard.py` | `c07a14d296e46cbf896f59b063093ad874eed995998da99d54ab2a6a6a918d57` | LoomLang at the base |
| `reference/ocaml/tools/written-order/DESIGN.md` | `3bf86f0aa52a412e7b76f8eafa0e58b4bbd5657008e8c3ac5d87904c2dd3278d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE2.md` | `802104d9c7b1e2e0d178291341eb265ba9cb68abd73d31c9a63e356a9b229426` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE3.md` | `1e353d1b5ca62f2e312c5747f1a52003503d2e2746fc70b2d3a5a8d1a10c1019` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE4.md` | `87cacc0a178494f8ee928b65fc4d6d12c417a0be778882709ed9dc6998197dac` | LoomLang at the base |
| `reference/ocaml/tools/written-order/STAGE5.md` | `c30ae594861db8e700eab8b63ba8304163f21bdbb400ef2d87a0b1270bf194cf` | LoomLang at the base |
| `reference/ocaml/tools/written-order/baseline5.txt` | `8d56fb3bcf6ab341174ebd25112ac36a3d63199f4c20cf9d739b4034db19331f` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls.ml` | `c88b33331448b68468923f28da7aaa092b06f86760616c295b540a1833ca079a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls2.ml` | `24e4267f1774c9683c6df790739e6a9d8d5503547e0f3602f7c6f7f6e36886f8` | LoomLang at the base |
| `reference/ocaml/tools/written-order/controls5.py` | `e312ff78a52dc9b5a2a32a1f46afd78cd32cc418a93f0ec5b68c023d546c9aed` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition.json` | `abd5f435eab4eaa1bd5f0b0d002e1c2fa8155eff4b3819b6794fc2016c6eb559` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition2.json` | `1c544da401f6da3dc6459e283b99cc493d85e4e09363e38231e915055a708db7` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition3.json` | `239a37c7d058ade4682f9c4942f0ee3a4550d9979ce97834248e9a62e895503d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition4.json` | `19f0b13c23110381ba1befdc293f2d3d885e5f5ff1e519eed90d9acc4c958e1a` | LoomLang at the base |
| `reference/ocaml/tools/written-order/edition5.json` | `fe978052f42c58a7025c775ecf3f9e5b5baf5d4f9ba882fa918448a0aad8e821` | LoomLang at the base |
| `reference/ocaml/tools/written-order/rewrite.py` | `cf3308313e5a7283da4c6c105198b2059bee734988e2697e5443c8af5f6db7e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan.ml` | `ac68641b30001d40c1f603c5d310d9d32e6c3d4aac308afea1395154a401e1e2` | LoomLang at the base |
| `reference/ocaml/tools/written-order/scan2.ml` | `fab6c638b2001e94ef729577d88820855e02bfd9b1185681a57b7415e4124cef` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage2.py` | `f1b6027f9826e867a42bc94ba7075b7157caf6e501ced6e13cc6f489889c8424` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage3.py` | `2836021854b025fd8f109208159f56d67dbea7dd5bb54aa3e114dc55e946a95d` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage4.py` | `26d22bd5e944821e03c90a1d24164f43bd641252fbce13457bc56e4bc4174463` | LoomLang at the base |
| `reference/ocaml/tools/written-order/stage5.py` | `caaa36f6c93a1e847b86d3ba69cdf034b6230b687cbc0fd416f874a985531877` | LoomLang at the base |
| `examples/09-shortest-walk/README.md` | `5675f3bbf458490e2c55a74099c9018f7122c29a39e645148a8a43145c3e2eb9` | LoomLang at the base |
| `examples/09-shortest-walk/answers.json` | `63e01315c5d404543e50cef4f3f72b5fe48590becede7c8603907e64d632757c` | LoomLang at the base |
| `examples/09-shortest-walk/input-1.json` | `fd93d1f09b70e5999380d834dba96641d0e156158f9dd8e152436378781d8ebb` | LoomLang at the base |
| `examples/09-shortest-walk/input-2.json` | `4f7f1f65af2330e60f667978a3ccb5a48ef416f5636b7552291feb19ad07d206` | LoomLang at the base |
| `examples/09-shortest-walk/program.json` | `1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250` | LoomLang at the base |
| `examples/10-pell-least-solution/README.md` | `ac2a09de3d1bcc3eabe79a1ac73c523616b9896419c9cef2b0f4f07e191d3580` | LoomLang at the base |
| `examples/10-pell-least-solution/answers.json` | `478564b02660000ca99b68934a0e3e93d4c8517f4b9b9aaca1529fc6d7d8c0df` | LoomLang at the base |
| `examples/10-pell-least-solution/input-1.json` | `1043e2f96fb1b131416307fcc51b69e27b3ffc58f9ae90f481787b6f51997031` | LoomLang at the base |
| `examples/10-pell-least-solution/input-2.json` | `170120d9868d740f263a2c48f5dd40ebf5b78e2c8530819f7b7e79c28d944cbf` | LoomLang at the base |
| `examples/10-pell-least-solution/program.json` | `9b9779c56f89f0f79fdb631a16e7d11fcf33f7a5feeee366b2b06c36399cd963` | LoomLang at the base |
| `reference/lean/E3-shelf/.gitignore` | `b34af236d1df9e39ed4f98fca51702530ce76bdee4e1a69512f6caed933c3374` | LoomLang at the base |
| `reference/lean/E3-shelf/README.md` | `79e3febe837e035bc9957cc00826cffbcd6b0a69b4a819d712051466ca0965be` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf.lean` | `44c2cf01498f793d30dcd0da81cbf13edcbb1c6d1ccb6fad909eb68f380dc418` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Code/Distance.lean` | `5feb8751119696f882dd7d63a55fff72124029698b07607473dc3ff344c65098` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Code/Program.lean` | `aa2672d4ed69209154b177674b3bfcc01c9af7d9f80b026ea2e0b89ef378d6fa` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Code/Proved.lean` | `5c1b36a0ddef86a0d92cd9d55dd8b266352a8f189c20e30d071c6c60127d3301` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Code/Reads.lean` | `1274a07d6749c589b86c4f1e15c6bc5f40582e5ca6e4ce12cd5ae80d6ccc94ce` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Difference.lean` | `30ea31017d88b0ae17baef8d23e687988e936a624716f5c419af508e38c8d875` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Double.lean` | `61d905bec545265b8e6d047cf8f771c85b2809ed2d7f813bde317a9c5285e5da` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Loops.lean` | `b4ec4cc0094ec21593f6fe9b780c82316a30bc3d0f788803733e7dc083223a6e` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Meaning.lean` | `4251cd94b93cfbadfe216ef6f0e863c30d7e37941b636a57352787ea22c5635a` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/Least.lean` | `8afd8207c2a9ba70116feade4da450a5935afe97633f263a9c4d376c3a7e3e42` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/LoopBridge.lean` | `7ff412048de4d226dd5c320cdabf57050adc1c1b6a1a0fb2465fba51f1a1bf27` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/Period.lean` | `d6dd9946a4469e894a50da5495a88291c5d89250135b2a032594a3cc94b1a4e9` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/Shelf10.lean` | `46f9f9af42f3ed4aec892fac69c66f16b7097fa97ddc5ce6f7589f8df547cb56` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/ShelfAudit.lean` | `4cfa5ad88b1ed5d5c77d55f4d0914a3ba293228d6e2c9fb2d61837ced3b1055f` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Pell/Values.lean` | `28e3187f9c8aa5efe4ee292237ff15e52d65e173b39ba2f6bcfbe053d747f23b` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Planar/Program.lean` | `c82d1769dc720329412aa41d204e2491d44e7eb2ce0ddf9c2cc6166fac5615e8` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Planar/Proved.lean` | `40a2702f788de013f88f6bd42b041c4c5eca18470bf5c9825a5a67e0d7df40f5` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Planar/Reads.lean` | `8ebb212ea636228536b39818b4f458ffdb695b943b1447611d768b38c8e75291` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Planar/Rotation.lean` | `cb97d1768621ea429e46fc687ead5d89d1a510ab461fa52097b6b8aaa4ada930` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Prime/Arithmetic.lean` | `71272390ac8a2c50c37c3677babe9541b8c9683915fdef03656c94ec86fe4ca1` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Prime/Lucas.lean` | `d48d3a2de16c58543fe1f3ec4cf83d183e716d4e57cc4e152ec0fdd5b1568d4b` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Prime/Program.lean` | `0dde84f1ad3d28ac1a5e2bfb48bf5fce8f1c4e8bbcad5122f4023bfae1c40104` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Prime/Proved.lean` | `274020557ad8fdb827e8dde36d9d80a4ea6197b407f23a40a4391436981d223b` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Prime/Tree.lean` | `4ba7a0b17bafde6d80e93943253f68eefff51db4d40da78c861de700929702a0` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/ProofTools.lean` | `f87c86be4e2f812141c1a7c54e916324708dedaa80ca86efdeb85c364f4ba063` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Proved.lean` | `8693ecf2c2fbbcb9eb3324f30ee3b94dc4ffc9ae5e0f4746dc6e4f0be93d5066` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Reading.lean` | `48acf5e479454c0d1e3e1793ec0c38eee845b0c04d4e96865c386b6f34e57fdc` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Arrays.lean` | `98f173d3a06976d2f7386059e9dc400f46502ad3c5167e2c65090a04dd961de5` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Certificate.lean` | `5859d93a0de507ac8a4d1a393a5359ffd563508ac8cc85bc5d788db4ae2c740a` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Encoding.lean` | `acfbff6284457d27d169fedb00eedb0d5c5cba30c5c58213bc418b6becac360d` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Finite.lean` | `7016dadb464fa69f90a34d6857d8c63e8503562367a893efea049fa6fbe6079f` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/FiniteSound.lean` | `04d180398ab50166c78a38714501112896c6184ae73a3e15c3d33e96e53fb1a8` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Follow.lean` | `4ae4ec2259fb36c86477fe2685c6720c15754d512219ad5108b5e54543eff881` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/GraphMath.lean` | `ab3b0e14c75c8e6946944f0248405a354b4ec017e1c5834b35be6665f6aaee78` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/GraphOther.lean` | `2f25ead3a47d755fe2b576cf9652ee1b15f7eabed1d7118776636920d05afe81` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Guard.lean` | `6f4fff58dcd95f09c043c01a78bb88470281336b8df5f83e09501a03c457e37f` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Helpers.lean` | `3f64146a952a805cdfd4bd16bcd080e1571af9f1e9e8b1c3256f221e80b19a15` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Join.lean` | `a2b39c04aadee51aebdc5a31c87cd82d5802c9d9d5bcf5281b72f66ed32f2234` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/LocalEdge.lean` | `ae12107d5c124e947d6896c8ae39b398c5a9e26deb82ae213a0ec6917dd0e27b` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Negative.lean` | `06ddd6e4f3d81243978c9b4ebb0172cc16035c9f5ee6c0407e884b8c2ec6354a` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/NegativeSound.lean` | `55c22f4357d5de1154d20219182c49ea98d57f8cadb133dff519a19c94bc1552` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/NoPath.lean` | `fbb2abc954b5e7be3b80bceaa5c03ed023b3da9f184c2ed003819a69464f249e` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/NoPathSound.lean` | `bb32fc0057feb5898757a17267ebc4fb8d7c87c37fc23fe5c3d71618d1653f27` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Outer.lean` | `7e89e627850a9d06801801374b5669700149c0d913cfc21d8548316c9557f5aa` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/ShortestShelf.lean` | `a6b4246a55a681b783551f57486412447572ef17bb21ff7dc1ef1e0456549faf` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/Trichotomy.lean` | `93a3eb95ef03223b1ac1350da99e4fc4a79db66e759fcaaf7e7bfc1e736e0954` | LoomLang at the base |
| `reference/lean/E3-shelf/Shelf/Walk/WalkMath.lean` | `235e54239071a84a0cec2fc2ce2e45c0f94c848b133e9655f9dfe1a00956aacc` | LoomLang at the base |
| `reference/lean/E3-shelf/checks/Audit.lean` | `8d90a825502f372be9ad7a29ad282e8c610549db913bd60fc56b95bbf79033e4` | LoomLang at the base |
| `reference/lean/E3-shelf/checks/check.py` | `5d6995352ec9074b134182ea0e175c38e5702e38f757777b8304b72b8cc9b461` | LoomLang at the base |
| `reference/lean/E3-shelf/lake-manifest.json` | `fde4aa5e27bbbf0f5fe436d34c6bbe4b2dfaad9155ae79322a8efd2ac163f127` | LoomLang at the base |
| `reference/lean/E3-shelf/lakefile.toml` | `0c688893dfa7740ddff0c965cfa6f9a8b01015cff174d2f690e0c242e2366bc7` | LoomLang at the base |
| `reference/lean/E3-shelf/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `.gitattributes` | `da15ebb571ee1954188b1e6234f8ae4b8efb95005138024bd62c4c5cca83008c` | LoomLang at the base |
| `compiler/m2/a1_compare.py` | `53c5aac9b8a19bd7efe40676ff7e52bc0864902cd5e941d898c5d20184b24802` | LoomLang at the base |
| `compiler/m2/development/a1_deep.json` | `4024ad5cdb916ecb768df541e2f93efb10d80d1832a83b90f412fb7e576ff347` | LoomLang at the base |
| `compiler/m2/development/a1_deep.py` | `2976066361b81c074ab9ba613e7aa82c53611390b63070c469d41f121cde15d8` | LoomLang at the base |
| `compiler/m2/development/a1_frames.py` | `bda964a445a0257081c52a6ade3f2cf03973147619849435641fae2aa3089420` | LoomLang at the base |
| `compiler/m2/development/a4_compared.json` | `ffc1b0e1726c02101ff16dafb5be4d50a4111813502fe1b7e9404fae00926b70` | LoomLang at the base |
| `compiler/m2/development/a4_compared.py` | `d44257ee8b62c1d7ff36fa48abadf86df0081d637acaf494e1a0ed81cbaf6c29` | LoomLang at the base |
| `compiler/m2/development/a4_descriptor.py` | `8c3a2f871e7a065956a53d4fa28e7bdd992a834f9086c803b8cffcea8d0a4dab` | LoomLang at the base |
| `compiler/m2/development/a4_ends.json` | `afb4e443752e96794680d92d8bbb8b9b4b55c5a82f2b2ef25588814936fe01b7` | LoomLang at the base |
| `compiler/m2/development/a4_ends.py` | `9315d8e37b28b30bac2c5c6479886a87efd8230c2077943e4e892fedaf05d7aa` | LoomLang at the base |
| `compiler/m2/development/a4_set.json` | `5d6f00623fe69539ee1b4bbe7b58b2ae4830f1148301c952c06338f49cc02559` | LoomLang at the base |
| `compiler/m2/development/a4_set.py` | `18ad7e13e73117d16228bc49ed65e79f42a3f948cc4b2cd6398d8358015ab97f` | LoomLang at the base |
| `compiler/m2/development/plan_runs.py` | `d12788e3b11428d7682efc7e5af4ae4d30a736661afa200f9f05dcba06c2b20d` | LoomLang at the base |
| `compiler/m2/development/profile_names.json` | `c93a850c1b1ad0d7aed92f5e59d9bfeecfb48c882000f378c798c25e0305329a` | LoomLang at the base |
| `compiler/m2/development/stream_compare.py` | `2b0e90500da599d94646c0099e8636158c2d99ef90b3b13fb4116b28df8cb672` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.json` | `3c24ecdcea05498509b4a3cffb3c93375a8381d365ec62cd4c096ec30d8a5efa` | LoomLang at the base |
| `compiler/m2/development/stream_compare_test.py` | `65c67f93f20ae70f82cde2a3e42ee907c0dd2e0e61444a251264bcfc111a67ae` | LoomLang at the base |
| `compiler/m2/development/stream_reference.py` | `d437cc3d96fdf4320937c69c6b641da9da87077943f5136bc7d130dcd6054dea` | LoomLang at the base |
| `compiler/m2/editions/E4/DIVISION-PRICE.md` | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` | LoomLang at the base |
| `compiler/m2/editions/E4/EDITION.md` | `f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d` | LoomLang at the base |
| `compiler/m2/editions/E4/MEMBERS.md` | `2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c` | LoomLang at the base |
| `compiler/m2/editions/E4/WORDS.md` | `f474b4aed9768679daa1783135d6d32668abd4553114c693bd4c4d7a6d25b7a3` | LoomLang at the base |
| `compiler/m2/editions/E4/checks.json` | `c350124aac464d1b6e79d8e7b21ab585c3f330826fde8ec68bda5c3dcb4f654f` | LoomLang at the base |
| `compiler/m2/editions/E4/descriptor.json` | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/KEYS.tsv` | `a5fb5c5ae2bd4bdb54ffa686b9a1f20d2da35af1cf85209428037c9a20154d70` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/README.md` | `1833206acaf298a3b69a8961dc9ef46d0f0ddccf23c84400a241a71dfc93b754` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/SET.tsv` | `79f49ff85beb7c595868e63b4024359494b15ddd6e4a7f95fdeeda06f802bc32` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/SHA256SUMS` | `0a681d84b911821461c73f33bf75b4cbf7c04ace1b1e81a289cb02fe1112ed18` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/expected.tsv` | `8500043343f7ca2bdb53dff8b1389b8be742cc2bd934bffe18788161b8ab17b2` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/run.py` | `e6e0dc356da4900b7f16c43a27101ef83293fd684185ebeafd8c41d57aed9965` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/run_test.py` | `4088e5aa7be8baea83695c8c45d860c6d2ed4fabc317088280eb440619d6f57a` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/starts.jsonl` | `dcdc2893adf19279eccaf5e978396340fc1924edccae3138acff575145f544f0` | LoomLang at the base |
| `compiler/m2/integration/p2_e4_test.py` | `e12d8f42b9e5f86d4fb041a980050d98c510a193833437928b16103667f282a6` | LoomLang at the base |
| `compiler/m2/integration/p2_gate.py` | `c0939be8fe9611cf731c32f8bf0d1b8b967fcd5aee87bb39a7da3503fca85d90` | LoomLang at the base |
| `compiler/m2/integration/p2_gate_test.py` | `f474839b33126f03d9f087acea501af50c26cc76923f87b82ab316e4bea68f6b` | LoomLang at the base |
| `compiler/m2/integration/p2_receive.py` | `780d899fa36af1c85ee158479b8d4c7232c4d2b5c8f234c790c724f29bc8d9b5` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3.py` | `5a23d5d43ac0f4214f8c2857ee35b90e0c36b97957d75e5cab684b96b9922a87` | LoomLang at the base |
| `compiler/m2/integration/p2_receive_e3_test.py` | `b09ce1f03a48120a8047724f3841ea5e7f5519070f7dc1aae9323bfc700d9620` | LoomLang at the base |
| `compiler/m2/integration/p2_resolve.py` | `5e7e14295327cfe5fb1de038af7087c50b21e69052e3a2cdad2d5b17424e8ba5` | LoomLang at the base |
| `compiler/m2/integration/p2_runs.py` | `47f114f691670fb03babda9479a2dc1cccfe27158fd3cda37c2e454a7b3c07d5` | LoomLang at the base |
| `compiler/m2/integration/p2_verify.py` | `ceb0a719b4d0191079769a1fdda38b9516fdaa0da54e38b18d644607cf9ef4df` | LoomLang at the base |
| `compiler/m2/machine/a1_bundle.py` | `1b2c71441e93332bfe50e28a9842319a361f22f03656069072f21b253635f856` | LoomLang at the base |
| `compiler/m2/machine/a1_emit.py` | `b7b896872880e0120db5ac53cd36831390f03c51be1fbf5e537890379313f9af` | LoomLang at the base |
| `compiler/m2/machine/a2_export.py` | `72495cac0d48a9e0016f54fffdf3d69582a9af6cc43611a793d76def85354ac8` | LoomLang at the base |
| `compiler/m2/machine/a2_subject.py` | `d76228b13bb3160235b6ae93e72620e6aebfd72cfea6de945139ef6ce6ce277b` | LoomLang at the base |
| `compiler/m2/machine/arms.py` | `743d746bcfeafa9d345d851601dbc259e1b3c2749097fae1cb934f8c1afb6767` | LoomLang at the base |
| `compiler/m2/machine/calls.py` | `771dbfbe8b61a392765b801230db2ab246ba65054fd2f968a6d6610a0d8688d9` | LoomLang at the base |
| `compiler/m2/machine/check_image.py` | `d351aa3751dab53eaba25c9ccba510d2150b7728f52e02cdb2dcc7556eeee94f` | LoomLang at the base |
| `compiler/m2/machine/choices.py` | `13f14d691b491a9fc37ff45c8be41369f2a8e9351e169cc347c81cd275ca4da9` | LoomLang at the base |
| `compiler/m2/runtime/a1.h` | `07cc84c983d9cafc48e204969de1d51853b3a56a8acc72c66bbdaa6fc7a6f247` | LoomLang at the base |
| `compiler/m2/runtime/a1_analysis.h` | `3f6b79d3de4ddcef2be29489058df2c148740904a7ea692e46f76ba05cc30a53` | LoomLang at the base |
| `compiler/m2/runtime/a1_order.h` | `2986f2e82bf1ea475146c567b19e951b092c76e613d62eebc547c01265b00792` | LoomLang at the base |
| `compiler/m2/runtime/a1_records.c` | `3f165bcdf840d29e4f50a6b5dfb7ec26422cecfc7e4b7089b5f3209753f51ef0` | LoomLang at the base |
| `compiler/m2/runtime/a1_rules.h` | `cdb22b704c6aa369e698a9683ceb04a79d655b11b37c404491bd4d2738601436` | LoomLang at the base |
| `compiler/m2/runtime/a1_runtime.c` | `aade5b7fee52df9aab33d81d23d96899a59ade79d58c26f9f8407d2cec7921e2` | LoomLang at the base |
| `compiler/m2/runtime/a4_event.h` | `d58083eee8ededf1278d089a0b5bf88bb4bdf532397c5fc4c4b0d711310269c7` | LoomLang at the base |
| `compiler/m2/runtime/a4_nat.c` | `9ec7a1ed4e98b056ffaf1e8aa692c7072cd90e21506544a9d9e01dfd0e231461` | LoomLang at the base |
| `compiler/m2/runtime/a4_nat.h` | `d9434308d62b9933e7e9b6b41a8a292e7cbd41fff2b2e2e41f2d0e34222575b3` | LoomLang at the base |
| `compiler/m2/editions/E1/EDITION.md` | `ea9e8dd5f67f603287ecf5ea66e919945d56fbbce65f26cdaae63c6a38441606` | LoomLang at the base |
| `compiler/m2/CONFORMANCE.md` | `f5dde23886d5bf29a990dd06f6951a7f9def0e399552203f9aa3602098f7c701` | LoomLang at the base |
| `reference/lean/E4/.gitignore` | `856a5174b618316ee15f3251a2dee366763c410b453bf1a2897607bb3473dfee` | LoomLang at the base |
| `reference/lean/E4/Borrow.lean` | `07b77e5a5ad285a5565eaa46106190aacda946a87354b878bb0f406713a085b1` | LoomLang at the base |
| `reference/lean/E4/E4run.lean` | `7f0695f4a0603a078934be8694b45989597d83c81ae8bdd3fda8e995e36f4746` | LoomLang at the base |
| `reference/lean/E4/LoomE4.lean` | `339ef0684fefcd0575851f702dd6268ec5f7f216029bc52579c6ef666c9c77c4` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Admission.lean` | `504626259c8669b270516c99bb49a334ea12afd3dce8962ad21c18b9e4f88174` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Allowance.lean` | `445318064fac8bcec882bde8290b4dd7b8a72a76c769daebbae1a13be926418c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Checks.lean` | `1f9ab6aeb405176bac3d8a704eee666381a1385c4dc0f64d1cccbbc42afaa5ef` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Checks4.lean` | `1e705b5f46ac99058a4e3aad16ade617ba960ea465df3759e488c6315cdbcce7` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Decode.lean` | `c3a0c6a5e8d1fae1d58f500bb9f3c887db403b40f2439b066dff413ee587d330` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Digits.lean` | `a6b5474b8c1459839cf95ee02f298b8e5fd9cfc5c3fdef48360b9f019663dde3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/DivisionRange.lean` | `2e096c65e2aff821bd70ccafd3a164dd67589ec237c90ea66f9ec807bf064cce` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Entry.lean` | `6d62787e7b3da2c76b976fecaec066432e592ca05512df65e98083666a28c5d1` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Real.lean` | `4d221e3ce0a28b6d9f99e43a036e288e5dae9efb75acbd4321fdd55c885a9b84` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Record.lean` | `4abfab5920acb764153ba12762910d1ac54f40a0298a549d613853e660dcdd7f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Same.lean` | `a8d6b8564d0f8a93f435180e1f58d37873ebe969dd333e8fa25250a948ebfd57` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Edition3/Text.lean` | `2492ec3be4bbd5386e53c11a95d7acdd864e847f2eb69b2e9a1d1b851e055eff` | LoomLang at the base |
| `reference/lean/E4/LoomE4/LongDivision.lean` | `a37ff5606031eea9b4598c705f32337682004d9380a67af2bb8e464b71015a78` | LoomLang at the base |
| `reference/lean/E4/LoomE4/LongProduct.lean` | `aefa992047386f3f9043544e58dd346d94f32c2329557cd5e126c2d2e1a6185b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Compare.lean` | `cfbd42ebca578956e80df7385fa4354332121e00174d4f493883507459e660b7` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Count.lean` | `2cbf9bc7b2e59a86f178b8030d4743e8bbc21e64c3ea09118c441bc892905071` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Faithful.lean` | `87f2a851b2d2de8c42567d582cf2119d82a27e3e28fa71496468ae02db425a44` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Invariant.lean` | `b302f0801a4554abc5df43844bc14aaabda22c90b519f90db08c52cff46dce40` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Memory.lean` | `1a16b79e7dda3d3ed2daf97e53510a7665de92630aabd54434727ee93234c37d` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Named.lean` | `8501ff594d274ddfdf1b040a2ecbb366f1d66bd3924002d10ef168daa0680775` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Old.lean` | `27b4d883e5548a6d992f7a7c6c0e7ab7d541e93409824f2be23afafb0ef21768` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Paid.lean` | `cc7467e14f1f5c3fd2fdbbd703b8a9b063cb60e200e4685682052742de75525e` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Run.lean` | `eefec88d8c676d61be5ab146e6715059ef355b9f9ce787577bb3a25e594cab65` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Names/Translate.lean` | `cb9c42b63757a3ddca51a5b5366a51018323d331f2b6e85a7f8055871e36cfcd` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Price.lean` | `1e93649894bca38811ac79aaf866232e2c83d33096295ed5d95f45c22c3b3a0f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Program.lean` | `b462f27bd9ced317306530d3ffce8142dd9b3e89276e8cf46bf109597b3233d3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Edges.lean` | `a352255eaa3d1c383c32b82650afcf8670742f186ec948ec244739a12ddb74c4` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Euclid.lean` | `420e5a8a8e7fa930f2218f96a5ba8d2ce173c53ec61b8715b2b7f7a495e97960` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Gcd.lean` | `f91efd7886045354fb66e31794e987f199f106ce3c73d4da9197797e8397c18a` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Halves.lean` | `0b39641dd4812bd1f264c8fd955332a804dad2e60746b78c51d9f6b056c609b3` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Lemmas.lean` | `f29e00ddd33e741dc064acfeb2b4e2ebc0e8cd226ac5189f08a5b02ee37ccb16` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Loop.lean` | `37ac2c435de592c04b65f432220acf7ed5112363c71c43841241c1ab354ceb5b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Parity.lean` | `311fe20255227162ee5a7e6822fcbb639239814151863d232604823746a4894f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/ParityWrong.lean` | `232eddf0ca42ab2fba01049d6aa82da6d69e7c6cdcdf3713348385145daf718c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Search.lean` | `4185c595af0c116dc0daefa13a2e8fa302155ea447312ec6f0a67cabaf515973` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/Sum.lean` | `2f4be03f5f714339c3ced6c48913c6bd8413daa232865d391eede86084d00c2c` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSum.lean` | `bc0d28506b60688e68a819eecdf1811924950eee826b2d3d9eae25208aa9fc4b` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSumLoop.lean` | `a2edc9770ff0314a54db0e7acd4feea7c8f8539d13270ff33f82e4f223b47a0e` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Programs/TupleSumWrong.lean` | `fb7580dd9aaf2b8d6b6ba7b4a95034ff93f13e1e158d5a159dee77dc7dde7705` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Refused.lean` | `6071d47d11eff5b11902db2181711e8317f1671821a8ba05781d4d54ed1fa0ff` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Rules.lean` | `e2dcea782787fd8cf543e82c25f2b9f4ebbf2992588d91a6afcb2ef43d2b994f` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Run.lean` | `33b03a17072dc6fc1622289346643dbfb8623b987c2d73567886ca2bba75f3f9` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Steps.lean` | `27e3059d2fc4c31e6185faf4773cb147cdac79897fc5773935f76d40c92b91ca` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Total.lean` | `9a5540b7bad67aa43ee97a51cb317573270b7bfe20a7c049c391343c91c46ea8` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Value.lean` | `8219cd5b8a0f39c9b02f9bef206aed39502bdae3bb784e10aa5156426a389528` | LoomLang at the base |
| `reference/lean/E4/LoomE4/Width.lean` | `d71aaf696ca5d0a9e6a1b59ffb62d05e216d7d9b24600c2c17d9ac2eeb0f5d80` | LoomLang at the base |
| `reference/lean/E4/OPERATIONS.md` | `2b7d8128ff809db199e89f2481a43aee86a30592c7ac74c92adbc03ce239f843` | LoomLang at the base |
| `reference/lean/E4/README.md` | `c31a7dd604550fa9b8a91547b5263fa7629d30823f7013b39ec73276d90972ee` | LoomLang at the base |
| `reference/lean/E4/THEOREMS.md` | `7c5814239cb16ff9e1d63419a5be01cab073aed15b5a394cd25d509c4805648d` | LoomLang at the base |
| `reference/lean/E4/Whole.lean` | `a3f6653d465c918cbff9394d0909071a960f7d090406688daee3a962a59f513f` | LoomLang at the base |
| `reference/lean/E4/checks/Audit.lean` | `e6a45312c6d165628a5dc427eab9853e087b09c1d71d07c196b6ce3a46dbbdaf` | LoomLang at the base |
| `reference/lean/E4/checks/Beside.lean` | `a9e46b8ce49dc0eb1c7d82ed876b4b0f1bf7b669acced6424430c5c1b1b852d8` | LoomLang at the base |
| `reference/lean/E4/checks/Statements.lean` | `cb2c8977bce042b3c938a22920bf4ffe7a21676ff2d1f1b4c5e896e94a0eed70` | LoomLang at the base |
| `reference/lean/E4/checks/beside.txt` | `1001bf3ea311a34e27ba79bc1a7fb5634ac15fef074ec8fab9405891dc8eb5e5` | LoomLang at the base |
| `reference/lean/E4/checks/build.py` | `6634cfb228a7360deaddd539f3c1b248a93e1b4e596a64c855f888391d5d423a` | LoomLang at the base |
| `reference/lean/E4/checks/compare.py` | `ffa7ede112868c0c09ea959e08bb0a100c171a6d9517343652ad4d9a048ad7dc` | LoomLang at the base |
| `reference/lean/E4/checks/edition3.py` | `a09485cb8bb31468f399e83d485ec9288bbbee8f461d9d7b4d1ef0a82b2bc846` | LoomLang at the base |
| `reference/lean/E4/checks/edition3.txt` | `2e1d9c43c55f07b8d13a0e31f38234d6763f52cd334279278f6246db3188981f` | LoomLang at the base |
| `reference/lean/E4/checks/faults.py` | `97a36459a4e71b65a294687488995d6e126710135927eb3f878a1f5e85e49a13` | LoomLang at the base |
| `reference/lean/E4/checks/later-digits.jsonl` | `acba5c3d22675185655f55e3d2ec94abcfd6723b8074aa978b4c3472b67da665` | LoomLang at the base |
| `reference/lean/E4/checks/later-expected.jsonl` | `0d4c422140f8bf6cbd4bc72130596c027ee8f187cce17aeb25e1f4a1e8391b10` | LoomLang at the base |
| `reference/lean/E4/checks/later.jsonl` | `96b440f6e607532bd83e7ea0afa18688e0df3a6547a80ad2c33c4d7a10f2d1b8` | LoomLang at the base |
| `reference/lean/E4/checks/later.py` | `cc0b294edf47a10396006f1c61618f538c19a589286c489759d17ea8e03833ab` | LoomLang at the base |
| `reference/lean/E4/checks/pins.json` | `e8e3de09284b214b729d7bef801cd7bbd84d358b6f41c149851ae07ee7c6f0f3` | LoomLang at the base |
| `reference/lean/E4/checks/pins.py` | `b5ce306efec28531e29bc8df63a3f7e2223348caacb52459a87b575462de2e0f` | LoomLang at the base |
| `reference/lean/E4/checks/quotes.py` | `26fbfe1e8c596783250873ffd1cc7ab35b7b0fb71164c25dec30538f1e33ed7b` | LoomLang at the base |
| `reference/lean/E4/checks/statements.txt` | `23be196b38e4ff1313ae5f5a9e3f4e9d6cfc343ae1eb9ac2c38d713c4447c414` | LoomLang at the base |
| `reference/lean/E4/checks/testset.py` | `5aa67ba2d2ae43a885db8366aede7457ff2f4d55ab9236e0dc4f056203bf0bbe` | LoomLang at the base |
| `reference/lean/E4/lake-manifest.json` | `2238a90bb735ec6ffc6c223310639ad793eff20066db07c46199d6e57cd01339` | LoomLang at the base |
| `reference/lean/E4/lakefile.toml` | `dfaa70fd4c9d1fa08c06aed4691c56e3f8ed70e2a3e2b850f9d8997471a14562` | LoomLang at the base |
| `reference/lean/E4/lean-toolchain` | `8733782dc070a99b312039cda424f601b80f3be6f6f512627da5ba25adc27632` | LoomLang at the base |
| `compiler/m2/editions/E4/tests/records.jsonl.xz` | `692141cbfefcd5aa12603dccf312fc7260403ba4b7bb68f475ea7c9359636895` | LoomLang at the base |
| `examples/01-add-and-budget/README.md` | `f831137769a03237550c38fc0ddc9cd2a40feebad44e91d0c66d6eec90fa6cda` | LoomLang at the base |
| `examples/01-add-and-budget/answers.json` | `6e8413830763f7046007ea8b01c9643ce4a7ab2df1b25ceb27c14e691862af2c` | LoomLang at the base |
| `examples/01-add-and-budget/input-1.json` | `03d58d25bd91c1a99eb1c94b6506131521d597dd2ecea3a893624005c0938f2b` | LoomLang at the base |
| `examples/01-add-and-budget/input-2.json` | `0eac27d03ae0d0efded037c60ec45750e7985d5f6e085d6d93faaf02581fe50d` | LoomLang at the base |
| `examples/01-add-and-budget/program.json` | `e8efcc5e3bfdddfa9f61f646c356cf286a80195b494db793a31c3573a805ed76` | LoomLang at the base |
| `examples/02-larger-number/README.md` | `1518d8bdffc0e4e78addc88d1c517acbab55ab2d56a6a80c8a92e1f7b5aace7a` | LoomLang at the base |
| `examples/02-larger-number/answers.json` | `b30546ff89576dbb26fb12174a687ad1856dc9cd3461e638bf0709a998872461` | LoomLang at the base |
| `examples/02-larger-number/input-1.json` | `b81d20b0dac54d55aef25a722de9066a461f09704685e86f80bb32066a0dce14` | LoomLang at the base |
| `examples/02-larger-number/input-2.json` | `17fbe21ee3ec7204161c5761f1f73b42d65a2d8064480de997b9bcc65b023b10` | LoomLang at the base |
| `examples/02-larger-number/program.json` | `d58eaf2545ca3e0ab6faa4e2ca3293b47e8a9402f622dbfdfef430a44745b6e0` | LoomLang at the base |
| `examples/03-recursive-sum/README.md` | `3298a89190912db8c89b3a2076ec157c93c59ff4c8d019ce248e9dd823fe1d66` | LoomLang at the base |
| `examples/03-recursive-sum/answers.json` | `bdd784b389f16313201332b4b1055b9ba0333b5361fe3419eb555a1168d280d5` | LoomLang at the base |
| `examples/03-recursive-sum/input-1.json` | `592e97fda33ac26b4007e8d96abbd74f93d011fe9280c4bb1bb5337871df8f60` | LoomLang at the base |
| `examples/03-recursive-sum/input-2.json` | `1ef507c898a3fc3e0354d9229f29b27a99000b3c756f0d2b57f910fe814b7914` | LoomLang at the base |
| `examples/03-recursive-sum/program.json` | `d0ea1c4129890a88a489e905957acea30682fbcfd65996342a003b953ce29c40` | LoomLang at the base |
| `examples/04-tuple-sum/README.md` | `bace3a65d20fe714cbb2f3d0e00fb355bb714a084b81867a6d2b2e3055721224` | LoomLang at the base |
| `examples/04-tuple-sum/answers.json` | `2dc9082c1d7e84bc37a8f8af37f65ffc997efbf1e7d3e0bfcaa56f13239e5454` | LoomLang at the base |
| `examples/04-tuple-sum/input-1.json` | `2d2a94ae7325edfc183e2a444bb763114c91f82c2313377692967235e0ac2a2d` | LoomLang at the base |
| `examples/04-tuple-sum/input-2.json` | `e70c09c820063357da98010ff79615802c2ca370e10b0acc9f1a8ecb39247f3c` | LoomLang at the base |
| `examples/04-tuple-sum/program.json` | `c31ac5645db392dd7be2f531c84053a834ddcb2397c4715e025f53ae9f4cf838` | LoomLang at the base |
| `examples/05-first-rule/README.md` | `835ffb45e4ead993d4255eb6b77b01deb548421662c55984b14a9662c2994f0c` | LoomLang at the base |
| `examples/05-first-rule/answers.json` | `974c31f42e400d8a9fa11c9cbf6ca577a168af10f3b8b3c3912966f9b1cf7cf9` | LoomLang at the base |
| `examples/05-first-rule/input-1.json` | `48f592deb5494e2101c8273a592ffedba8907c1ffb5e4df7df79e56675295ee5` | LoomLang at the base |
| `examples/05-first-rule/input-2.json` | `eed9aef4f8c405189fd9028a98c3ab27d6fb966ef21421f59db2ce9da009bb85` | LoomLang at the base |
| `examples/05-first-rule/program.json` | `387cfb8d9a0658ee680c6af0d3b988029bd3fbb3216d58a33009cc42d1173536` | LoomLang at the base |
| `examples/06-check-a-double/README.md` | `1999ee3a697331179921a204404c9cee43cb7b2963721abe3cb016b94f92a055` | LoomLang at the base |
| `examples/06-check-a-double/answers.json` | `8deec97e0de1f6c806f81f32151f1a8b721fe4fea00f0f1d7d4c8358aa14a712` | LoomLang at the base |
| `examples/06-check-a-double/input-1.json` | `2e56a09aaa983e7dfd2e88bfa9308cceb60cc96eacd9519280e400f1338bf13d` | LoomLang at the base |
| `examples/06-check-a-double/input-2.json` | `52156ec2e2f836c4385dfb66c35c207c3bafc14a6866ea72771533318ccec52d` | LoomLang at the base |
| `examples/06-check-a-double/program.json` | `65bd9a8baf2218556d93c015e39999276471d29bf61a367f11eee94e5b665468` | LoomLang at the base |
| `examples/07-exact-difference/README.md` | `252d96a156515dbb78f648aec1caee143c5dd4901878746172932e55995d141f` | LoomLang at the base |
| `examples/07-exact-difference/answers.json` | `0b57b84f2687b07372c02cc1a8e991f4634f504fbc7f34fc68a94747c1b15d65` | LoomLang at the base |
| `examples/07-exact-difference/input-1.json` | `74b93bb65c0ac6de5d46fcd2d5d7cb882e448265eefea1b6495db60322f69e4b` | LoomLang at the base |
| `examples/07-exact-difference/input-2.json` | `81a173a80c2f3770018493fe1208b53223da67d4b578db212ae2b8a2764dbf2c` | LoomLang at the base |
| `examples/07-exact-difference/program.json` | `ace28d4c6c9148d6f5ae1d5b65c089f28cfacb8ae2a40f1b142836c7a13eced9` | LoomLang at the base |
| `examples/08-prime-proof-tree/README.md` | `8b51231b4f5ec40dc8c77dd4788bafc9025d71f775483b285a0220fa879df8ab` | LoomLang at the base |
| `examples/08-prime-proof-tree/answers.json` | `19a2d68ba4460333cdc38b07361cb8608ba92ba4e4bca9ad59f17d887dd509e4` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-1.json` | `d38891e8a01a7172f7d89279296051be638762f54839792ebc4e967118676102` | LoomLang at the base |
| `examples/08-prime-proof-tree/input-2.json` | `2715e6718fcc55a09de00d7c432217216097f91786bdc70c3223e019b8b614dc` | LoomLang at the base |
| `examples/08-prime-proof-tree/program.json` | `adea129385bf4533a03345c9d562f4dadf60c1c510e0c8c33280a809f1ccfd5c` | LoomLang at the base |
| `examples/11-planar-triangle/README.md` | `373ce578a49efbf67b8a084dfd99d897819c6d0a9a2724d78d92e6a2b01349f7` | LoomLang at the base |
| `examples/11-planar-triangle/answers.json` | `be347a69bd9a3b8eb6def1f59e23f8bf118d06f7b8d1f434a269da71eeec1b4d` | LoomLang at the base |
| `examples/11-planar-triangle/input-1.json` | `9d945226e12233af70aff2a39b2b6781cb2a17e2b8e726926b1896c947a9383f` | LoomLang at the base |
| `examples/11-planar-triangle/input-2.json` | `3dd16cb4aff3898557f832c5ba724c0c5f27d8bd72e4656711e8d5354d722e4c` | LoomLang at the base |
| `examples/11-planar-triangle/program.json` | `468b39531f802fae1ab26cf12bf0e3960bf02aacbc49eacade285959e3f093bf` | LoomLang at the base |
| `examples/12-irreducible-polynomial/README.md` | `ec8058558ab8a47d4fa5ccd445d2bc2ca173b3336c41ce8c3dbd440daf40f929` | LoomLang at the base |
| `examples/12-irreducible-polynomial/answers.json` | `b1ea606abddcf6ee1f03565dc37cacb2de998d9509d063071b2d4bf0b6f2fded` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-1.json` | `b460962ee6fbeb55b198f245e4bd1eb44541c6d53f372d79e9cd92d0902ce01c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/input-2.json` | `c661eeba27daa7d936d8f0f106acac1bfa209b01aaa75004ee65e9028e0b277c` | LoomLang at the base |
| `examples/12-irreducible-polynomial/program.json` | `16086566cfa0ddadef93c8da3528cf67cc61d2853a246b70ed7eff6fe62e62d5` | LoomLang at the base |
| `examples/13-code-distance/README.md` | `61c0c45f10a2c67c06d770af99095b03feb68184557d71a85c485c4e5491a036` | LoomLang at the base |
| `examples/13-code-distance/answers.json` | `ec7517acf29fd9325f9be0c76e3d987c1b4ca9085397f09c4295608443766550` | LoomLang at the base |
| `examples/13-code-distance/input-1.json` | `d9c335b705ca0c1681419ec737da3c4d9e83de881467437df0c5b31ef44f6107` | LoomLang at the base |
| `examples/13-code-distance/input-2.json` | `ab67fd7395ceab443d995369238cb7e0d678799135dbedeca9cd7379f9bf2dba` | LoomLang at the base |
| `examples/13-code-distance/program.json` | `239d4474990a1c6f1a7ae1bf42a051deead64f00053a3be404195f21d862c0b6` | LoomLang at the base |
| `examples/14-changing-table/README.md` | `bb17d72bb541a4d22fe5b96380757f47fe999afe536f9e29289ec8160d25f3dc` | LoomLang at the base |
| `examples/14-changing-table/answers.json` | `aa6cdbed8dde58670b601453730414d00f522482dab17a642eae127fec37989c` | LoomLang at the base |
| `examples/14-changing-table/input-1.json` | `c03877c2aeeb3535aea4f990592e2b8d25d49d4a113694f88f66e2f8e242e773` | LoomLang at the base |
| `examples/14-changing-table/input-2.json` | `d58903f0117b827a031f09aa450c21eddd00c240810e1081336f9331f1efe518` | LoomLang at the base |
| `examples/14-changing-table/program.json` | `5911fe0b0e3a46f98fc676aa6f4100934177e16e1727754a93bae98c27c9887e` | LoomLang at the base |
| `examples/15-divisible-by-three/README.md` | `8f7f93585129f54996682018f321fe8008e0eb49fe152ef03cb6bae7fa2400b4` | LoomLang at the base |
| `examples/15-divisible-by-three/answers.json` | `86a6cac8ea741e421241070be8f9b5d0fed67a1bbdd26660755f066b707bef94` | LoomLang at the base |
| `examples/15-divisible-by-three/input-1.json` | `b9320a2d559430d864cc66fb933e2e93d67baa4f93dfc63fab1fd6a76c6dc5ff` | LoomLang at the base |
| `examples/15-divisible-by-three/input-2.json` | `0bc73fa06a407bde100cdc936f2b6bd024df89309abd7e3524958e98154bf4ac` | LoomLang at the base |
| `examples/15-divisible-by-three/program.json` | `548d88d1e5240f223cdc0b11fe3f65e1b45dfb5d2cf3b67a1db623f727f74e99` | LoomLang at the base |
| `examples/README.md` | `6131ae9dce15a82ff65eae21f969de69b6788516001f10eec0456fc0d7eda111` | LoomLang at the base |
| `examples/catalogue.json` | `4bc99cd9fb4eac5ea995352e4bbc1feb59c3cc382821943e0d9bc1141b5ab785` | LoomLang at the base |
| `examples/run.py` | `ba6a3905d9f26f7f53649ab72b65f02a9290c4e62701493ae53797027b031599` | LoomLang at the base |
| `dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/OUTPUT_BINDINGS.json` | `e2bcc363a9095f7b83c33a69f53fda42e6e3297b931dcbe926126b17c77e83b6` | your workshop; your branch `dot/0302-a-workshop-on-your-machine` at `53f1845667a9658a2554350943732c97b142c5a7` |
| `dot-deliveries/2026-12-24-DOT-0673-ALWAYS-ENOUGH-FOR-08-AND-10/OUTPUT_BINDINGS.json` | `0c03c8bc3ecee38f692016d6bbc7eee94afda8e2e12e418959217defd612cd21` | your formulas; your branch `dot/0673-always-enough-for-08-and-10` at `8ef0447a0a917487895e861c38837df6d5703c21` |
| `dot-deliveries/2026-12-24-DOT-0668-ALWAYS-ENOUGH-FOR-20-WITH-EDITION-4/OUTPUT_BINDINGS.json` | `0276d5f37043b0a143a1d97cd5bde4d77ec475177acf465bba016d4c62c7b5f3` | the way for 20; your branch `dot/0668-always-enough-for-20-with-edition-4` at `ca475bb6abeba64757579c895fddc3c8eccc2eb1` |

Check each SHA-256 before use and say in REPORT.md how you got the files. No other source files. Label statements SOURCE, INFERENCE or PROPOSED, and mark what you didn't run as NOT RUN. Freeze what you expect before you run anything. Your checks run one at a time under a memory limit, with a stated bound; a bound that was reached is reported as such and never as a pass. Subagents are fine within the card.

**Do.**
1. 08: join your shorter arithmetic to the theorem that exists. One line for the page: from the number's width and the count of entries, nothing else to look up. How much is lost against the exact bound?
2. 10: from your conditional formula to a theorem about the program: which widths does the program check itself, and which must the formula read off the evidence? For right and wrong evidence.
3. If the refined formula is too long for a page, the best one that can be said in one line, and how far it lies above the price.
4. Runs with the evaluator at exactly the formula: at least 40 for each program, none may stop for lack.
5. The two sentences, each with an example by hand.

**Give.** Branch `dot/0676-the-grants-of-08-and-10-proved` from the base, holding only `dot-deliveries/2026-12-24-DOT-0676-THE-GRANTS-OF-08-AND-10-PROVED/`: REPORT.md with the verdict and its limits first, the two theorems or the place where they stop, the formulas, the runs, the sentences, logs and commands, HANDOFF.md with one line `Lessons:` and one line `New ideas:`, INPUT_BINDINGS.json, and OUTPUT_BINDINGS.json last. Nothing private in any of them. Then the done receipt.

**Review.** By a reader who had no part in this card. It gets the formula for 10 and works out what is enough for x² − 7y² = 1.
