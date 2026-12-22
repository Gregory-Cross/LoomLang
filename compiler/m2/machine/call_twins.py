"""Build one named control from a checked healthy emission and a bound start."""
if __package__:
    from .a1_emit import decode, digest, require, transport_flags
else:
    from a1_emit import decode, digest, require, transport_flags

STARTS = {
    "A429": {
        "G08": "ade31c7b56c51e04932bd162ce4be29de421d767cd4bc3ab1f01290e4dd17de1"
    },
    "A429a": {
        "G08": "ade31c7b56c51e04932bd162ce4be29de421d767cd4bc3ab1f01290e4dd17de1"
    },
    "A430": {
        "G19": "3b54086cdd4b79af393c09799972f681f7e5fb16751ae093660816f69a18f21c"
    },
    "A431": {
        "CB4": "01b2a415db0590cfe0542b460977c8c4d1b9abe39da0d16f8adf602310f9091b",
        "G05": "8086ba76174849142c4315b0fcd0b24b7c6a880960c06d9caaa1f0cdec4acb61",
        "G08": "ade31c7b56c51e04932bd162ce4be29de421d767cd4bc3ab1f01290e4dd17de1"
    },
    "A432": {
        "G18": "0c3e80dae4e9f784f78d5479cc754e77c0831421df96d1901f6e79f9c4c07010",
        "G20": "31eee4d3f76dd7d8b7f868d92c39029adac3a6a5144a6fe8268d83c212a9ceb4"
    },
    "A433": {
        "G20": "31eee4d3f76dd7d8b7f868d92c39029adac3a6a5144a6fe8268d83c212a9ceb4"
    },
    "A433p": {
        "G20": "31eee4d3f76dd7d8b7f868d92c39029adac3a6a5144a6fe8268d83c212a9ceb4"
    },
    "A434": {
        "G20": "31eee4d3f76dd7d8b7f868d92c39029adac3a6a5144a6fe8268d83c212a9ceb4"
    },
    "A435": {
        "CB1": "6273777823de67419914ef12711fb9cadc16c39261463738338d62bc82474a6d"
    },
    "CA1-set": {
        "CA1": "42221a7f942dd2448c795b2d5ac9be3950f0411f4b382e6e58e36551b15f5939"
    },
    "CA1-ticket": {
        "CA1": "42221a7f942dd2448c795b2d5ac9be3950f0411f4b382e6e58e36551b15f5939"
    },
    "CA1p-set": {
        "CA1p26": "db18971d1b43c2e9a51f95ed3c5a867bfea42d6ade9946819b2ba160ee926845",
        "CA1p28": "d7fa1629be0781d716d3500c809a6019fc474aab6b20490ba6b993cf5e9d9c7f"
    },
    "CA1p-ticket": {
        "CA1p26": "db18971d1b43c2e9a51f95ed3c5a867bfea42d6ade9946819b2ba160ee926845",
        "CA1p28": "d7fa1629be0781d716d3500c809a6019fc474aab6b20490ba6b993cf5e9d9c7f"
    },
    "CB3": {
        "CB1": "6273777823de67419914ef12711fb9cadc16c39261463738338d62bc82474a6d"
    },
    "CB3x": {
        "CB1": "6273777823de67419914ef12711fb9cadc16c39261463738338d62bc82474a6d"
    },
    "CP1": {
        "CP1": "b65672714dbca629aebda696117be4a47be9005d42cf56e17cdfbeaa4a5ca71f"
    },
    "CP1-move": {
        "CP1": "b65672714dbca629aebda696117be4a47be9005d42cf56e17cdfbeaa4a5ca71f"
    },
    "CP1-omit": {
        "CP1": "b65672714dbca629aebda696117be4a47be9005d42cf56e17cdfbeaa4a5ca71f"
    },
    "CP3a": {
        "CP3": "dabad803f0dd01043765cb9d1b367d64fdb3877477e5fa4b750016dcb8f64fcc"
    },
    "CP3b": {
        "CP3": "dabad803f0dd01043765cb9d1b367d64fdb3877477e5fa4b750016dcb8f64fcc"
    },
    "CP4": {
        "CB4": "01b2a415db0590cfe0542b460977c8c4d1b9abe39da0d16f8adf602310f9091b"
    },
    "IX0Lx": {
        "IX0L": "9b55bc04e9856efa9e56f5a94070597430bbe2b62f1216eae271bcbc7874f30d"
    },
    "TP2": {
        "G05": "8086ba76174849142c4315b0fcd0b24b7c6a880960c06d9caaa1f0cdec4acb61"
    },
    # A-1c, all from batch C. TJ1 and TJ1p read starts/TJ35.json, whose start is DC6.
    "CL1s": {
        "DC3": "0657490e688a09e039e662efacfa4e739f2891928ad0639e56de0ffda1f3d563"
    },
    "DC2-twin": {
        "DC2": "d85879f13541f0276baf78f68d3dd3f57671fb7347dbf56eba9a1345ad40bb10"
    },
    "DC3x": {
        "DC3": "0657490e688a09e039e662efacfa4e739f2891928ad0639e56de0ffda1f3d563"
    },
    "DC5x": {
        "DC5": "a9931c70e85611015e1f34c8bc97cbf22200caec0637c205eaa237222541d345"
    },
    "DC6x": {
        "DC6": "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e"
    },
    "DC6xp": {
        "DC6": "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e"
    },
    "DC6xp-5": {
        "DC6": "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e"
    },
    "DC6xp-6": {
        "DC6": "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e"
    },
    "DC7x": {
        "DC7": "32cde36122f244ccef7dd636c20ebd84477579b8dabc701e26317685d1e6de76"
    },
    "G17-visit": {
        "G17": "aa70a8374e1f8b393db2a8320a257a3867a750dc89fb790ce0edb419a069978c"
    },
    "G34-after-hold": {
        "G34": "9a19e502727ac38ce3cb1de297f54ad7cd67996d0e8bd8ceaca102e73a8a364b"
    },
    "TJ1": {
        "DC6": "f07962c4076f61d9b36f581567c48326920d4fe441abddcd66be178869b791d0"
    },
    "TJ1n": {
        "DC6": "a9e4eae0385167ae00c07be273b95c79b045775b5764a32199b570e21995bf8e"
    },
    "TJ1p": {
        "DC6": "f07962c4076f61d9b36f581567c48326920d4fe441abddcd66be178869b791d0"
    },
}

