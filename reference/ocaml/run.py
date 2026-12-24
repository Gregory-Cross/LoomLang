"""Build and run the Windows x64 OCaml increment 1 reference evaluator."""

import argparse
from collections import Counter
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from threading import Lock
import time


HERE = Path(__file__).resolve().parent
MODULES = ("nat", "json", "json_in", "probe_switch", "core", "resolved_graph", "arithmetic", "program", "admission", "driver")
INTERFACES = ("nat", "json", "json_in", "core", "resolved_graph", "arithmetic", "program", "admission")
OBSERVERS = ("ordinary", "trial-exact")
PROGRAM_OBSERVERS = ("ordinary", "linked-exact")
MINGW = Path("msys64/mingw64")
OCAML_BIN = Path("ocaml/bin")
STDLIB = Path("ocaml/lib/ocaml")
OPT = OCAML_BIN / "ocamlopt.opt.exe"
DEP = OCAML_BIN / "ocamldep.opt.exe"
GCC = MINGW / "bin/x86_64-w64-mingw32-gcc.exe"
COMPILE_FLAGS = ("-verbose", "-c")
LINK_FLAGS = ("-verbose", "-ccopt", "-v", "-ccopt", "-link", "-ccopt", "-v",
              "-ccopt", "-link", "-ccopt", "-Wl,--no-insert-timestamp,-t")
LOG_LIMIT = 8 << 20
STREAM_LIMIT = 8_000_000

