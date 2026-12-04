"""Owner-selected on-disk profile for the five M1 production subjects."""
from image import GateError, agree, digest, frontier, natural, require

PROFILE = "m1-integrated-regular"
MANIFEST_OBJECT = {'path': 'C:\\LoomBuild\\toolchains\\ocaml-check-20261117-1500\\msys64\\mingw64\\lib\\default-manifest.o', 'bytes': 892, 'sha256': '9af5e18f01a63a7d02ba11e097324e046f778de5c74cd093b52296f8613dbcc8'}
MANIFEST_LEAF = 'e989bc9ba32a3f5b1f5a565d5971e07462a2d6a504e7af682bd36cc8cc263f29'
# Per subject, each section is (relative address, logical bytes, digest).
SECTIONS = {'2fdddb0e96260372b880868f00d81cc7ead4023ef7a0385c6d82d58137901124': {'.rsrc': (98304,
                                                                                800,
                                                                                'c65b464e35f1b623ac2126c53d33961b4e33ab2872fb35cb5fc3570f61f869c9'),
                                                                      '.pdata': (81920,
                                                                                 2100,
                                                                                 'f4a9fcca7afd1e347a7d4b27e5c828653b0d95bd79e82605fedf25826f7e0746'),
                                                                      '.xdata': (86016,
                                                                                 1952,
                                                                                 '12f7f92092b30985d25adf255b24f6966577cd86f9d2d178342b8c433769220f')},
 'a20cf55081001f0b9860b59af1b8d5c35f6d391dca0ca3af182b80fa1e2de5fd': {'.rsrc': (98304,
                                                                                800,
                                                                                'c65b464e35f1b623ac2126c53d33961b4e33ab2872fb35cb5fc3570f61f869c9'),
                                                                      '.pdata': (81920,
                                                                                 2100,
                                                                                 'f4a9fcca7afd1e347a7d4b27e5c828653b0d95bd79e82605fedf25826f7e0746'),
                                                                      '.xdata': (86016,
                                                                                 1952,
                                                                                 '12f7f92092b30985d25adf255b24f6966577cd86f9d2d178342b8c433769220f')},
 '733ea0dfd4418a3b8d7ee3fe4f15f17d8f9f3173614610708ecd225a0862f2f7': {'.rsrc': (98304,
                                                                                800,
                                                                                'c65b464e35f1b623ac2126c53d33961b4e33ab2872fb35cb5fc3570f61f869c9'),
                                                                      '.pdata': (81920,
                                                                                 2100,
                                                                                 'f4a9fcca7afd1e347a7d4b27e5c828653b0d95bd79e82605fedf25826f7e0746'),
                                                                      '.xdata': (86016,
                                                                                 1952,
                                                                                 '12f7f92092b30985d25adf255b24f6966577cd86f9d2d178342b8c433769220f')},
 'fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4': {'.rsrc': (102400,
                                                                                800,
                                                                                '785ead62deaabe15fed2c89baef1571709c4dd5e1509736150989e1c6b9918a8'),
                                                                      '.pdata': (86016,
                                                                                 2112,
                                                                                 '1306f8bac827418ad6fb9f8d96b40a81c51d85d948f4fbf7f70d04e7d575a114'),
                                                                      '.xdata': (90112,
                                                                                 1964,
                                                                                 '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')},
 'cea18d6b353e126963fa85469eddb0e8cb44ad821b829c563230979ec81ac714': {'.rsrc': (102400,
                                                                                800,
                                                                                '785ead62deaabe15fed2c89baef1571709c4dd5e1509736150989e1c6b9918a8'),
                                                                      '.pdata': (86016,
                                                                                 2112,
                                                                                 '1306f8bac827418ad6fb9f8d96b40a81c51d85d948f4fbf7f70d04e7d575a114'),
                                                                      '.xdata': (90112,
                                                                                 1964,
                                                                                 '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')}}