# Plants that share one change of the runtime.
FLAGS = {"IX0Lx": "IX0C", "DC6xp": "DC6x", "DC6xp-5": "DC6x", "DC6xp-6": "DC6x", "TJ1n": "TJ1", "TJ1p": "TJ1"}
# The whole of O9 is skipped once. The number is the live tickets at that point.
SKIPPED_O9 = {"DC3x": 65, "DC5x": 64, "DC7x": 65}
# Development variants for a comparison predicate. They have no hook.
PREDICATES = {"G17-visit", "G34-after-hold"}
CAPACITY = {"DC6xp-5": 5, "DC6xp-6": 6}
PRODUCTION = {"A429a", "A435", "TJ1p", "DC6xp", "DC6xp-5", "DC6xp-6"}
BOTH = {"A429a", "A435"}

def once(text, old, new):
    require(text.count(old) == 1, "call twin anchor " + old)
    return text.replace(old, new)


def emit(raw, mode, plant):
    import calls
    start = decode(raw)["start"]
    require((mode == "production" and plant in PRODUCTION) or
            (mode == "development" and (plant in BOTH or plant not in PRODUCTION)), "call twin mode")
    require(STARTS[plant].get(start) == digest(raw), "call twin start")
    source, meta = calls.emit(raw, mode)
    text = source.decode()
    flags = meta["flags"]
    if plant in SKIPPED_O9:
        flags.append("-DA1_O9_LIVE=" + str(SKIPPED_O9[plant]))
    else:
        flags.append("-DA1_PLANT_" + FLAGS.get(plant, plant).replace("-", "_"))
    if plant in CAPACITY:
        count = f'nodes,{meta["entry_cells"]},'
        text = once(text, count + f'{meta["T"]},loom_a1_tickets', count + f"{CAPACITY[plant]},loom_a1_tickets")
        meta.update(override=CAPACITY[plant])
    if plant == "A435":
        require(meta["position_bound"] == 3, "CB1 width")
        text = once(text, "loom_a1_positions,1,3};", "loom_a1_positions,1,2};")
        meta.update(shape=[3, 2], position_override=2)
    elif plant == "A429a":
        text = once(text, "if(!a1_step(r,&f,2)) goto stop;", "")
        text = once(text, "pass[2]={frame[1],frame[2]}", "pass[2]={frame[1],frame[1]}")
        meta.update(shape=[1, 1, 2, 2])
    elif plant == "A433p":
        meta.update(shape=[4, 7, True])
    elif plant == "A434":
        text = once(text, 'nodes,8,' + str(meta["T"]) + ',loom_a1_tickets',
                    'nodes,8,8,loom_a1_tickets')
        meta.update(shape=[8, 9], override=8)
    elif plant not in PREDICATES:
        flags.append("-DA1_OBSERVE")
        if plant not in ("IX0Lx", "TP2"):
            flags.append('-DA1_CONTROL="' + plant + '"')
    if plant == "TP2":
        flags.extend(transport_flags(plant, raw))
    if plant in ("CP1", "CP1-move", "CP3a", "CP3b"):
        text = once(text, "frame[1]=(cell){0};",
                    'A1_OBS(r,A1_CONTROL,frame[1].box && frame[1].index==pass[0].index && '
                    'frame[1].gen==pass[0].gen && r->im->tickets[frame[1].index].ordinal==2);')
    source = text.encode()
    meta.update(plant=plant, generated=digest(source), export="none: a planted program")
    return source, meta