# Each lock row gives SHA-256, byte count and a distribution-relative path.
TOOLCHAIN_LOCK = """\
be9b3cba24ef373e836e8cffad5fdfa763e199b322f4657ca37d3c3bdcead431 1971059 msys64/mingw64/bin/as.exe
28af7c96b3de562d11910b6b19398d454664ad6e5279442c65248ac03f0031f2 3301173 msys64/mingw64/bin/gcc.exe
e5f877e604846435aedd5b1dedf9b62fbde7cfe24b65625a3d6f0d8f76ff5f80 1932716 msys64/mingw64/bin/ld.exe
317a714680dd0706c4f56c06fe23a6a9af2a7703120066845c7fd4a4e8841a5d 141183 msys64/mingw64/bin/libasprintf-0.dll
d057f3ef0932f937093bcde39e478dce31f308406f999fa963c3614ed89d9498 42734 msys64/mingw64/bin/libcharset-1.dll
661f70dc19fde8c25bb56387b807b7a9ab7e532cf58fa8aeee078256c19d8980 149364 msys64/mingw64/bin/libgcc_s_seh-1.dll
37248cda33845e7c5c35a574e57da762dd0a8268f0270d179f30a33746809681 679747 msys64/mingw64/bin/libgmp-10.dll
9a667d5dc4ca5a49d1d5fdbfa83866e0e04fbab1c304b49b67951498159a8246 30824 msys64/mingw64/bin/libgmpxx-4.dll
587bd8c780e89f5d834c251accc6053f479713184c433e0f1bab898ee0aa3751 1141004 msys64/mingw64/bin/libiconv-2.dll
0537c3dd2378218508ebe3cc416d72a99ee2d24ae1c5525e23458f32544ef861 298731 msys64/mingw64/bin/libintl-8.dll
c00727a1d632a2c67fa90a06665c1759d73eb2d5137831986cafc014cbe2fa70 2331962 msys64/mingw64/bin/libisl-23.dll
3a1d4c692c7a2af929ae043a2c88903304b84917bd84ca46bf75bb5389b11be8 162742 msys64/mingw64/bin/libmpc-3.dll
ed5f7bdf777f0f6af00ba193ce4b04e12efa787245a946a631db736e49c0bb1a 715191 msys64/mingw64/bin/libmpfr-6.dll
b720a96289bcd6d9ec6f5f1f5612f1b1a523ce15d3ada20fe119791274cb512f 2659216 msys64/mingw64/bin/libstdc++-6.dll
98a4fea591385952cad1c532f4a92606358630976e9ede5fcf115ab945305a09 73020 msys64/mingw64/bin/libwinpthread-1.dll
b82cab3e02b60e664c19eb3459f6e6ca7f6165a727bbb18f48dee0474b42a920 148872 msys64/mingw64/bin/libz-1.dll
c574abadf7e95bd16ee4e96a3fb9dccb6106b65a958fae0e592a9c69895fe6d5 191257 msys64/mingw64/bin/libzlibwapi.dll
b95c223a9548a9ecf51377c962e0bc8f0c51eb0c6f67a296dbc885996f0dd40d 1218273 msys64/mingw64/bin/libzstd.dll
28af7c96b3de562d11910b6b19398d454664ad6e5279442c65248ac03f0031f2 3301173 msys64/mingw64/bin/x86_64-w64-mingw32-gcc.exe
72df18f3a7c8e9341c776a5a23c2dfb2524dbbf1f343c3012cb1178436535a29 191257 msys64/mingw64/bin/zlib1.dll
26491145fcd72c0be6d12f647ceffc59e04d7d6e1ad40f68888b5097c1fdea36 39374994 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/cc1.exe
5cde40b65e64cd6e3a0f2aa8a0d90860be6aa538f0b8f76db783b6bb79197daa 2350340 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/collect2.exe
3e9a96dab213b41c8f5993146d11d709d0d3ea0b4758746b588582cec3c6a35f 152088 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/liblto_plugin.dll
be9b3cba24ef373e836e8cffad5fdfa763e199b322f4657ca37d3c3bdcead431 1971059 msys64/mingw64/x86_64-w64-mingw32/bin/as.exe
e5f877e604846435aedd5b1dedf9b62fbde7cfe24b65625a3d6f0d8f76ff5f80 1932716 msys64/mingw64/x86_64-w64-mingw32/bin/ld.exe
d771998e92f643e3e2d4f57e48c38719c93ade8b722867b2720386e3400ad930 4504471 ocaml/bin/flexlink.exe
d771998e92f643e3e2d4f57e48c38719c93ade8b722867b2720386e3400ad930 4504471 ocaml/bin/flexlink.opt.exe
d29a92ee17c48d8c7fcf79f260038b6cbebf0d459a0a67582e359bf2decbe266 14238099 ocaml/bin/ocamldep.opt.exe
48887da046219b2aae67120da66f014b5f9c0eebd981fee50229ae3e5a6a06ae 17682795 ocaml/bin/ocamlopt.opt.exe
d4724be481f46ea7a7ea1b178ae694b8cb01ac84bd9f9ca5e22c570130aa7257 3659 ocaml/lib/ocaml/camlinternalFormat.cmi
413c53a69affcd2c55bd9033560651bc0856cd441abe53012a2dee068df53916 8870 ocaml/lib/ocaml/camlinternalFormat.cmx
01f6a0435e7d097f6c9d69382f6da36c5ac16e1157576cb6e111f5aa275da70b 8507 ocaml/lib/ocaml/camlinternalFormatBasics.cmi
3fed3f000d04525b7bc7c149da38dedd22384fa0485d2cb8242299a0e887e39f 341 ocaml/lib/ocaml/camlinternalFormatBasics.cmx
148813627c5f503ea611260b76f70012c5a4360eb15585c7f9aea2099116a590 552 ocaml/lib/ocaml/camlinternalLazy.cmi
dcc00cc92fa9d8e4a13584b123eb7fc2902aa26f5b42e6a6b448a728f8759d69 834 ocaml/lib/ocaml/camlinternalLazy.cmx
bcc99c8be737bb91a5224639e247b20a1d81cf144453c0fa83155e87b83d93d4 713 ocaml/lib/ocaml/camlinternalMod.cmi
83780ca58350800dbd653b1e2b2701147d064a6b39c394825839555cec933d63 861 ocaml/lib/ocaml/camlinternalMod.cmx
4fd04c19d35cf508277da74a2267651853904a4b51d5b143ce04b3b1be98c84f 3374 ocaml/lib/ocaml/camlinternalOO.cmi
171358c60c78dc54e6d79fadf041003dafb5b13d327897b9f89bdb83111230ab 7439 ocaml/lib/ocaml/camlinternalOO.cmx
3d4c91fdc81cd6f887f3f102a265ad29e08f72c947eac27e16b1d5610b45ab5f 1611 ocaml/lib/ocaml/flexdll/flexdll_initer_mingw64.o
f09fb5f2479d7e3b5b2bde6fb56fffea1cd395b4428808c71e0be553d7079dfa 13066 ocaml/lib/ocaml/flexdll/flexdll_mingw64.o
ab3b764192045a6fc47a515075706a72a8a8f6104c684c0ff6f4e71a2a0a08d2 2617716 ocaml/lib/ocaml/libasmrun.a
65683996a0f4b1e510f16e3a7bad151322dc77e8889982e0cb842829de1f5d25 2893334 ocaml/lib/ocaml/libasmrund.a
d5a08ba515e99e6a3b160abc959247c65817efa3cf9f11d6cd8ef6dc5f947aee 2734752 ocaml/lib/ocaml/libcamlrun.a
a5de6987105d91ac6eedf2ec3f3711fd0c6ef6139c49e326fabdedf464c2a33f 3061632 ocaml/lib/ocaml/libcamlrund.a
7e239723c279cbb030a7c694f936b5df2da829b6f3a73c229d6b5f3803b5b3e1 79888 ocaml/lib/ocaml/libcamlruntime_eventsbyt.a
71520e7f0f4f551b90438bec2140ba599d1c9c8fb36d7564933aa204448d9cce 79924 ocaml/lib/ocaml/libcamlruntime_eventsnat.a
dbf8c910d22ac007c8492771bd8f9e3e2a9f66bdad24fd7c9d63f64d86be3b14 28660 ocaml/lib/ocaml/libcamlstrbyt.a
7c9a909dfc2c7f8a1664f9fbb74ae3e1ae98f397d475b4052bdb6b1908730288 28692 ocaml/lib/ocaml/libcamlstrnat.a
ba399b7b8ad90bc5a8b2429a084e49cc3a08a14599c2ee5d709d9a7a1b6d6dc4 8852 ocaml/lib/ocaml/libcomprmarsh.a
c673ce4e50f145f247667495e9972c16ed674c87f94426d277166439f403912e 69128 ocaml/lib/ocaml/libthreads.a
e51fa40257767518318d77c1219c986f483abdde92637f1e1558ab1d6142440d 68352 ocaml/lib/ocaml/libthreadsnat.a
a19a9e1ecb3e7bfcf4dc0b6fea18dd8cd67d066de2f25871a4baf5ad5bdc0a57 796476 ocaml/lib/ocaml/libunixbyt.a
1d8013f94e2ee279eb6e4b19866d8c257712c9734a10ab565c1cd9700bff4b72 799096 ocaml/lib/ocaml/libunixnat.a
0d0bcb3cd3fc57a4f80fad7845995fe379b4767bab3c46c314e52b04b08c7414 188 ocaml/lib/ocaml/std_exit.cmi
dd38933802edc7484341bb36eaf943e282e989230e5352942a53206f9b5701bc 200 ocaml/lib/ocaml/std_exit.cmx
e74bf777fef384dcc9a18ac4cb124a48856029d7ae633c25a66e0bfee41db781 1206 ocaml/lib/ocaml/std_exit.o
3c38289120ce777e0d4a4b5c45ac01deb4f6830c8c2cfd75411e1c310660ddb0 2240832 ocaml/lib/ocaml/stdlib.a
2af0c91953b4149fb1c4560c77a1334dfcc9eaa112e9217476c526480b17bdf8 13817 ocaml/lib/ocaml/stdlib.cmi
842fe4e8ceb9e9fd1f658cc65b47d58e856e30a98f064df6f712c0eb68a3a9b9 8026 ocaml/lib/ocaml/stdlib.cmx
08106e9e7e183bfa0fc59ad60532f33e4eda3f1d71e758134b87f4d39066782c 30943 ocaml/lib/ocaml/stdlib.cmxa
77f4303b0ed9ecd0cd9780d3a6f0e08794f1de9da7a73ddf4f07326edec29b63 2181 ocaml/lib/ocaml/stdlib__Arg.cmi
9711e848279f02459d477123694eac8202cacecfdc9fb82340a4b9c389e358f2 3250 ocaml/lib/ocaml/stdlib__Arg.cmx
b37215495a6cf38fe7f1112ef79e1f3303717d0b037c119ea8d033470f3737a2 3867 ocaml/lib/ocaml/stdlib__Array.cmi
cffc89f393a9b9e963427606057761d9c7ba13bf4d1235da991abac6f72a1c72 3277 ocaml/lib/ocaml/stdlib__Array.cmx
3f406b316bccc4852fe0de7f2955d7b5f26dde7a7933596c50f313c75d969714 3959 ocaml/lib/ocaml/stdlib__ArrayLabels.cmi
4e64ff46bfa7e0c5c1dda329fde1eb56019ebd8fcfaf3dbd3d20fae10b716e04 2667 ocaml/lib/ocaml/stdlib__ArrayLabels.cmx
1483d89fc1e03a39a919f1e7062e09e849493ba98b14989e1326a6a5879b3edb 1153 ocaml/lib/ocaml/stdlib__Atomic.cmi
a9336e76973049ef9cfa3c16e6d96a9e0f7ab1b7abc7a404e6b34dd914abfbc0 2026 ocaml/lib/ocaml/stdlib__Atomic.cmx
e6b0f2e654fe593c7ba3515972b12ccf013fe713d35f95ff3cf05ebfee49cdc4 8792 ocaml/lib/ocaml/stdlib__Bigarray.cmi
f98da1c44bc336a625bad7787a1b8604564d77b35372ab02dfce2dd5ace3922f 4062 ocaml/lib/ocaml/stdlib__Bigarray.cmx
bd9edfc454df1936888b1533611eb6f077da8d5bc766eea2a6532602a3b094bf 900 ocaml/lib/ocaml/stdlib__Bool.cmi
6278bf875d6062e6873dcf79f768184e2cb61ff23b07ff98f3fffbd488db1961 1286 ocaml/lib/ocaml/stdlib__Bool.cmx
ee3e9e6fff3e2db0bc0401c22db0a7d2be223a72ac29875a35465ff9d50d2211 2193 ocaml/lib/ocaml/stdlib__Buffer.cmi
eefac67180d9b687bc62798bf25e848f4ed990711adebafeacd8e771687f0ee7 10332 ocaml/lib/ocaml/stdlib__Buffer.cmx
69078cfeef1581d1038ae62951b59ef14484c0debf11875302833d56594eb5b2 4894 ocaml/lib/ocaml/stdlib__Bytes.cmi
94f3fffec5e60877b625e7ead7f324ef8cbddfa6894f4261f78f08adeef5ad31 13953 ocaml/lib/ocaml/stdlib__Bytes.cmx
b4132cc2bb88e2b34270cfe288e59d5fe31777f90ea3fded492d6d29d004fa88 4990 ocaml/lib/ocaml/stdlib__BytesLabels.cmi
cf607d3acf6312b34084124ebabebcab1f5a0c13f69b60cc7abdbc618068e1cd 9725 ocaml/lib/ocaml/stdlib__BytesLabels.cmx
742a1156a0d816cee2409ea1b9fa663fe9062e51a9379de18fe6c21760b2b03d 408 ocaml/lib/ocaml/stdlib__Callback.cmi
1e009dbf41230b6f106c14a3c3030c00ef64fa6cf2f7e409b89d3813caec77f7 561 ocaml/lib/ocaml/stdlib__Callback.cmx
8276f07371201828f9e7738a91ee0a7ff74d1bd92a7fca09f79944ac001f8203 1436 ocaml/lib/ocaml/stdlib__Char.cmi
58e0db04f5723af36e2dedff92b81827672eb3018d0b975bfbf147081dec993f 2249 ocaml/lib/ocaml/stdlib__Char.cmx
418d2b1c39d8f283b38bcb19f3fa417923c549b49057166f5d79727638913219 941 ocaml/lib/ocaml/stdlib__Complex.cmi
e467882b274b1d02feb826b7cc01c9d85d1370899ebee43a7b18e86a3136e816 2055 ocaml/lib/ocaml/stdlib__Complex.cmx
41faf95ead52f7e53ba394ceda7e71a09f4ce77f40e7481719e140b6046019cb 542 ocaml/lib/ocaml/stdlib__Condition.cmi
b4e8504b597823ecfeb6b09067bd86c7ee14f0a553a877f797c8057e476f17dc 592 ocaml/lib/ocaml/stdlib__Condition.cmx
7a5c866dedadff815c4f00782b0ef6d19faac90b5d010855f2d594ad15857435 1526 ocaml/lib/ocaml/stdlib__Digest.cmi
445cf62fe7709e8f8f3c0c5a8f3d80ed8f54e6dbb2da13554ea5efcfc4e3a67c 2713 ocaml/lib/ocaml/stdlib__Digest.cmx
6267151d6d30262d3d399fd9713cb7927bc8be57b950028de90f3e4de1dbbf8b 1194 ocaml/lib/ocaml/stdlib__Domain.cmi
267f808fb9b0188699c82a88e23da9acde78697e8111611732d25abbe75311e3 2800 ocaml/lib/ocaml/stdlib__Domain.cmx
5692bfc3ba980ad33ff983228b35bd85f67c0db5db621d99cd3b7aefb220f429 3483 ocaml/lib/ocaml/stdlib__Dynarray.cmi
e4d9bc9f590b4e492d1d754567a70256375842066f536bbb7bef5311c2904307 8301 ocaml/lib/ocaml/stdlib__Dynarray.cmx
b3ab2dd600fecc57016ce4b21fc37e30318f89d90f3129b46acc4c11780ec87e 2091 ocaml/lib/ocaml/stdlib__Effect.cmi
da69dec0250be4e50146dba4f9067d7aa7926c2b72ff18d471f7188df2027c1d 1309 ocaml/lib/ocaml/stdlib__Effect.cmx
e81ae7ce18c91801f7316524ef558d4a654b9c9dacc426d0e3cbec596ae8104c 1438 ocaml/lib/ocaml/stdlib__Either.cmi
079209e27638ec83a4ade74d99b5a408b75091e18fbbcbb84b3690b949a80aed 1723 ocaml/lib/ocaml/stdlib__Either.cmx
81c48446ff8feccf380b11a8da9eee236ff2489f974202778ab8f596b232d0d9 7622 ocaml/lib/ocaml/stdlib__Ephemeron.cmi
9e6f193b427a6634102553c1cf7af4f903f6a84127b1aba1204379c7b14a34cf 10597 ocaml/lib/ocaml/stdlib__Ephemeron.cmx
71b981b69806270f8c584d82fa07e7f8b2bee4cda33f15dfdcb351cdbd8f8517 1367 ocaml/lib/ocaml/stdlib__Filename.cmi
6f13981bfeccc513a0a117e85b535a4078abf8cb62564421a50501fb9bb7b597 6129 ocaml/lib/ocaml/stdlib__Filename.cmx
9dde7af53e41c46b32c5a3aba6995537887403fbcd1fc7591f50962acf1574e6 10235 ocaml/lib/ocaml/stdlib__Float.cmi
4bc86f3bc236c0384fc3e86ced13c95fada1ad7e352a5f71ba645e4f680b89df 8824 ocaml/lib/ocaml/stdlib__Float.cmx
e40a08b28f296d9adbee8e7d67efceb924314a6d4baa6f39eb5348103e1b4c2d 9650 ocaml/lib/ocaml/stdlib__Format.cmi
efeff0a7797845b71e36b91b72bd3c92862997fe856d259a252fd03ff5403b6f 24903 ocaml/lib/ocaml/stdlib__Format.cmx
2e041a7e12d83756f7a376281d6a2592386ad142529fabf3d9c9be6d02736d1c 699 ocaml/lib/ocaml/stdlib__Fun.cmi
922945a9719f550e1e67ae9f4551d379b61d445345540a2fdd37153dd5699314 1009 ocaml/lib/ocaml/stdlib__Fun.cmx
039134a86964f0decce8f8190893195915b6933c80eaaef90e4c139f645bd02f 3887 ocaml/lib/ocaml/stdlib__Gc.cmi
55bd9446aebfb5093e19cde780ec28c3d43483f69373f95780e72d00be8e21b0 3081 ocaml/lib/ocaml/stdlib__Gc.cmx
75c3a0b6e0ddeeffffc63049f495bca34afe81bde21169c21ed5c503b9a6551f 7395 ocaml/lib/ocaml/stdlib__Hashtbl.cmi
8f8a6dc697788400fac54320e45e8caae42525cce921965effa3f56688de7d58 6579 ocaml/lib/ocaml/stdlib__Hashtbl.cmx
7132d1448d101007d45e15343ab4d2f2062899f1fdd5df2a5b988caad3b58536 2760 ocaml/lib/ocaml/stdlib__Iarray.cmi
e1c7e0c1455e759a092d7467ee8c9c7f3681174cdfd4e446abc18f63d783aab3 3628 ocaml/lib/ocaml/stdlib__Iarray.cmx
8bba502ab92abd8765f395fe950a9f2cd0d7ac549639482df43127d995042d78 1994 ocaml/lib/ocaml/stdlib__In_channel.cmi
6c3c6c376a839d26ac4c4db16bad340f2262635d4278ce068ef80c5696815818 2982 ocaml/lib/ocaml/stdlib__In_channel.cmx
28030efcadd55f0f794ffdfa2293c71f6acf55ac0b2cf005ff6829ff72ffe76b 1815 ocaml/lib/ocaml/stdlib__Int.cmi
dfd4bf011833da66ac63e3b5f98d456f6fa811135845f4b77e35bfd0ccd0d032 2116 ocaml/lib/ocaml/stdlib__Int.cmx
e93b765b2b8002c1597a8fd5248353181754b19e824a55b9da6e429a8f243c5c 2397 ocaml/lib/ocaml/stdlib__Int32.cmi
fa7d58cdfe4f9bbf922d5a7d1aba38ae281bab94d53f5d6f30e63ecc9ed4b8c8 3685 ocaml/lib/ocaml/stdlib__Int32.cmx
3b1daca139b9c3caa1efe8d6f0b8d2ba6855ec401dc7c7298216221f6cb125cc 2589 ocaml/lib/ocaml/stdlib__Int64.cmi
5211dec4f709b21924d057055707c6530d2598ffd34394206b9652e6541104ad 3500 ocaml/lib/ocaml/stdlib__Int64.cmx
7b93500273b089587a2dd8610c46bc022bb52082e4aecab009213d9a4f1874eb 1016 ocaml/lib/ocaml/stdlib__Lazy.cmi
c7887246992d351889841f42d7b8d2673c49b67a2c224ec5f0a657ce126ed461 1188 ocaml/lib/ocaml/stdlib__Lazy.cmx
d4a3eb85c01905a8d29afcbc7a32c1e4d74b3e9ac94320268a0d93ab876132fb 2103 ocaml/lib/ocaml/stdlib__Lexing.cmi
a0af4f7af8a6af8814d04e7ea26f91c648728dba153a7e2807c79a36a5dd804b 3524 ocaml/lib/ocaml/stdlib__Lexing.cmx
6a16f13a8ceeff9d2a64c15ef013f9d0ec422d8a8e0849c7534f025274714a52 4455 ocaml/lib/ocaml/stdlib__List.cmi
f2c7a6fa8de0fde939297c4508c42b86ec9c390e180c7fb31345a90c19174302 5234 ocaml/lib/ocaml/stdlib__List.cmx
722c473410cac521b4e017afa5c85fa02d449360a8c434f64d308e0c3c4f7db2 4535 ocaml/lib/ocaml/stdlib__ListLabels.cmi
3157752d0089ca5ce424744a32fa47d943384ab06805121c9ff59aa6de3ca59c 5039 ocaml/lib/ocaml/stdlib__ListLabels.cmx
f459ccf75a2d8f63e7f4ec0079d9585ac7014c913dd120cce6be90afc86bac30 5295 ocaml/lib/ocaml/stdlib__Map.cmi
ec7836c6a5b394d482712031f1bf5d993ec82b55b4586318b6b745bfd7028338 2965 ocaml/lib/ocaml/stdlib__Map.cmx
2f449a60f60928c260d6a85aed8aff6d78163df4d6dce8bc8f3a86a57ad41cd3 1004 ocaml/lib/ocaml/stdlib__Marshal.cmi
785ad571325d3d4862fada30b9fc75813b939975ee408a09a43a6d2a7e77abfe 1075 ocaml/lib/ocaml/stdlib__Marshal.cmx
a2080668d45cb0f2768d679fbe6810989efe1ba55d10aa90da793a6b934ce082 16903 ocaml/lib/ocaml/stdlib__MoreLabels.cmi
db6e8e0eb0ffe1327433392f808f6b8b7738a0b7f11b04ab627e3f9e09304dd4 11392 ocaml/lib/ocaml/stdlib__MoreLabels.cmx
1f6a566ddfd595d4d40227a911a77aed0a724feb2ad5fe834f83bd7739215bab 533 ocaml/lib/ocaml/stdlib__Mutex.cmi
a1394a9fbaf3edab060e256f8b8551a60ed2f54e7db9dad7dc7fc6b61fae6ec2 545 ocaml/lib/ocaml/stdlib__Mutex.cmx
64c68f12d2c956eb28fec27322243b70c91a1e199dde94f0b1554e6c3d11cbf8 2388 ocaml/lib/ocaml/stdlib__Nativeint.cmi
211357628c1bf3acdba0d78b5ea45e919830c62a6df1e8aa17ce9b3072a87d3c 4414 ocaml/lib/ocaml/stdlib__Nativeint.cmx
b310a36b9f69c273b27587079e9ee6930379d903ac6ea51dc43e2dcdfd2c1487 2698 ocaml/lib/ocaml/stdlib__Obj.cmi
b31d6c81e0e876652ce31795e8d900135617f8b0194cec353b705282f6573e67 2515 ocaml/lib/ocaml/stdlib__Obj.cmx
f859bfd93c3675fbc6e429b2dd97f63242b99f0f8c67da49c5e9bd1fe2ab3e3e 748 ocaml/lib/ocaml/stdlib__Oo.cmi
19fd49804dc46f9ae1bc740e7433ee236b0f1258cc4fcbf3be8bcdb79353342e 401 ocaml/lib/ocaml/stdlib__Oo.cmx
5bf042becd432fd3bc3d5b79f691b567bb2a9eac72a3301249120104aac9c941 1799 ocaml/lib/ocaml/stdlib__Option.cmi
e7a24c59471b1af9ddd6c416e9a7a5cec68744dcc9210ad66d23203ccb90fae8 2826 ocaml/lib/ocaml/stdlib__Option.cmx
9f1f62df7d6f04a500f68d0825b26d1f2cd524c5cac37bb65e3183ecb9b3accd 1917 ocaml/lib/ocaml/stdlib__Out_channel.cmi
c7f065730151ded2a1622d51779a9c0182759a40de064c9bf1d56ebc890ddcb4 2810 ocaml/lib/ocaml/stdlib__Out_channel.cmx
2cc418086963b45191f015f0edb519c66957af12e7415efe3c104ef4c793a1a8 1080 ocaml/lib/ocaml/stdlib__Pair.cmi
e06607c2d1aeff137d68513f05c383ca423f8066d40a0f3f5ab39b02f738cb2a 1025 ocaml/lib/ocaml/stdlib__Pair.cmx
1c347d8cac6d04c4f2af40464fa3838feb6d2ece6cd779740b252b6cb8a8f2cb 1634 ocaml/lib/ocaml/stdlib__Parsing.cmi
830264b7ce1edcf021f482c1612dd7830ee6ee194519871cde29e416f8a6dbed 2128 ocaml/lib/ocaml/stdlib__Parsing.cmx
595aa48cd161a933b3c78fb2721ab12e697cf81267da1f4258bc811be1e7294d 6313 ocaml/lib/ocaml/stdlib__Pqueue.cmi
dad0294e6d2d707445a3f62501cac571281ea14e197a82d19928316e8cd185f2 2328 ocaml/lib/ocaml/stdlib__Pqueue.cmx
326520978502ad6ae4fdbf0cd263a2c79ce7b050e4052f2faa969658f6b147bf 2436 ocaml/lib/ocaml/stdlib__Printexc.cmi
c45ed05f24d89c945490f5fd2d06980db10bc48954b77c975508876ddf246ad0 4958 ocaml/lib/ocaml/stdlib__Printexc.cmx
38d198f5ebe2d00af568fcf67ad9ee50e5a7372fea01fb2af0ea076ea36a6a93 1967 ocaml/lib/ocaml/stdlib__Printf.cmi
bd20bedd9f3abf7b80e05b86dcb35a5c8b7bce88b31563c3994a8b2a09788f1e 2332 ocaml/lib/ocaml/stdlib__Printf.cmx
9f34c973ab314932b25a76ff1ee46e6d8b7dc13e01a0cb29b0fce263a5aae6bb 1379 ocaml/lib/ocaml/stdlib__Queue.cmi
2a7e489692ae7d4838519ae030f47b423c137bc62fbee43585da68cc27598e86 1799 ocaml/lib/ocaml/stdlib__Queue.cmx
36a6283c29ff7186213eea248ca7d4cee8d1eb40daf966d9b056d2ce22932f23 2184 ocaml/lib/ocaml/stdlib__Random.cmi
f82f98ac6dd5b03cd615acd8d09a7d563003ab123b02a582ccde2352b01297ee 5555 ocaml/lib/ocaml/stdlib__Random.cmx
85f052d17dcb4dca4b829d8e10ca7858451b064d328792d02a27b5475c42a11f 526 ocaml/lib/ocaml/stdlib__Repr.cmi
7f7d6b41b49d8c3752af4caf27c2530959bc23e854694b2684518432e04ce355 256 ocaml/lib/ocaml/stdlib__Repr.cmx
636c25c72d8dc6ea84b64d303fb0d4ea7f464a0f1022529dccbb3420149df20c 2117 ocaml/lib/ocaml/stdlib__Result.cmi
5f04440b6fe5a5a1a58f9c8a86a4e944cb8a6fae9afff8f3e400200ac5659a46 3112 ocaml/lib/ocaml/stdlib__Result.cmx
75af59c6debd7c58212a6326582b01b6a4aa63b4439d660e284ab02638b69f5b 2013 ocaml/lib/ocaml/stdlib__Scanf.cmi
e114007dddc48b73b3669c48dc897bf1d9b7e6ee83b3c35e11c98922f9af7a78 28858 ocaml/lib/ocaml/stdlib__Scanf.cmx
c15b0d633a2eb4d263c55f61791ac9663fa7d3f49aa431a9942808133cebc2b1 763 ocaml/lib/ocaml/stdlib__Semaphore.cmi
60c58815694aae051f558be6fd9ee118c948455f584b4eb9e0eadde38e02d0e5 902 ocaml/lib/ocaml/stdlib__Semaphore.cmx
bf30ba6f72748cf8d19adac910c59bada56583cd9c00963ef407a3655449ac16 4037 ocaml/lib/ocaml/stdlib__Seq.cmi
007efc77bcc2b5db3b77886ecc8bbb9261be56d825933b661cf8f02e83c9f9a2 7948 ocaml/lib/ocaml/stdlib__Seq.cmx
12b22a47c705d8daa8e9eda891a7727863f6cd8e2232b0e7a91116f9e2392a80 3998 ocaml/lib/ocaml/stdlib__Set.cmi
7381acbe7b1647337e9f3eab8f9e2de7ce8031fa80303e725286a404cd7bd520 3115 ocaml/lib/ocaml/stdlib__Set.cmx
adc1da971d11a8c13d7f0af5bf57c2d07c5d0de8f018ef7ad520fff6155569cf 1240 ocaml/lib/ocaml/stdlib__Stack.cmi
028d6b17f18d651a7809f74c28b88c52d6f61500a48387e331b567750742788c 2247 ocaml/lib/ocaml/stdlib__Stack.cmx
a1b40a2c84bdadce58d85332a1aec79df1013e660dd24ab204565ca0dbca004f 383 ocaml/lib/ocaml/stdlib__StdLabels.cmi
cc2982cba7e68bc4ae385b46d02d633385bec771a3942166e089956af7005f76 182 ocaml/lib/ocaml/stdlib__StdLabels.cmx
f9950cb1c283dfb68f506a5c79844677d158cdd0602e1f9969498cd54600bfe7 5238 ocaml/lib/ocaml/stdlib__String.cmi
ebfe58878df4ed0e34d706c2baf5a956c013844782c7ae229ee769f2b1cea13e 16689 ocaml/lib/ocaml/stdlib__String.cmx
1cc39b1d904cd064f35ca4145334324b308d49b0cb9191c0dfd7f3c401995b10 5322 ocaml/lib/ocaml/stdlib__StringLabels.cmi
85cb2b532a3719147a2afd119506c3de7e0bef03c4a223ff0f2a3e90d01ea127 14343 ocaml/lib/ocaml/stdlib__StringLabels.cmx
9b593a36d4c4297ff1e73eb12b5f088dc822e3e91de179c87406ff3a4788354c 4182 ocaml/lib/ocaml/stdlib__Sys.cmi
88b2c1bd9acc1bcaac6de0288ed1ce5877aa49e155b8e27012318feb4a5c11db 1113 ocaml/lib/ocaml/stdlib__Sys.cmx
b90c36a7c8f302afdd0ad768b3ebb4f675390043f832adf669db42443e9cbe4b 621 ocaml/lib/ocaml/stdlib__Type.cmi
4decc28670d91177a3d031f6b1dcb813bce8a5a9627bf90ff6d59e7057781ee9 909 ocaml/lib/ocaml/stdlib__Type.cmx
0e2fa433d3e40d23ed7cfe4bef0ab95366c012148cadade70b9d22cac968725b 1330 ocaml/lib/ocaml/stdlib__Uchar.cmi
27f4435d82c240e444fa4bf200f1e7cfdb2a6afd545f2ced30c11e650a0a9596 2738 ocaml/lib/ocaml/stdlib__Uchar.cmx
41ab453003eece1d18a0e980c47c162e3726ddeaf226983956adc4a24421a4ca 492 ocaml/lib/ocaml/stdlib__Unit.cmi
4c88206fb4e51d6ea4f70a01e843b08de964f9ae3fb759b6d870615c1fbb476c 378 ocaml/lib/ocaml/stdlib__Unit.cmx
36eb40eae3b08d5973bd13935a2432e0a960b64a26f6f550d16a210957fc4adc 2118 ocaml/lib/ocaml/stdlib__Weak.cmi
f99ab81f847da71f0b77425eca32e8eede4708d59ea1eec471168c655546bbf5 1651 ocaml/lib/ocaml/stdlib__Weak.cmx
"""
LINK_INPUT_LOCK = """\
3ff8197f6cba257e1895499474bf66f87710a0d5657aa048a7fb76080b22379e 7827 msys64/mingw64/lib/crt2u.o
9af5e18f01a63a7d02ba11e097324e046f778de5c74cd093b52296f8613dbcc8 892 msys64/mingw64/lib/default-manifest.o
b61d8cef207fe4928c44d91ad722d15c53b9ae32a26fb69f05ace4287e887905 854 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/crtbegin.o
c3c2b8de9ec26db0994f669680d4aadad3639fc970e96f858ac0a6cc9515bde3 1037 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/crtend.o
3bf27ff273d71b177ace7b12396a71b53bb813f763f67b3140166df1f9bb90b1 3030766 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/libgcc.a
39fca07029d79f075cecda5ae1aed6dd901d2439da544506eea2040f517eff71 11726 msys64/mingw64/lib/gcc/x86_64-w64-mingw32/16.2.0/libgcc_eh.a
0b7d185a8041c052ffdf554df7636d40c950f37f5b38c852b59846badb980036 694266 msys64/mingw64/lib/libadvapi32.a
a0906d87ca3c7bceb571f5de5fd44b6f6c571d2600ae8c70fb006ad651700198 1391318 msys64/mingw64/lib/libkernel32.a
dd2c318b763fd2fabcd75a586ca885969b51a3c380f443f0621594dfe514f149 49228 msys64/mingw64/lib/libmingw32.a
0556de4387429c199d23bad432ac0e0d8cde3f498444f5a797fcc34f8076da68 554720 msys64/mingw64/lib/libmingwex.a
277843f78458aaaeb5f844e665d8fde609a816c6452685c42ab1d4359b4bedd0 1406866 msys64/mingw64/lib/libmsvcrt.a
d534cf659aa953b4ac91bc06aeafdb18ed2778b3dfc7b5effd74c0137ed3ca15 415942 msys64/mingw64/lib/libole32.a
a035b2e3befbc0f8fe5e5cec46ac7c5a8911b170f1972fad503f49f7fc8176d6 105498 msys64/mingw64/lib/libpthread.a
34bf7214ecb79c5fa18f394addce2faaa1d2f48633ab4f84074c2dbb3a4b1eed 109754 msys64/mingw64/lib/libpthread.dll.a
0d705833bbd1000f50bea5bc2cf44326acb37b308eeb23fc5fc33d77f142c85d 306742 msys64/mingw64/lib/libshell32.a
9901073289f7444d6aac89812e2c09f708e5815e81b96894db4895d27da84684 351080 msys64/mingw64/lib/libshlwapi.a
c37bef5df02fc380d48edc48fd9d01b2d2d8af4f09f9986d7afaf6275450c639 15894 msys64/mingw64/lib/libsynchronization.a
9f3a8229b0e108546b8f998da7bbce5be0e355be24fced095b7bb68295988012 756526 msys64/mingw64/lib/libuser32.a
f26ff2e17a4fa8e7f4af279d5bbd893093e3566d9a9125c70dd4faa266efdd5f 1310732 msys64/mingw64/lib/libuuid.a
ed7602f4a8695bbe12f984447e123f1c42353345c11757111441d52c4237ca3a 16370 msys64/mingw64/lib/libversion.a
5effebc2f1a703d3ded721522cba4feb263994780386fdf86f7e94f51e2b9562 191432 msys64/mingw64/lib/libws2_32.a
f09fb5f2479d7e3b5b2bde6fb56fffea1cd395b4428808c71e0be553d7079dfa 13066 ocaml/lib/ocaml/flexdll/flexdll_mingw64.o
ab3b764192045a6fc47a515075706a72a8a8f6104c684c0ff6f4e71a2a0a08d2 2617716 ocaml/lib/ocaml/libasmrun.a
e74bf777fef384dcc9a18ac4cb124a48856029d7ae633c25a66e0bfee41db781 1206 ocaml/lib/ocaml/std_exit.o
3c38289120ce777e0d4a4b5c45ac01deb4f6830c8c2cfd75411e1c310660ddb0 2240832 ocaml/lib/ocaml/stdlib.a
"""