# Reviewed fault builds. Keys bind the subject digest and variant name.
FAULT_BUILDS = {('2fdddb0e96260372b880868f00d81cc7ead4023ef7a0385c6d82d58137901124', 'absent-as-zero'): ('SPEC-R1:admission-and-status',
                                                                                          '983ef93d741cd72d97926bc7e4c81e2d1ad34ff2542116a2aa364126cb0171f5',
                                                                                          {'.pdata': (81920,
                                                                                                      2100,
                                                                                                      '3bcae47b8229be1cd77e4e8fe2a2d0e987e49ffc06c9fcfa497d586f12cb1f5c'),
                                                                                           '.xdata': (86016,
                                                                                                      1956,
                                                                                                      '8835d3862870255f2fef0cc9b7fb43f6ce3eb42fdb91c60eba44fface73c3298')}),
 ('2fdddb0e96260372b880868f00d81cc7ead4023ef7a0385c6d82d58137901124', 'waived-read-r1'): ('SPEC-R1:paired-meter-observation',
                                                                                          '4b82dfbe5063cc596b58d52e9776784f8b2e3c8af723367e9193ceb44eb24a09',
                                                                                          {'.pdata': (81920,
                                                                                                      2100,
                                                                                                      'ebb7a70b538b722559622b468b55c10b015b83f7abe4d082c2a7fb540233915b'),
                                                                                           '.xdata': (86016,
                                                                                                      1952,
                                                                                                      '12f7f92092b30985d25adf255b24f6966577cd86f9d2d178342b8c433769220f')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'absent-as-zero'): ('SPEC-R1:admission-and-status',
                                                                                          '4d300f9eb3b06577fe29e32f1a449891552ef3dcb9cecd6e9210a52a45d9ede9',
                                                                                          {'.pdata': (86016,
                                                                                                      2112,
                                                                                                      '27cbdca3da21ab09ed2d707e37945fc1929c3141ddf964e0a21693d475f05b94'),
                                                                                           '.xdata': (90112,
                                                                                                      1968,
                                                                                                      '3f486899ab30d420c5dd404043144c808c714f8615a05eef90b9bdc9c99c3822')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'owned-result'): ('owned-result',
                                                                                        'fa01a2b3dc7f6a8f1d0413e054fcf4ff59bb0ded3c6dd4c2e85cd2489e481bbe',
                                                                                        {'.pdata': (86016,
                                                                                                    2112,
                                                                                                    'a65a68403f4655b529218e0259ec9884eddfed4f8f32cd6a37deb9a7cce682d4'),
                                                                                         '.xdata': (90112,
                                                                                                    1964,
                                                                                                    '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'sample-paid-return'): ('sample-paid-return',
                                                                                              '66bab668304905d6340944c7d7d4d34305c22e81866ad085d6003a48621a9e00',
                                                                                              {'.pdata': (86016,
                                                                                                          2112,
                                                                                                          '33bb4e66290df4b3a4667d4ec1b33c3a22548b12f43d9ca6386adddb7db0bc38'),
                                                                                               '.xdata': (90112,
                                                                                                          1964,
                                                                                                          '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'sample-refusal-only'): ('sample-before-work-cut',
                                                                                               '87f574fd57687b01b830b88e79e3569293f96de84a4424b95b22327d436c7026',
                                                                                               {'.pdata': (86016,
                                                                                                           2112,
                                                                                                           '33bb4e66290df4b3a4667d4ec1b33c3a22548b12f43d9ca6386adddb7db0bc38'),
                                                                                                '.xdata': (90112,
                                                                                                           1964,
                                                                                                           '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'stage-allocation'): ('stage-allocation',
                                                                                            '3ca2cee99728c9062fa2ef3a8693ff4b48edfa9f8874451e598073f50b17c801',
                                                                                            {'.pdata': (86016,
                                                                                                        2112,
                                                                                                        'b0d1b49b4d3da011236b13d06c754e479af48993100ce9a23f10894eea223441'),
                                                                                             '.xdata': (90112,
                                                                                                        1964,
                                                                                                        '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')}),
 ('fabe05cf42987f3e81b3adf4d4c59104342a3b5bfb8a3f288b6f0f8e176168e4', 'waived-read-r1'): ('SPEC-R1:paired-meter-observation',
                                                                                          'ece1960e55832b47c48412a84d149248635fc63501d4f6243ba1f63a91338c1b',
                                                                                          {'.pdata': (86016,
                                                                                                      2112,
                                                                                                      '827d54e21c814d8e1910542dfddf32b4449bec6ab1c4698459a1f78cbfad6f48'),
                                                                                           '.xdata': (90112,
                                                                                                      1964,
                                                                                                      '641544cd0ab6c485310aef8d55951251bccaf2736665c36b4731ad6924115c5a')})}


def decide(plan, pe):
    """Return the common receipt or raise at the first differing directory."""
    def refuse(check, **detail):
        decision = dict(status="MISMATCH", check=check, **detail)
        raise GateError("MISMATCH", check, directory_decision=decision, **detail)

    subject = plan["subject"]["sha256"]
    if plan["profile"] != PROFILE or subject not in SECTIONS:
        refuse("unapproved production subject or profile", subject=subject)
    sections = SECTIONS[subject]
    twin = None
    if "fault_twin" in plan:
        variant = plan["fault_twin"]
        if not isinstance(variant, str) or (subject, variant) not in FAULT_BUILDS:
            refuse("unknown fault twin", subject=subject)
        control, image_digest, unwind = FAULT_BUILDS[subject, variant]
        if digest(pe.data) != image_digest:
            refuse("fault twin image identity", subject=subject, variant=variant)
        sections = {**sections, **unwind}
        twin = {"variant": variant, "control": control, "image_sha256": image_digest}
    for index in range(16):
        rva, size = pe.dirs[index]
        if index not in (1, 2, 3, 5, 12):
            if (rva, size) != (0, 0):
                refuse("unexpected production directory", index=index, rva=rva, size=size)
            continue
        if not rva or not size:
            refuse("missing production directory", index=index)
        if index not in (2, 3):
            continue
        names = (".rsrc",) if index == 2 else (".pdata", ".xdata")
        if (rva, size) != sections[names[0]][:2]:
            refuse("production directory extent", index=index, rva=rva, size=size)
        if index == 2 and digest(pe.read(rva + 88, 710)) != MANIFEST_LEAF:
            refuse("default manifest leaf bytes", index=index)
        for name in names:
            start, length, expected = sections[name]
            sec = pe.section(start, length)
            if (sec["name"], sec["rva"], sec["size"]) != (name, start, length):
                refuse("production section extent", index=index, section=name)
            if digest(pe.read(start, length)) != expected:
                refuse("production section bytes", index=index, section=name)
    return {**({"fault_twin": twin} if twin else {}), "status": "MATCH", "profile": PROFILE, "subject": subject,
            "directories": [list(pair) for pair in pe.dirs],
            "manifest_leaf_sha256": MANIFEST_LEAF, "manifest_object": MANIFEST_OBJECT,
            "sections": {name: list(fields) for name, fields in sections.items()}}


RUNTIME_DIGEST = 'fc1447db4e4814cbcb002179a8003a41f383fc417879f628727043cab8c25093'
DATA_IMPORTS = frozenset(("__initenv", "_commode", "_fmode"))


def resolved_import(modules, name, symbol, production=False):
    selected_data = production and name == "msvcrt.dll" and symbol in DATA_IMPORTS
    chain = []
    seen = set()

    def links():
        while True:
            require(type(symbol) is str or natural(symbol), "invalid import symbol", module=name, symbol=symbol)
            require(name in modules, "unbound forwarder module", module=name)
            require((name, symbol) not in seen, "cyclic forwarded import", module=name, symbol=symbol)
            seen.add((name, symbol))
            pe, mod = modules[name]
            target = pe.exports().get(symbol)
            require(target is not None, "missing pinned export", module=name, symbol=symbol)
            yield pe, mod, target

    for pe, mod, target in frontier(links(), 16, "export forwarding depth",
                                   location=lambda i: {"module": name, "symbol": symbol}):
        chain.append({"module": name, "symbol": symbol, "export": target})
        if selected_data:
            require(len(chain) == 1 and natural(target), "listed data export must be direct", module=name, symbol=symbol)
            agree(mod["sha256"], RUNTIME_DIGEST, "selected runtime data module", module=name)
        if natural(target):
            sec = pe.section(target)
            if selected_data:
                require(sec["name"] == ".data" and not (sec["flags"] & 0x20000000),
                        "listed runtime export outside data section", module=name, symbol=symbol, rva=target)
            else:
                require(sec["flags"] & 0x20000000, "import does not target executable code", module=name, rva=target)
            if production:
                chain[-1]["kind"] = "data" if selected_data else "code"
                chain[-1]["section"] = sec["name"]
            return mod["base"]+target, chain
        # The fresh export exists. Only an admitted entry may select the next lookup.
        require(type(target) is str, "invalid forwarded export", module=name, symbol=symbol, index=len(chain)-1)
        dep, sep, sym = target.rpartition(".")
        require(sep and dep and sym and all(c.isalnum() or c in "-_." for c in dep),
                "unsupported forwarder", forwarder=target, module=name, symbol=symbol, index=len(chain)-1)
        if sym.startswith("#"):
            require(sym[1:].isascii() and sym[1:].isdecimal(), "invalid forwarded ordinal",
                    forwarder=target, module=name, symbol=symbol, index=len(chain)-1)
            sym = int(sym[1:])
        name = dep.lower()
        if not name.endswith(".dll"):
            name += ".dll"
        symbol = sym
