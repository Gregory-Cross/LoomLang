# Three ordinary large examples: reading pages

These excerpts accompany the complete source, canonical pretty text and minified JSON files in examples/. They are deliberately short illustrative excerpts of the indicated files; the full documents are the measured artifacts, not these snippets. The "document" columns count one complete UTF-8 JSON document including the LF.

## Page 1 — wide tuple, 151 expression sites

Text (excerpt):
    input 3;
    entry main;
    main(x)=tuple(
      add(x,0),
      add(x,1),
      add(x,2),
      ...
      add(x,49)
    );

Resolved node excerpt:
    s0 -> ["tuple",["s1","s4","s7",...]]
    s1 -> ["prim","add",["s2","s3"]]
    s2 -> ["local","main.x"]
    s3 -> ["literal","p1"]
    s4 -> ["prim","add",["s5","s6"]]

50 positions, 50 distinct written add sites, two operands each; direct source 678 bytes, JSON 5,632 bytes.

## Page 2 — nested arithmetic, 225 expression sites

Text (excerpt):
    input 3;
    entry main;
    main(x)=tuple(
      compare(sub(x,0),add(x,1)),
      compare(sub(x,1),add(x,1)),
      ...
      compare(sub(x,31),add(x,1))
    );

Resolved node excerpt:
    s0 -> ["tuple",["s1","s8","s15",...]]
    s1 -> ["prim","compare",["s2","s5"]]
    s2 -> ["prim","sub",["s3","s4"]]
    s3 -> ["local","main.x"]
    s4 -> ["literal","p1"]
    s5 -> ["prim","add",["s6","s7"]]

32 expressions of seven sites each, one tuple root. Repeated add(x,1) remains a distinct written subtree in each position. Direct source 1,020 bytes, JSON 7,902 bytes.

## Page 3 — named helpers, 201 expression sites

Text (excerpt):
    input 3;
    entry main;
    main(x)=tuple(f0(x),f1(x),...,f39(x));
    f0(v)=add(v,0);
    f1(v)=add(v,1);
    ...
    f39(v)=add(v,39);

Resolved node excerpt:
    main.s0 -> ["tuple",["s1","s3","s5",...]]
    main.s1 -> ["call","f0",["s2"]]
    main.s2 -> ["local","main.x"]
    f0.s0   -> ["prim","add",["s1","s2"]]
    f0.s1   -> ["local","f0.v"]

40 calls with one argument each, plus 40 three-site helper bodies and one tuple root. Direct source 1,007 bytes, JSON 8,390 bytes. Independent per-definition numbering and explicit resolved binder references avoid accidental name collision between definitions.