# SHA-256, byte count and staged name of each source.
SOURCE_LOCK = """\
bdbb254f4d14c5e4faa48dcf2ef91f9ecc5c5e8d1cd24c24f13f3c6054881dc1 81526 admission.ml
2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037 759 admission.mli
fb984ec71fcbb9d862eb00535c9ff78fdf544c4db6c4ebaa762f02ed7910f245 15515 arithmetic.ml
f68943c654a4e69916a3751cca825cf2aac01b2e2f15747f2ccf27fe76279fac 744 arithmetic.mli
ecc498dea64680739059b5a0ab555c7775bd1ed41268cbc32bd60db2eedfe5f0 13472 core.ml
54baeb92ed3c59575658d87676def62dbb12ca356c618178ab64ec5302e517d7 2194 core.mli
ba71a50eb8f81ec0649331df419b4085bb2eae3567411e99a0a119a53bc1d483 31327 driver.ml
46be7fb5f063e9f09dc449ab4e609e23ebf2a43cd7fa78115b7f8314646f5f2d 2054 json.ml
caa8ffc7d6c4444ebaa32aa925f340ef89d03228cf17fe9e3932163afe3a1d66 861 json.mli
9bc3e4e3a436ef28a2ccc9c713449d47187b4a3d3603bc1e5f9a24277591337d 5782 json_in.ml
944b1af45d1075a73aa485163b9c3598777febc767543775f8e33874b2b3f29f 1073 json_in.mli
9eec936a7c1ef8e353e988a9a0f22a60216e3c8d58f739495f3c7eca7b88b6d5 6385 nat.ml
636c7daf8e1be3e1eaf236d1819fc4003806ef6ff8485b57c5e3a98ea1fdbd85 2079 nat.mli
2b47bb790cb28c4bc38889990d6af7fc64a8db4db4ef9224753e01fb246db50d 420207 program.ml
ad02bfdbc7bd2a6d66b55a5eef345a5f9fe84310b2b7998965eda7682b41e4cc 3475 program.mli
f8ad9227413f9e8ce732106329242b1782acfbb469facf4511598df96b973180 8023 resolved_graph.ml
c96ffe0da852814594ad2dc3a693d73b636dd64fc664e7e0ac04c8ce9942a724 807 resolved_graph.mli
"""
SWITCH_LOCKS = {'probe': 'aa4f88654218cba310a3c68e2343321c0deabce403eba3b9be020626aa8ad951 7246 probe_switch.ml',
 'regular': '970e3da5a9427963cbf9203a7a576c579d31de97f755704e3bac3a90e42a9751 1130 probe_switch.ml'}

# Output identities as (byte count, SHA-256). The records are bound per suite; within a suite None selects
# all its runs. The baseline suite is the 47 starts of the installed increment 1, unchanged.
# The regular compiler receives exactly the production expression at each tap.
# Keep separate counts for errors such as nested or unpaired marks.
READ_REGIONS = {'admission.mli': 1,
 'admission.ml': 137,
 'arithmetic.ml': 42,
 'arithmetic.mli': 1,
 'core.ml': 13,
 'core.mli': 1,
 'driver.ml': 43,
 'json_in.ml': 5,
 'json_in.mli': 2,
 'program.ml': 285,
 'program.mli': 2,
 'resolved_graph.ml': 16,
 'resolved_graph.mli': 1}
REGULAR_SOURCES = {'admission.mli': (701, '55d63c0e99f2f9a965819223f9f2bc2562811d7ebd1608b6ff4b23e5f3c6ec8a'),
 'admission.ml': (64896, '64e37d621fc55ecac49c916cfb5f70cc504b09d56e12af36504e461a2f86d99e'),
 'arithmetic.ml': (12711, '44f3de685b4313948667c563a72091b2bd676df87f81cecc752e964e194506f7'),
 'arithmetic.mli': (651, '1a1b418d46cbec64cb701f868e4aa604d17904cc09cf209489196cc279e5bbf0'),
 'core.ml': (11025, '7ffa2107a79e0d91af49352660a0d4e5d47647722400aae45ab351bdd642242a'),
 'core.mli': (2011, '0c63e774c7c0bcaed068b15f0a946987f6954f32b34bb6f68e4ae630b7452282'),
 'driver.ml': (19564, 'b8bfe80c13f78586f2d2d9ed303912eaf52dc31df6035abb7205ae6c99eac445'),
 'json_in.ml': (5504, 'ee94f2e06f92b4e05f2292ee2b17c5cb6f7e75359fc8b73bac8395029320dae1'),
 'json_in.mli': (925, '59a8d4e4f11c4254d84832331231fda8f77125f8e646741803159efb8f71533c'),
 'program.ml': (368892, 'bf7fcb9cb6a7a5af130ca64568ce421f2e80f7ba46a42def9cc6c85f9d5431a7'),
 'program.mli': (1766, '9d311b283ab7206bba6b714efcb8c2b91a8556b90a95c2ada87b3fe373abefdd'),
 'resolved_graph.ml': (5089, '46f32e3bf78a53ffaafa64c0c6ef814212f5564ce37698623ce7a87c8283c100'),
 'resolved_graph.mli': (718, '15f6014c123501a54d386c5a9a916dfa78dad7920a332ad9b111a8d78937db62')}
REFERENCE_IMAGES = {
    "regular": (5100897, "3e9161334c49435a09b52867fb092793cc46ed2563e12e229db33d0ef749eeee"),
    "probe": (5677091, "438b762bafaa1310a8621507c654c05fc6c9f42e6add2b4f7be5f2dcfa636c35"),
}
REFERENCE_RECORDS = {
    "a3b": {None: (941092, "816ec9b6a00079a81555eee991a2e881a783077ee1bd14ad384190eb5c9e7b79")},
    "b13": {None: (383091, "a9ab3aeb5cd5624379352c956e2048d91439e0870f92174e49963ca66ad382ae")},
    "b13-author": {None: (323633, "02106965ba8e6dee3ad48b7df5ab9dd9148cd745ea1c441cd08be2ba1b34596a")},
    "b8": {None: (1178170, "d5aaba74773fdc1394aa5c0401d27f9acc65bd2e6c0a676d863afa3ee45e6ace")},
    "b15": {None: (1486854, '38c64d03225fb3ad6027e72f393108ad9ac9ddbe078287775c1e7514f622dbb6')},
    "b16": {None: (404566, 'bbe24c3be73ce6f48c85e0fc9190185a069433aabd22eeb925141fb68d5853ae')},
    "baseline": {
        None: (188182, "7134001b89cdfa34838427d224f06ea224096e6227d7d3bdb4d22a3c74360b50"),
        "ordinary": (87324, "1a33ba3d699e6c5abe05ba5555417006841e83a5105cfb0059ed6f23ebf772d1"),
        "trial-exact": (100858, "bb08244da1062286d407840d7cb2cd9a20dfe35fb890825d4a3e6f80eab0bc92"),
    },
    "add-grid": {None: (54009, "02021a31868d00d30faa61fba87a3533db0526e15fedcd072246197aabfb8580")},
    "b2": {None: (93332, "8d284af2086edc74d72e4abb9cb04af3ab68b1ad1394411ac4fbc091ce356092")},
    "b3": {None: (457474, "59143aa92b232dfdf6ea0ed33ca7708c5a7b9120063e59f51d5f55df0e0f0fff")},
    "b4": {None: (706346, "59e5330d3644d52b15686097e17f65c3b1bd0b8f1048525602b8553d96986ca9")},
    "b6": {None: (477960, "c840d2b327578a2ca025c2b3b44de36fa50aa737daa51b33b99645a448a7f5be")},
    "b14": {None: (841304, "aff4f7760bbcab3e8ae29300168c77312dd84c13965f96a9a90aaa77c19f327c")},
}
REFERENCE_DIAGNOSTICS = {
    "regular": dict.fromkeys((None, *OBSERVERS), (
        0, "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    )),
    "probe": {
        None: (2594338, "f31daa9b6ce2f3284a9646a451e8b82358d225888a96cd1b66c61372df40b56a"),
        "ordinary": (1280514, "94e63dcd601e2ed96713f810a8b53d052e5d1bb65213914a15ada0f9777bbb35"),
        "trial-exact": (1313824, "c6a06842b9205d5c54c284c1f91981e9e455bf84e0bdb9093fae2008119decc8"),
    },
}
# The probe image's stderr over a program suite: every read of a stored value and every step that
# prepares or changes what a run keeps, in order.
PROGRAM_DIAGNOSTICS = {
    "a3b": (13089914, "05872246d35946812639d0ba798280296c930a86e00608adf9b920dca077d063"),
    "b13": (12547116, "8290ee67fd685aa4ab403cf008b1f73c6ebaa7ac0d9aac2cd8218bd5cbe8c5b9"),
    "b13-author": (14894344, "c73d2aabb24eb6a7115d39d59cad877086cb9bbe3771d42177d62bc196421290"),
    "b8": (34023515, "cceb9cc333ea176a0623f0f24efb74696616abc22b5bbfcf9fee3849881aeb3d"),
    "add-grid": (740796, "d98f3d32b452ebc8279944259922276a97c2d4bd411a520020339d4664fa6674"),
    "b15": (44740872, "2fff1380a53a0565877553f17445419ec87b3360fc38a374d1c8e2b578b89436"),
    "b16": (25423680, "6523a183f24ea5ec782f3771bd733d650b703a6586240defa8b8e357416f8851"),
    "b2": (3814935, "3bc905a4f9fb9483118ae3df513fd790c2b16dbbc233652ce26a5e5fe4165808"),
    "b3": (12037878, "2a1060bce7c70b8acb31d3724d57db009175e8a83f0d240cbeb586fddd51ba6d"),
    "b4": (14051978, "f6fdd117187a6c1c239365ebb81099cbff8f88904273bfdb3362fb9dc43382b4"),
    "b6": (27539540, "6e4c6a1e2579483e7d7fea8f498e291bf839a76e201cde850fe94f82531853f4"),
    "b14": (35212885, "bad904277cd6d31bc18d950393d65ef9cedc1a1f8b9c5948c578ebe0aaf32fc4"),
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def binding(path, name):
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        while block := stream.read(65536):
            digest.update(block)
            size += len(block)
    return {"path": name, "bytes": size, "sha256": digest.hexdigest()}


def expected_binding(name, identity):
    size, digest = identity
    return {"path": name, "bytes": size, "sha256": digest}


def save_json(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, indent=2, ensure_ascii=True)
        stream.write("\n")


def existing_directory(path):
    resolved = path.resolve(strict=True)
    if not resolved.is_dir():
        raise ValueError(f"not a directory: {path}")
    return resolved


def fresh_output(path, *protected):
    out = path.resolve()
    if any(out.is_relative_to(folder) for folder in (HERE, *protected)):
        raise ValueError(f"output must be separate from the installed tree and inputs: {out}")
    out.mkdir()
    return out


def lock_entries(table, count):
    entries = {}
    for row in table.splitlines():
        digest, size, name = row.split(" ", 2)
        path = Path(name)
        if (path.anchor or ".." in path.parts or path.as_posix() != name or path in entries
                or not re.fullmatch(r"[0-9a-f]{64}", digest) or not size.isascii()
                or not size.isdecimal()):
            raise ValueError(f"invalid lock row: {row}")
        entries[path] = {"path": name, "bytes": int(size), "sha256": digest}
    if len(entries) != count:
        raise ValueError(f"expected {count} lock rows, got {len(entries)}")
    return entries


def verify_inputs(root, entries):
    paths = {}
    for relative, expected in entries.items():
        path = (root / relative).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"invalid distribution input: {relative}")
        if path.stat().st_size != expected["bytes"] or binding(path, expected["path"]) != expected:
            raise ValueError(f"distribution input differs from lock: {relative}")
        # Preserve every locked name, including aliases of the same executable.
        paths[root / relative] = expected
    return paths


def environment(root, temp, *, compile_native=False):
    system = Path(os.environ["SystemRoot"])
    search = [root / MINGW / "bin", system / "System32", system]
    env = {
        "SystemRoot": str(system),
        "WINDIR": str(system),
        "COMSPEC": str(system / "System32/cmd.exe"),
        "TEMP": str(temp),
        "TMP": str(temp),
        "SOURCE_DATE_EPOCH": "0",
        "LC_ALL": "C",
        "PYTHONUTF8": "1",
    }
    if compile_native:
        search.insert(0, root / OCAML_BIN)
        env["OCAMLLIB"] = str(root / STDLIB)
    env["PATH"] = os.pathsep.join(map(str, search))
    return env


class BuildSteps:
    def __init__(self, out, env):
        self.out = out
        self.env = env
        self.logs = out / "logs"
        self.logs.mkdir()
        self.lock = Lock()
        self.active = 0
        self.peak_jobs = 0
        self.commands = []

    def run(self, label, *arguments):
        argv = list(map(str, arguments))
        log = self.logs / (label + ".log")
        summary = {
            "step": label, "argv": argv, "started": datetime.now(timezone.utc).isoformat(),
        }
        start = time.monotonic()
        with log.open("xb") as stream:
            with self.lock:
                process = subprocess.Popen(argv, cwd=self.out, env=self.env, stdin=subprocess.DEVNULL,
                                           stdout=stream, stderr=subprocess.STDOUT)
                self.commands.append(summary)
                self.active += 1
                self.peak_jobs = max(self.peak_jobs, self.active)
            try:
                code = process.wait()
            finally:
                with self.lock:
                    self.active -= 1
        if log.stat().st_size > LOG_LIMIT:
            raise ValueError(f"build log size cap reached: {log}")
        summary.update(exit=code, seconds=time.monotonic() - start,
                       log=binding(log, log.relative_to(self.out).as_posix()))
        if code:
            raise ValueError(f"{label} exited {code}. See {log}")
        return log


def program_profile(data, probe, source, name="program.ml"):
    """Select diagnostic expressions before OCaml captures their free variables."""
    if len(data) != source["bytes"] or sha256(data) != source["sha256"]:
        raise ValueError(f"{name} differs from its source lock")
    read_begin, read_end = b"(* probe only *)", b"(* end probe only *)"
    parts = data.split(read_begin)
    if len(parts) != READ_REGIONS[name] + 1 or read_end in parts[0]:
        raise ValueError(f"{name}: incomplete pre-entry probe regions")
    regular = [parts[0]]
    for part in parts[1:]:
        if part.count(read_end) != 1:
            raise ValueError(f"{name}: nested or unpaired pre-entry probe region")
        regular.append(part.split(read_end, 1)[1])
    if name != "program.ml":
        return data if probe else b"".join(regular)
    if not probe:
        data = b"".join(regular)
    begin = b"(* B15 probe *)"
    end = b"(* end probe *)"
    span = re.compile(re.escape(begin) + rb"(?:(?!" + re.escape(begin) + rb").)*?" + re.escape(end), re.DOTALL)
    if data.count(begin) != 28 or data.count(end) != 28 or len(span.findall(data)) != 28:
        raise ValueError("incomplete B15 probe regions in guarded program source")
    if probe:
        return data

    def omit(match):
        # The complete diagnostic expression becomes unit. Preserve source
        # positions on both LF and CRLF inputs for native location records.
        return b"()" + re.sub(rb"[^\r\n]", b" ", match[0][2:])
    return span.sub(omit, data)


def program_site_call(data, item):
    """Stage a source observation without passing the input collection or its iterator to a reporter."""
    site = item["id"]
    form = item["form"]
    views = item["views"]
    renderers = {"text": "text", "integer": "integer", "natural": "natural",
                 "boolean": "boolean", "json": "of_json"}

    def value(view, var):
        if view == "reached":
            return "None"
        return f"(Some (Probe_switch.Seen.{renderers[view]} {var}))"

    def wrap(fn):
        return ("((" + fn + ") (").encode("utf-8")

    if form == "arm":
        fields = []
        for key, view, var in item["bindings"]:
            if not re.fullmatch(r"[a-z][a-zA-Z0-9_']*", var) or not re.fullmatch(r"[a-zA-Z0-9_'-]+", key):
                raise ValueError("invalid source arm binding")
            fields.append(f'"{key}",Probe_switch.Seen.{renderers[view]} {var}')
        return f'(let () = Intake_site.arm {site} [{";".join(fields)}] in ('.encode()
    if len(views) != (2 if form == "scan_two" else 1):
        raise ValueError("incorrect source-site view count")
    x = "_loom_x"
    witness = value(views[0], x)
    if form == "read_at":
        return wrap(f"fun {x} -> Intake_site.value {site} {witness}; {x}")
    if form == "condition":
        # Emit the same reached observation while keeping the boolean's
        # binding visible to the condition that consumes it.
        if views != ["reached"]:
            raise ValueError("condition sites record reach only")
        return b"(let _loom_x = ("

    operators = {"scan": ("List.map", "List.iter", "List.concat_map", "List.filter_map"),
                 "scan_predicate": ("List.exists", "List.filter", "List.find_opt", "List.find", "List.for_all", "List.find_map"),
                 "scan_indexed": ("List.iteri", "List.mapi", "List.filteri", "List.filter_mapi"),
                 "scan_fold": ("List.fold_left",), "scan_two": ("List.map2",),
                 "optional_use": ("Option.map", "Option.iter")}
    operator = data[item["start"]:item["end"]].decode("ascii")
    if operator not in operators[form]:
        raise ValueError("unexpected source-site iterator")
    if form == "optional_use":
        empty, found = ("None", "Some (f _loom_x)") if operator == "Option.map" else ("()", "f _loom_x")
        # The option is inspected once at its semantic elimination.
        return wrap(f"fun _original f -> function None -> Intake_site.option {site} false None; {empty}"
                    f" | Some {x} -> Intake_site.option {site} true {witness}; {found}")
    observe = f"Intake_site.item {site} n {witness}"
    if form == "scan_indexed":
        return wrap(f"fun visit f -> visit (fun n {x} -> {observe}; f n {x})")
    args, apply = x, f"f {x}"
    if form == "scan_two":
        args += " _loom_y"
        apply += " _loom_y"
        observe = f"Intake_site.pair {site} n {witness} {value(views[1], '_loom_y')}"
    elif form == "scan_fold":
        args = "acc " + x
        apply = f"f acc {x}"
    # Allocate the position at full traversal application. A partially applied
    # iterator may be reused for several collections.
    rest = "acc xs" if form == "scan_fold" else "xs ys" if form == "scan_two" else "xs"
    return wrap(f"fun visit f {rest} -> let position = ref 0 in visit (fun {args} -> "
                f"let n = !position in incr position; {observe}; {apply}) {rest}")


def instrument_sites(data, table, module):
    """Wrap bound, nested expression spans without evaluating an operand twice."""
    if sha256(data) != table["source_sha256"]:
        raise ValueError("program read sites do not match the source")
    if module not in ("program", "admission"):
        raise ValueError("unexpected read-site module")
    opens, closes = {}, {}
    entries = table["sites"]
    if not 0 < len(entries) < 200_000:
        raise ValueError("empty or capped program read-site list")
    functions = {"read_at", "scan", "scan_predicate", "scan_indexed", "scan_fold", "scan_two", "optional_use", "arm"}
    if module == "program":
        functions.add("condition")
    # Sites keep their original IDs when a redundant read disappears.
    retired = table.get("retired_ids", [])
    limit = len(entries) + len(retired)
    if limit >= 200_000 or any(type(n) is not int or not 1 <= n <= limit for n in retired):
        raise ValueError("invalid retired site ID")
    skipped = set(retired)
    if len(skipped) != len(retired):
        raise ValueError("duplicate retired site ID")
    active = (i for i in range(1, limit + 1) if i not in skipped)
    for expected, item in zip(active, entries, strict=True):
        a, b = item["start"], item["end"]
        if item["id"] != expected or not 0 <= a < b <= len(data) or item["form"] not in functions:
            raise ValueError("invalid typed program read site")
        if module == "program":
            call = program_site_call(data,item)
        elif item["form"] == "arm":
            call = f'(let () = site_arm {expected} in ('.encode()
        elif item["form"] == "read_at" and item["printer"] in {
                "Seen_text", "Seen_bool", "Seen_json", "Seen_optional", "Seen_presence"}:
            call = f'(site_value {expected} {item["printer"]} ('.encode()
        else:
            raise ValueError("unexpected admission source-site projection")
        end_call = (f") in Intake_site.value {expected} None; _loom_x)".encode()
                    if item["form"] == "condition" else b"))")
        opens.setdefault(a, []).append((b, call, end_call))
        closes.setdefault(b, []).append(a)
    chunks, stack, last = [], [], 0
    for pos in sorted(opens.keys() | closes.keys()):
        chunks.append(data[last:pos])
        for start in sorted(closes.get(pos, ()), reverse=True):
            if not stack or stack[-1][:2] != (start, pos):
                raise ValueError("crossing program read-site spans")
            chunks.append(stack.pop()[2])
        for end, call, end_call in sorted(opens.get(pos, ()), reverse=True):
            chunks.append(call)
            stack.append((pos, end, end_call))
        last = pos
    if stack:
        raise ValueError("unterminated program read sites")
    chunks.append(data[last:])
    return b"".join(chunks)

SITE_TABLES = {'program': (224455, '4dead94dab360fbf91dd7077297169c2ea2388e97d9399d65694efc235782160'),
 'admission': (30369, '3efa130d80d150c954c2d93917ce3a28cdf090c3f7aaa5b03e9bd37eaeda7bab')}
PROBE_SOURCES = {'admission.mli': (759, '2d15b68afa895a500b58e9746d2f42b8835ea8270900a4df96ee3e1203093037'),
 'admission.ml': (91779, '3b14f3edd46b8c0ae6e4d6d5af19b7c505a7627e59cde6756883e2c29cebb5d3'),
 'arithmetic.ml': (15559, '7d8a5963a3aaf5971602d3fba5afeaef671ef7711374868c527cdefe7b892abd'),
 'core.ml': (13690, 'bf6536a91d7a6cb88f28074510c26c6644c5ad91a1550dfe50d8b5c39ac8ba1c'),
 'driver.ml': (32621, '0429f722139605cc5b2e8f7f71428ba249c92e9518d0f2cbc477c86639c08176'),
 'program.ml': (550315, 'c4090710b7b1120a820c0c6c41f02cb860e091541a136b221b7935a87568dc0b'),
 'resolved_graph.ml': (8630, '89f594ae0f972b9e902c9e494820d8f0c0cd2002a3d6ad53a58b187b8e7c5178')}


def guard_markers(data):
    """Yield only reserved comments in OCaml code, skipping lexical literals."""
    token = re.compile(rb'\(\*|\*\)|"(?:\\.|[^"\\])*"|'
                       rb"'(?:\\(?:[0-9]{3}|x[0-9a-fA-F]{2}|o[0-7]{3}|.)|[^'\\])'|"
                       rb'\{(?:%%?[a-zA-Z_][a-zA-Z0-9_.]*[ \t]*)?([a-z_][a-z_0-9]*|)\||"', re.DOTALL)
    marker = re.compile(rb"\(\* (guard ([A-Za-z_]+) ([$a-zA-Z0-9_.-]+)|compare|with|end guard) \*\)")
    pos, depth, states = 0, 0, 0
    while hit := token.search(data, pos):
        states += 1
        if states >= 200_000:
            raise ValueError("capped guard marker scan")
        pos = hit.end()
        chunk = hit[0]
        if chunk == b'"':
            raise ValueError("unterminated OCaml string")
        if chunk == b"(*":
            if depth == 0:
                mark = marker.match(data, hit.start())
                if mark is not None:
                    pos = mark.end()
                    yield mark
                    continue
                if data.startswith(b"(* guard ", hit.start()):
                    raise ValueError("malformed guard header")
            depth += 1
        elif chunk == b"*)":
            if depth == 0:
                raise ValueError("orphan OCaml comment close")
            depth -= 1
        elif hit[1] is not None:
            close = b"|" + hit[1] + b"}"
            end = data.find(close, pos)
            if end < 0:
                raise ValueError("unterminated OCaml quoted string")
            pos = end + len(close)
    if depth:
        raise ValueError("unterminated OCaml comment")


def guard_profile(data, probe):
    """Project each marked binary comparison from its single pair of operands."""
    relations = {b"=": b"Eq", b"<>": b"Ne", b"<": b"Lt", b"<=": b"Le",
                 b">": b"Gt", b">=": b"Ge"}
    sorts = {b"Int", b"Byte", b"Text", b"Octets", b"Bool", b"Natural", b"Optional_text", b"Optional_int", b"Optional_bool"}
    stack, chunks, last = [], [], 0
    for mark in guard_markers(data):
        chunks.append(data[last:mark.start()])
        token = mark[1]
        if mark[2] is not None:
            if mark[2] not in sorts:
                raise ValueError("unknown comparison operand sort")
            site = mark[3]
            if site.startswith(b"$"):
                if not re.fullmatch(rb"\$[a-z][a-zA-Z0-9_']*", site):
                    raise ValueError("invalid comparison site variable")
                site = site[1:]
            else:
                site = b'"' + site + b'"'
            stack.append((chunks, site, mark[2], []))
            chunks = []
        else:
            if not stack:
                raise ValueError("orphan comparison delimiter")
            outer, site, sort, fields = stack[-1]
            if token != (b"compare", b"with", b"end guard")[len(fields)]:
                raise ValueError("misordered comparison delimiters")
            fields.append(b"".join(chunks).strip())
            chunks = []
            if token == b"end guard":
                left, op, right = fields
                if not left or not right or op not in relations:
                    raise ValueError("invalid guarded comparison")
                if probe:
                    expr = (b"Probe_switch.Guard.test " + site + b" Probe_switch.Guard." + sort
                            + b" Probe_switch.Guard." + relations[op] + b" (" + left + b") (" + right + b")")
                elif sort == b"Natural" and op not in (b"=", b"<>"):
                    expr = b"Nat.compare (" + left + b") (" + right + b") " + op + b" 0"
                else:
                    expr = b"(" + left + b") " + op + b" (" + right + b")"
                chunks = outer
                chunks.append(b"(" + expr + b")")
                stack.pop()
        last = mark.end()
    chunks.append(data[last:])
    if stack:
        raise ValueError("malformed or unterminated comparison")
    return b"".join(chunks)


def instrument_guard_sites(data, spec):
    """Enclose compiler-resolved scalar operands with the same comparison marker."""
    if sha256(data) != spec["source_sha256"]:
        raise ValueError("guard sites belong to different source bytes")
    sites = spec["sites"]
    if len(sites) >= 200_000:
        raise ValueError("capped guard-site table")
    opens, closes, operators = {}, {}, {}
    for row in sites:
        start, op, stop, end = row["range"]
        sort, site = row["sort"], row["site"]
        if (not 0 <= start < op < stop < end <= len(data)
                or data[op:stop].decode("ascii") != row["operator"]
                or not re.fullmatch(r"[a-z0-9_.-]+", site)
                or sort not in {"Int", "Text", "Byte", "Bool", "Optional_text"}
                or op in operators):
            raise ValueError("invalid scalar guard-site binding")
        opens.setdefault(start, []).append((end, sort, site))
        closes.setdefault(end, []).append(start)
        operators[op] = stop
    chunks, stack, last = [], [], 0
    for pos in sorted(opens.keys() | closes.keys() | operators.keys()):
        if pos < last:
            raise ValueError("overlapping scalar guard operators")
        chunks.append(data[last:pos])
        for start in sorted(closes.get(pos, []), reverse=True):
            if not stack or stack.pop() != (start, pos):
                raise ValueError("crossing scalar guard sites")
            chunks.append(b"(* end guard *))")
        for end, sort, site in sorted(opens.get(pos, []), reverse=True):
            chunks.append(f"((* guard {sort} {site} *)".encode("ascii"))
            stack.append((pos, end))
        if pos in operators:
            stop = operators[pos]
            chunks.extend((b"(* compare *)", data[pos:stop], b"(* with *)"))
            last = stop
        else:
            last = pos
    if stack:
        raise ValueError("unterminated scalar guard site")
    chunks.append(data[last:])
    return b"".join(chunks)


GUARD_SITES = (17331, '59f9d15c1880ba6b4c9a7ab74ab02c1435067921c0dfcc4e8ba677f8a974b9b5')


def stage_sources(out, probe, source_locks):
    guards = {}
    if probe:
        table = (HERE / "src/guard-sites.json").read_bytes()
        if (len(table), sha256(table)) != GUARD_SITES:
            raise ValueError("scalar guard-site table differs from its binding")
        guards = json.loads(table)["modules"]

    names = sorted([f"{module}.ml" for module in MODULES]
                   + [f"{module}.mli" for module in INTERFACES])
    for name in names:
        if name == "probe_switch.ml":
            switch = "probe_switch_probe.ml" if probe else "probe_switch_regular.ml"
            data = (HERE / "src" / switch).read_bytes()
        else:
            data = (HERE / "src" / name).read_bytes()
        if name in READ_REGIONS:
            data = program_profile(data, probe, source_locks[Path(name)], name)
        if probe and name in ("admission.ml", "program.ml"):
            module = Path(name).stem
            table = (HERE / "src" / (module + "-sites.json")).read_bytes()
            if (len(table), sha256(table)) != SITE_TABLES[module]:
                raise ValueError(f"{module} read-site inventory differs from its binding")
            data = instrument_sites(data, json.loads(table), module)
        if name in guards:
            data = instrument_guard_sites(data, guards[name])
        data = guard_profile(data, probe)
        (out / name).write_bytes(data)
    return names


def prerequisites(names, report):
    edges = {}
    for line in report.splitlines():
        name, colon, words = line.partition(":")
        if not colon or name not in names or name in edges:
            raise ValueError(f"unexpected ocamldep output: {line}")
        imports = set()
        for word in words.split():
            module = word[0].lower() + word[1:]
            if module in MODULES and module != Path(name).stem:
                interface = module + ".mli"
                imports.add(interface if name.endswith(".mli") and interface in names else module + ".ml")
        if name + "i" in names:
            imports.add(name + "i")
        edges[name] = imports
    if set(edges) != set(names):
        raise ValueError("ocamldep did not report every source")
    return edges


def compile_files(steps, opt, edges, jobs):
    done = set()
    running = {}
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        while edges or running:
            for name in sorted(edges):
                if len(running) == jobs:
                    break
                if edges[name] <= done:
                    task = pool.submit(steps.run, "compile-" + name, opt, *COMPILE_FLAGS, name)
                    running[task] = name
                    del edges[name]
            if not running:
                raise ValueError(f"dependency cycle involving {', '.join(sorted(edges))}")
            finished, _ = wait(running, return_when=FIRST_COMPLETED)
            for task in finished:
                task.result()
                done.add(running.pop(task))


def trace_inputs(log, out, temp, expected):
    local_objects = {out / (module + ".o") for module in MODULES}
    external = set()
    trace = []
    with log.open(encoding="utf-8") as stream:
        for line in stream:
            # GCC also prints an indented collect2 command ending in an object path.
            name = line.strip()
            if line[:1].isspace() and re.match(
                r'^"?[^"]*?collect2\.exe(?:"|\s)\s*-plugin\b', name, re.IGNORECASE
            ):
                continue
            if name.startswith("+ "):
                continue
            name = name.strip('"')
            if not name.lower().endswith((".o", ".a")):
                continue
            path = (out / name).resolve()
            trace.append(str(path))
            if path in local_objects:
                continue
            if path.parent == temp and re.fullmatch(r"(camlstartup|dyndll)[0-9a-f]+\.o", path.name):
                continue
            external.add(path)
    missing = set(expected) - external
    extra = external - set(expected)
    if extra or missing:
        raise ValueError(f"GNU ld trace differs from link lock. Missing={sorted(map(str, missing))}, "
                         f"extra={sorted(map(str, extra))}")
    for path in external:
        file = expected[path]
        if binding(path, file["path"]) != file:
            raise ValueError(f"link input changed during build: {path}")
    return trace


def verify_pe(executable):
    with executable.open("rb") as stream:
        if stream.read(2) != b"MZ":
            raise ValueError("expected a Windows executable")
        stream.seek(0x3C)
        stream.seek(int.from_bytes(stream.read(4), "little"))
        header = stream.read(12)
    if header[:4] != b"PE\0\0" or header[8:12] != bytes(4):
        raise ValueError("expected a PE image with zero COFF timestamp")


def build(args):
    root = existing_directory(args.toolchain)
    toolchain = verify_inputs(root, lock_entries(TOOLCHAIN_LOCK, 191))
    link_inputs = verify_inputs(root, lock_entries(LINK_INPUT_LOCK, 25))
    profile = "probe" if args.probe else "regular"
    expected_sources = lock_entries(SOURCE_LOCK + SWITCH_LOCKS[profile], 18)
    program_input = expected_sources[Path("program.ml")]
    source_locks = expected_sources.copy()
    if args.probe:
        for name, bound in PROBE_SOURCES.items():
            expected_sources[Path(name)] = expected_binding(name, bound)
    else:
        for name, bound in REGULAR_SOURCES.items():
            expected_sources[Path(name)] = expected_binding(name, bound)
    reference_sources = [expected_sources[path] for path in sorted(expected_sources, key=Path.as_posix)]
    out = fresh_output(args.out, root)
    receipt_path = out / "build.json"
    names = stage_sources(out, args.probe, source_locks)
    source_inputs = [binding(out / name, name) for name in names]
    receipt = {
        "profile": profile,
        "runner": binding(HERE / "run.py", "run.py"),
        "toolchain_root": str(root),
        "toolchain": list(toolchain.values()),
        "link_inputs": list(link_inputs.values()),
        "program_input": program_input,
        "probe_sites": [expected_binding("src/" + module + "-sites.json", bound)
                        for module, bound in SITE_TABLES.items()] if args.probe else [],
        "guard_sites": expected_binding("src/guard-sites.json", GUARD_SITES) if args.probe else None,
        "source_inputs": source_inputs,
        "reference_source_inputs": reference_sources,
        "matches_reference_sources": source_inputs == reference_sources,
        "commands": [],
    }
    if not receipt["matches_reference_sources"]:
        save_json(receipt_path, receipt)
        raise ValueError(f"staged sources differ from the lock. See {receipt_path}")

    temp = out / "tmp"
    temp.mkdir()
    env = environment(root, temp, compile_native=True)
    steps = BuildSteps(out, env)
    opt = root / OPT
    steps.run("config", opt, "-config")
    steps.run("gcc-version", root / GCC, "--version")
    deps = steps.run("dependencies", root / DEP, "-modules", *names)
    jobs = min(os.cpu_count() or 1, len(names))
    compile_files(steps, opt, prerequisites(names, deps.read_text(encoding="utf-8")), jobs)
    modules = [module + ".cmx" for module in MODULES]
    log = steps.run("link", opt, *LINK_FLAGS, "-o", "evaluator.exe", *modules)
    trace = trace_inputs(log, out, temp, {path.resolve(): entry for path, entry in link_inputs.items()})
    executable = out / "evaluator.exe"
    image = binding(executable, executable.name)
    reference_image = expected_binding(executable.name, REFERENCE_IMAGES[profile])
    receipt.update({
        "executable": image,
        "reference_executable": reference_image,
        "reference_executable_sha256": reference_image["sha256"],
        "matches_reference_executable": image == reference_image,
        "link_trace": trace,
        "link_order": modules,
        "compile_flags": list(COMPILE_FLAGS),
        "link_flags": list(LINK_FLAGS),
        "max_jobs": jobs,
        "peak_jobs": steps.peak_jobs,
        "environment": env,
        "commands": steps.commands,
    })
    if receipt["matches_reference_executable"]:
        verify_pe(executable)
        receipt["coff_timestamp"] = 0
    save_json(receipt_path, receipt)
    if not receipt["matches_reference_executable"]:
        raise ValueError(f"built evaluator differs from the {profile} reference. See {receipt_path}")
    print(receipt_path)


def fixture_arguments(inputs):
    def load(name):
        name = Path(name)
        relative = name.as_posix()
        if relative not in inputs:
            path = (HERE / name).resolve(strict=True)
            if not path.is_relative_to(HERE):
                raise ValueError(f"fixture outside installed tree: {name}")
            data = path.read_bytes()
            inputs[relative] = (data, {"path": relative, "bytes": len(data), "sha256": sha256(data)})
        return inputs[relative]

    graphs = {}
    for name in sorted((HERE / "graphs").glob("*.json")):
        raw, file = load(name.relative_to(HERE))
        graphs[file["sha256"]] = raw
    descriptors = {}
    for edition, scope in (("add", "serial-root"), ("sub", "root")):
        _, descriptor = load(edition + "-descriptor.json")
        descriptors[edition] = descriptor["sha256"]
        starts = json.loads(load(edition + "-graph-starts.json")[0])
        if starts["descriptor_sha256"] != descriptor["sha256"]:
            raise ValueError(f"{edition} graph starts bind a different descriptor")
        for start in starts["starts"]:
            scheduled = start["scheduled_graph_sha256"]
            offered_bytes, offered = load(start["graph"])
            handles = [start.get("input_handle", ""), start.get("admission_handle", "i1")]
            if not all(isinstance(handle, str) for handle in handles):
                raise ValueError(f"{start['case']} uses a non-string handle")
            yield (
                start["case"], start["observers"], descriptor["sha256"], scheduled, offered["sha256"],
                "graph", start["admitted_natural"], *map(str, start["grant"]), "normal",
                graphs[scheduled].hex(), offered_bytes.hex(), start.get("scope", scope), *handles,
            )

    for edition in ("add", "sub"):
        starts = json.loads(load(edition + "-obtained-starts.json")[0])
        for start in starts:
            canonical = json.dumps(start, sort_keys=True, separators=(",", ":")) + "\n"
            digest = sha256(canonical.encode("utf-8"))
            events = start["events"]
            arguments = [start.get("selected", events[-1]["site"])]
            for event in events:
                flag = event["interrupt"]
                if flag is True:
                    marker = "interrupt"
                elif flag is False:
                    marker = "none"
                else:
                    marker = "unsupported"
                arguments.extend([event["site"], event["op"], event["left"], event["right"], marker])
            yield (
                start["case"], OBSERVERS, descriptors[edition], digest, digest,
                "obtained", "0", *map(str, start["grant"]), "normal", *arguments,
            )


def load_fixture(inputs, name):
    relative = Path(name).as_posix()
    if relative not in inputs:
        data = (HERE / name).read_bytes()
        inputs[relative] = (data, {"path": relative, "bytes": len(data), "sha256": sha256(data)})
    return inputs[relative]


def grid_arguments(inputs):
    """The Add grid rows that the baseline does not hold, in the obtained-start protocol."""
    _, descriptor = load_fixture(inputs, "add-descriptor.json")
    for start in json.loads(load_fixture(inputs, "add-grid-starts.json")[0]):
        canonical = json.dumps(start, sort_keys=True, separators=(",", ":")) + "\n"
        digest = sha256(canonical.encode("utf-8"))
        events = start["events"]
        arguments = [start.get("selected", events[-1]["site"])]
        for event in events:
            flag = event["interrupt"]
            if flag is True:
                marker = "interrupt"
            elif flag is False:
                marker = "none"
            else:
                marker = "unsupported"
            arguments.extend([event["site"], event["op"], event["left"], event["right"], marker])
        yield (
            start["case"], OBSERVERS, descriptor["sha256"], digest, digest,
            "obtained", "0", *map(str, start["grant"]), "normal", *arguments,
        )


def program_arguments(name):
    """Resolved-program starts (PROGRAM-INPUT.md): each start document travels whole, as hex."""
    def arguments(inputs):
        data, source = load_fixture(inputs, name)
        if name == "b15-program-starts.json" and source["sha256"] != "8d5eba22e0b4bca2526817e1ec947ad63b754370b78e03c8050d77bb7349f4a4":
            raise ValueError("B15 fixture differs from its cases-page transcription")
        if name == "b8-program-starts.json" and source["sha256"] != "e22557232b22d2e49bbf1307c7a35560f91d8e63e5d9c91744e878dfdd198d40":
            raise ValueError("B8 fixture differs from its cases-page transcription")
        for start in json.loads(data):
            document = json.dumps(start, ensure_ascii=False, separators=(",", ":"))
            key = start["fixture_key"] if name in {"b8-program-starts.json", "b15-program-starts.json"} else start["batch"] + "/" + start["start"]
            yield (key, PROGRAM_OBSERVERS, "program", document.encode("utf-8").hex())
    return arguments


def admission_arguments(inputs):
    data, binding_ = load_fixture(inputs, "b16-admission-starts.json")
    if binding_["sha256"] != "70f9563bd7ca3250f307bade4f1c6be24437ad68e03495b909f69bbb9e4f2d2a":
        raise ValueError("B16 fixture differs from its cases-page transcription")
    fixture = json.loads(data)
    for row in fixture["case_rows"]:
        program = fixture["programs"][row["program"]]
        for track in row["tracks"]:
            key = "/".join([row["edition"], row["family"], row["id"], row["variant"], track])
            document = {k: fixture[k] for k in ("common", "sorts", "signatures",
                                                "membership_tests", "index_symbols")}
            store = fixture["stores"][row["store"]]
            document.update(edition=row["edition"], family=row["family"], start=row["id"],
                            variant=row["variant"], track=track, program_id=row["program"],
                            program=program, context=fixture["contexts"].get(program.get("context"), []),
                            tuple_mapping="supplied" if row["tuple_mapping"] else "absent",
                            manifest_qualifications={i: "supplied-premise" for i in store},
                            store=[[i, fixture["evidence_records"][i]] for i in store])
            encoded = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode("utf-8").hex()
            yield key, row["purchases"], "admission", encoded


def b13_arguments(inputs, files=(("b13-certificate-starts.json", "8780f2f60a39295b9bbc78b502b0368bfe1a1f5643c4a38c2bed2dfe93ef0e80"),
                                 ("b13-program-starts.json", "ee8bea85ebfeae1082d479b82b85b5bfa78837e58808f0242b4cf7107c351a6f"))):
    """Certificate starts, then the bounded runs. A start with a counted loop appears once under each reading."""
    for name, digest in files:
        data, source = load_fixture(inputs, name)
        if source["sha256"] != digest:
            raise ValueError(f"{name} differs from its bound transcription")
        for start in json.loads(data):
            document = json.dumps(start, ensure_ascii=False, separators=(",", ":")).encode("utf-8").hex()
            if name == "b13-certificate-starts.json":
                yield start["fixture_key"], ("certificate",), "certificate", document
            else:
                yield start["fixture_key"] + "/" + start["reading"], PROGRAM_OBSERVERS, "program", document


def b13_author_arguments(inputs):
    """Starts that are on no cases page: wider subtractions, reading A
    where no conditional answer is defined, and the selected definition."""
    return b13_arguments(inputs, (("b13-author-starts.json", "aee9ae293bebcd04ce81dcc9eba84bfc0da100a25134dedf784efab8a54783e7"),))


# Each suite: its start generator and its run count over all observers.
SUITES = {
    "b8": (program_arguments("b8-program-starts.json"), 102),
    "b16": (admission_arguments, 132),
    "baseline": (fixture_arguments, 94),
    "add-grid": (grid_arguments, 36),
    "b2": (program_arguments("b2-program-starts.json"), 36),
    "b3": (program_arguments("b3-program-starts.json"), 56),
    "b4": (program_arguments("b4-program-starts.json"), 82),
    "b6": (program_arguments("b6-program-starts.json"), 76),
    "b15": (program_arguments("b15-program-starts.json"), 84),
    "b13": (b13_arguments, 72),
    "b13-author": (b13_author_arguments, 32),
    "b14": (program_arguments("b14-program-starts.json"), 86),
    "a3b": (program_arguments("a3b-program-starts.json"), 48),
}


# Starts that are refused before entry: exit 2, no record, and this last line on stderr. A start's other lines go to the
# diagnostic file as always, this one does not.
REFUSALS = {
    "E3/Analysis-below-length": b"program: analysis as a live primitive operand at /program/definitions/f/sites/t",
    "E3/Another-canonical": b"program: this edition defines the label K0 only at /context/descriptors/canonical",
    "E3/Another-hash": b"program: this edition defines the label H0 only at /context/descriptors/hash",
    "E3/Another-canonical-a3a": b"program: this edition defines the label K0 only at /context/descriptors/canonical",
    "E3/Another-hash-a3a": b"program: this edition defines the label H0 only at /context/descriptors/hash",
}


def read_stream(stream):
    stream.seek(0)
    data = stream.read(STREAM_LIMIT + 1)
    return data[:STREAM_LIMIT], len(data) > STREAM_LIMIT


def run(args):
    build_dir = existing_directory(args.build)
    manifest_path = build_dir / "build.json"
    manifest = json.loads(manifest_path.read_bytes())
    profile = manifest["profile"]
    exe = build_dir / "evaluator.exe"
    image = binding(exe, exe.name)
    if profile not in REFERENCE_IMAGES:
        raise ValueError(f"unknown build profile: {profile}")
    reference_image = expected_binding(exe.name, REFERENCE_IMAGES[profile])
    receipt = {
        "profile": profile,
        "suite": args.suite,
        "observer": args.observer,
        "runner": binding(HERE / "run.py", "run.py"),
        "build": binding(manifest_path, "build.json"),
        "executable": image,
        "reference_executable": reference_image,
        "matches_reference_executable": image == reference_image,
    }
    toolchain_path = Path(manifest["toolchain_root"])
    build_image = manifest.get("executable")
    # The path and digest in image are strings. The byte count must be an integer.
    matches_build_image = (isinstance(build_image, dict)
                           and type(build_image.get("bytes")) is int and build_image == image)
    if not receipt["matches_reference_executable"] or not matches_build_image:
        out = fresh_output(args.out, build_dir, toolchain_path.resolve())
        receipt_path = out / "capture.json"
        receipt["build_executable"] = build_image
        receipt["runs"] = []
        save_json(receipt_path, receipt)
        if not receipt["matches_reference_executable"]:
            raise ValueError(f"evaluator differs from the {profile} reference. See {receipt_path}")
        raise ValueError(f"evaluator does not match the build receipt. See {receipt_path}")
    root = existing_directory(toolchain_path)
    runtime_dlls = {
        path: file for path, file in lock_entries(TOOLCHAIN_LOCK, 191).items()
        if path.parent == MINGW / "bin" and path.suffix.lower() == ".dll"
    }
    verify_inputs(root, runtime_dlls)

    starts, suite_runs = SUITES[args.suite]
    if args.suite != "baseline":
        if args.observer is not None:
            raise ValueError("--observer selects within the baseline suite only")
        if profile != "regular" and args.suite not in PROGRAM_DIAGNOSTICS:
            raise ValueError("the selected suite has no bound probe diagnostics")
    fixtures = {}
    plan = [
        (name + "/" + observer, [str(exe), name, observer, *arguments])
        for name, allowed, *arguments in starts(fixtures)
        for observer in allowed
        if args.observer is None or args.observer == observer
    ]
    expected_runs = suite_runs if args.observer is None else suite_runs // 2
    if len(plan) != expected_runs or len({name for name, _ in plan}) != expected_runs:
        raise ValueError(f"expected {expected_runs} distinct fixture runs")
    out = fresh_output(args.out, build_dir, root)
    env = environment(root, out)
    runs = []
    counts = Counter()
    diagnostic_count = 0
    capture_error = None
    incomplete_capture = None
    with (out / "records.jsonl").open("xb") as records, (out / "diagnostic.jsonl").open("xb") as diagnostics:
        for name, argv in plan:
            with tempfile.TemporaryFile(dir=out) as stdout, tempfile.TemporaryFile(dir=out) as stderr:
                exit_code = None
                try:
                    result = subprocess.run(argv, cwd=out, env=env, stdin=subprocess.DEVNULL,
                                            stdout=stdout, stderr=stderr, timeout=12, check=False)
                    exit_code = result.returncode
                except subprocess.TimeoutExpired:
                    pass  # run() has stopped and waited for the child; keep both bounded prefixes
                canonical, canonical_truncated = read_stream(stdout)
                diagnostic, diagnostic_truncated = read_stream(stderr)
            refusal = REFUSALS.get(name.rpartition("/")[0])
            if refusal is not None:
                *before, last = diagnostic.splitlines(keepends=True) or [b""]
                refused = exit_code == 2 and not canonical and last.rstrip(b"\r\n") == refusal
                if refused:
                    diagnostic = b"".join(before)
            records.write(canonical)
            diagnostics.write(diagnostic)
            by_kind = Counter()
            if exit_code is None or canonical_truncated or diagnostic_truncated:
                reason = "timeout" if exit_code is None else "stream-byte-limit"
                incomplete_capture = {
                    "reason": reason,
                    "canonical_truncated": canonical_truncated,
                    "diagnostic_truncated": diagnostic_truncated,
                }
                capture_error = f"{name} incomplete capture: {reason}"
            elif refusal is not None and not refused:
                capture_error = f"{name} was not refused with its bound message, exit {exit_code}"
            elif exit_code and refusal is None:
                capture_error = f"{name} exited {exit_code}"
            elif profile == "regular" and diagnostic:
                capture_error = f"{name} emitted unexpected stderr"
            else:
                try:
                    by_kind = Counter(json.loads(line)["kind"] for line in canonical.splitlines())
                except (ValueError, KeyError, TypeError) as error:
                    capture_error = f"{name} emitted invalid canonical records: {error}"
            # Incomplete bytes are evidence of receipt only, not complete rows.
            side_count = 0 if incomplete_capture else len(diagnostic.splitlines())
            counts.update(by_kind)
            diagnostic_count += side_count
            runs.append({
                "run": name,
                "argv": argv,
                "exit": exit_code,
                "counts": dict(by_kind),
                "canonical_sha256": sha256(canonical),
                "canonical_bytes": len(canonical),
                "diagnostic_sha256": sha256(diagnostic),
                "diagnostic_bytes": len(diagnostic),
                "diagnostic_lines": side_count,
            })
            if incomplete_capture is not None:
                runs[-1]["incomplete_capture"] = incomplete_capture
            if capture_error:
                break
    records_file = binding(out / "records.jsonl", "records.jsonl")
    diagnostic_file = binding(out / "diagnostic.jsonl", "diagnostic.jsonl")
    reference_records = expected_binding("records.jsonl", REFERENCE_RECORDS[args.suite][args.observer])
    if profile != "regular" and args.suite in PROGRAM_DIAGNOSTICS:
        diagnostic_identity = PROGRAM_DIAGNOSTICS[args.suite]
    else:
        diagnostic_identity = REFERENCE_DIAGNOSTICS[profile][args.observer]
    reference_diagnostic = expected_binding("diagnostic.jsonl", diagnostic_identity)
    receipt.update({
        "fixtures": [file for _, file in fixtures.values()],
        "records": records_file,
        "diagnostic": diagnostic_file,
        "reference_records": reference_records,
        "reference_records_sha256": reference_records["sha256"],
        "matches_reference_records": incomplete_capture is None and records_file == reference_records,
        "reference_diagnostic": reference_diagnostic,
        "matches_reference_diagnostic": incomplete_capture is None and diagnostic_file == reference_diagnostic,
        "counts": dict(counts),
        "diagnostic_lines": diagnostic_count,
        "runs": runs,
    })
    receipt_path = out / "capture.json"
    save_json(receipt_path, receipt)
    if capture_error:
        raise ValueError(f"{capture_error}. See {receipt_path} and {out / 'diagnostic.jsonl'}")
    if not (receipt["matches_reference_records"] and receipt["matches_reference_diagnostic"]):
        raise ValueError(f"capture differs from the reference. See {receipt_path}")
    print(receipt_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    builder = commands.add_parser("build", help="build in a fresh output directory")
    builder.add_argument("--toolchain", type=Path, required=True)
    builder.add_argument("--out", type=Path, required=True)
    builder.add_argument("--probe", action="store_true", help="enable stderr diagnostics")
    runner = commands.add_parser("run", help="capture the installed fixtures in a fresh directory")
    runner.add_argument("--build", type=Path, required=True)
    runner.add_argument("--out", type=Path, required=True)
    runner.add_argument("--suite", choices=sorted(SUITES), default="baseline",
                        help="the starts to run (default: the 47 baseline starts)")
    runner.add_argument("--observer", choices=OBSERVERS, help="select one observer of the baseline suite")
    args = parser.parse_args()
    try:
        if os.name != "nt":
            raise ValueError("the recorded toolchain requires Windows")
        if args.command == "build":
            build(args)
        else:
            run(args)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
