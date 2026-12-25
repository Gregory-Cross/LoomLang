/*
 * The playground's examples: { id, title, text, document }.
 * `text` is for someone who has never seen Loom, `document` is a start document.
 * Classic script (window.LoomExamples) and CommonJS module.
 */
(function (root, make) {
  const examples = make();
  if (typeof module === "object" && module.exports) module.exports = examples;
  else root.LoomExamples = examples;
})(typeof globalThis === "object" ? globalThis : this, function () {
  "use strict";

  /** Writes a start document with one line per pool entry and per site. */
  function start(name, { pool, input, grant, declarations = [], definitions, selection, builtin = [], schedule = "no-external-interruption", profile = "a3a-pair" }) {
    const flat = (value) => JSON.stringify(value);
    const lines = (map, indent, write) => {
      const rows = Object.entries(map).map(([key, value]) => `${indent}  ${flat(key)}: ${write(value)}`);
      return rows.length ? `{\n${rows.join(",\n")}\n${indent}}` : "{}";
    };
    const definition = ({ parameters, root, rules, sites }) => {
      const body = root === undefined ? `"rules": [\n${rules.map((r) => `          ${flat(r)}`).join(",\n")}\n        ]` : `"root": ${flat(root)}`;
      return `{\n        "parameters": ${flat(parameters)},\n        ${body},\n        "sites": ${lines(sites, "        ", flat)}\n      }`;
    };
    return `{
  "batch": "Playground",
  "start": ${flat(name)},
  "context": {
    "admission": "A0", "admission_map": "M0", "build": "B0",
    "descriptors": {"canonical": "K0", "hash": "H0", "profile": ${flat(profile)}},
    "export": "b", "program": ${flat(name)}, "schedule": ${flat(schedule)}, "scope": "serial-root"
  },
  "pool": ${lines(pool, "  ", (value) => (typeof value === "bigint" ? String(value) : flat(value)))},
  "admissions": {"input": ${flat(input)}},
  "offered": ["input"],
  "grant": ${flat(grant)},
  "declarations": ${flat(declarations)},
  "program": {
    "entry": "main",
    "definitions": ${lines(definitions, "    ", definition)}
  },
  "selection": ${flat(selection)},
  "builtin_pool": ${flat(builtin)}
}
`;
  }

  const addTwo = {
    main: {
      parameters: ["x"],
      root: "sum",
      sites: { sum: ["prim", "add", ["left", "right"]], left: ["local", "main.x"], right: ["literal", "two"] },
    },
  };

  return [
    {
      id: "first-run",
      title: "1. A first run",
      text: "This program gives back its input, 5. Even that costs something: one unit of work to enter the program and one to read x. A run starts with two allowances, work (effort spent) and construction (room for new values). Step forward and watch work go from 5 to 3.",
      document: start("first-run", {
        pool: { five: 5 }, input: "five", grant: { W: 5, C: 1 },
        definitions: { main: { parameters: ["x"], root: "read", sites: { read: ["local", "main.x"] } } },
        selection: ["main", "read", 1],
      }),
    },
    {
      id: "add",
      title: "2. Adding two numbers",
      text: "x + 2 with x = 5. Both numbers are read first, one unit each, then added. The work for the addition depends only on how many binary digits the two numbers have, so it is known before the digits are touched. Construction pays for the digits of the answer: 7 is 111 in binary, so three.",
      document: start("add", {
        pool: { five: 5, two: 2 }, input: "five", grant: { W: 40, C: 5 }, definitions: addTwo, selection: ["main", "sum", 1],
      }),
    },
    {
      id: "out-of-work",
      title: "3. Running out of work",
      text: "The same program with less work. The reads are paid, but the addition costs more than is left. Loom never does half a step: the addition is refused, nothing is taken for it, and the run stops with the reason \"work\". This is a normal, repeatable ending, not a crash.",
      document: start("out-of-work", {
        pool: { five: 5, two: 2 }, input: "five", grant: { W: 20, C: 5 }, definitions: addTwo, selection: ["main", "sum", 1],
      }),
    },
    {
      id: "out-of-construction",
      title: "4. Running out of construction",
      text: "The same program again, now with plenty of work but room for only two new binary digits. The answer 7 needs three. Construction is a separate allowance, and work cannot stand in for it.",
      document: start("out-of-construction", {
        pool: { five: 5, two: 2 }, input: "five", grant: { W: 40, C: 2 }, definitions: addTwo, selection: ["main", "sum", 1],
      }),
    },
    {
      id: "let",
      title: "5. Compute once, use twice",
      text: "\"let\" names a value. Here double is x + x, computed and paid once, and then read twice to make a pair. Naming is free; each read costs one unit of work. Writing the addition out twice would have paid for it twice.",
      document: start("let", {
        pool: { six: 6 }, input: "six", grant: { W: 60, C: 10 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "double",
            sites: {
              double: ["let", "sum", "pair"], sum: ["prim", "add", ["a", "b"]], a: ["local", "main.x"], b: ["local", "main.x"],
              pair: ["tuple", ["first", "second"]], first: ["local", "main.double"], second: ["local", "main.double"],
            },
          },
        },
        selection: ["main", "sum", 1],
      }),
    },
    {
      id: "tuples",
      title: "6. Tuples: pick a field, count the fields",
      text: "A tuple is a fixed row of values, written ⟨10,20,30⟩. \"get\" picks a field, counting from 0, so field 1 is 20. \"length\" counts the fields. Picking a field builds nothing new, so it needs no construction.",
      document: start("tuples", {
        pool: { ten: 10, twenty: 20, thirty: 30, one: 1, row: ["tuple", ["ten", "twenty", "thirty"]] }, input: "row", grant: { W: 40, C: 10 },
        definitions: {
          main: {
            parameters: ["row"],
            root: "answer",
            sites: {
              answer: ["tuple", ["field", "count"]], field: ["get", "from", "index"], from: ["local", "main.row"], index: ["literal", "one"],
              count: ["length", "of"], of: ["local", "main.row"],
            },
          },
        },
        selection: ["main", "field", 1],
      }),
    },
    {
      id: "wrong-kind",
      title: "7. Adding a number to a tuple",
      text: "A tuple plus 2 makes no sense, but Loom does not crash. The step costs a little work and answers \"none\", printed option.0(⟨⟩). Asking for field 9 of a short tuple gives the same answer. Programs can carry none along like any other value.",
      document: start("wrong-kind", {
        pool: { ten: 10, two: 2, nine: 9, row: ["tuple", ["ten", "two"]] }, input: "row", grant: { W: 40, C: 10 },
        definitions: {
          main: {
            parameters: ["row"],
            root: "answer",
            sites: {
              answer: ["tuple", ["sum", "field"]], sum: ["prim", "add", ["a", "b"]], a: ["local", "main.row"], b: ["literal", "two"],
              field: ["get", "from", "index"], from: ["local", "main.row"], index: ["literal", "nine"],
            },
          },
        },
        selection: ["main", "sum", 1],
      }),
    },
    {
      id: "compare",
      title: "8. Comparing numbers",
      text: "Comparing answers order.0 (less), order.1 (equal) or order.2 (greater). First 12 with 3: they have different numbers of binary digits, so the sizes decide. Then 12 with 13: same size, so the digits are compared too, and the price is higher.",
      document: start("compare", {
        pool: { twelve: 12, three: 3, thirteen: 13 }, input: "twelve", grant: { W: 100, C: 10 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "answer",
            sites: {
              answer: ["tuple", ["sizes", "digits"]], sizes: ["prim", "compare", ["a", "b"]], a: ["local", "main.x"], b: ["literal", "three"],
              digits: ["prim", "compare", ["c", "d"]], c: ["local", "main.x"], d: ["literal", "thirteen"],
            },
          },
        },
        selection: ["main", "digits", 1],
      }),
    },
    {
      id: "cases",
      title: "9. Labelled values",
      text: "A case is a value with a label. This program declares a choice called parcel with two cases, numbered 0 and 1, and wraps its input as parcel.1(42). The label is part of the value: parcel.0(42) would be something else.",
      document: start("cases", {
        pool: { fortytwo: 42 }, input: "fortytwo", grant: { W: 20, C: 5 }, declarations: [["parcel", 2]],
        definitions: { main: { parameters: ["x"], root: "wrap", sites: { wrap: ["case", "parcel", 1, "read"], read: ["local", "main.x"] } } },
        selection: ["main", "wrap", 1],
      }),
    },
    {
      id: "calls",
      title: "10. Calling your own function",
      text: "main calls twice_plus (a + a + b) two times. A call costs one unit of work, whatever is passed. Every reached step is paid again on the second call, even though the program text is the same: Loom charges for what happens, not for what is written.",
      document: start("calls", {
        pool: { three: 3, four: 4 }, input: "three", grant: { W: 200, C: 20 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "outer",
            sites: {
              outer: ["call", "twice_plus", ["inner", "y"]], inner: ["call", "twice_plus", ["x1", "x2"]],
              x1: ["local", "main.x"], x2: ["local", "main.x"], y: ["literal", "four"],
            },
          },
          twice_plus: {
            parameters: ["a", "b"],
            root: "sum",
            sites: { sum: ["prim", "add", ["double", "b1"]], double: ["prim", "add", ["a1", "a2"]], a1: ["local", "twice_plus.a"], a2: ["local", "twice_plus.a"], b1: ["local", "twice_plus.b"] },
          },
        },
        selection: ["twice_plus", "sum", 2],
      }),
    },
    {
      id: "same-value",
      title: "11. Paying again for an equal value",
      text: "The program forms ⟨x⟩ twice. The two answers have equal contents but separate names: value 1 and value 2. Each formation pays the full price. Reading a value that was already obtained keeps its name, without forming it again.",
      document: start("same-value", {
        pool: { seven: 7 }, input: "seven", grant: { W: 30, C: 10 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "both",
            sites: { both: ["tuple", ["one", "two"]], one: ["tuple", ["a"]], a: ["local", "main.x"], two: ["tuple", ["b"]], b: ["local", "main.x"] },
          },
        },
        selection: ["main", "two", 1],
      }),
    },
    {
      id: "big-numbers",
      title: "12. Numbers of any size",
      text: "Numbers are whole and exact, with no upper limit and nothing below zero. This adds 1 to a 40-digit number, then takes the larger number away from the smaller one. The second answer is 0, because subtraction stops at zero.",
      document: start("big-numbers", {
        pool: { big: 9999999999999999999999999999999999999999n, one: 1 }, input: "big", grant: { W: 2000, C: 300 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "next",
            sites: {
              next: ["let", "sum", "answer"], sum: ["prim", "add", ["a", "b"]], a: ["local", "main.x"], b: ["literal", "one"],
              answer: ["tuple", ["shown", "difference"]], shown: ["local", "main.next"],
              difference: ["prim", "sub", ["c", "d"]], c: ["local", "main.x"], d: ["local", "main.next"],
            },
          },
        },
        selection: ["main", "sum", 1],
      }),
    },
    {
      id: "refused",
      title: "13. Refused before it starts",
      text: "The program uses case number 2 of a choice that has only two cases, 0 and 1. Loom checks this for the whole program before running anything, so the start is refused with a report and nothing is paid.",
      document: start("refused", {
        pool: { five: 5 }, input: "five", grant: { W: 20, C: 5 }, declarations: [["coin", 2]],
        definitions: { main: { parameters: ["x"], root: "wrap", sites: { wrap: ["case", "coin", 2, "read"], read: ["local", "main.x"] } } },
        selection: ["main", "read", 1],
      }),
    },
    {
      id: "interrupted",
      title: "14. Stopped from outside",
      text: "A start document can schedule an interruption, here right after the first read is paid. The run ends with the given cause. The paid part stays paid, and running it again stops at exactly the same place.",
      document: start("interrupted", {
        pool: { five: 5, two: 2 }, input: "five", grant: { W: 40, C: 5 }, definitions: addTwo, selection: ["main", "left", 1],
        schedule: { selection: ["main", "left", 1], after: "commit", cause: "the user pressed stop" },
      }),
    },
    {
      id: "countdown",
      title: "15. Looking inside a case (a3b-pair)",
      text: "\"look at\" checks a label and picks a branch (the rules call this case analysis). This function calls itself until x is no longer greater than 0. Choosing a branch is free; the steps in it are not. This example uses the larger profile a3b-pair, which adds this and the rules of the next two examples.",
      document: start("countdown", {
        profile: "a3b-pair", pool: { three: 3, zero: 0, one: 1 }, input: "three", grant: { W: 300, C: 30 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "look",
            sites: {
              look: ["case_of", "test", "order", [[2, "again"]], "done"], test: ["prim", "compare", ["a", "b"]], a: ["local", "main.x"], b: ["literal", "zero"],
              again: ["call", "main", ["less"]], less: ["prim", "sub", ["c", "d"]], c: ["local", "main.x"], d: ["literal", "one"],
              done: ["local", "main.x"],
            },
          },
        },
        selection: ["main", "again", 1],
      }),
    },
    {
      id: "rules",
      title: "16. A function written as rules (a3b-pair)",
      text: "open has two rules, tried in order: a full box gives its content, an empty one gives 0. The first rule that fits is used.",
      document: start("rules", {
        profile: "a3b-pair", pool: { eight: 8, zero: 0 }, input: "eight", grant: { W: 30, C: 5 }, declarations: [["box", 2]],
        definitions: {
          main: { parameters: ["x"], root: "use", sites: { use: ["call", "open", ["wrap"]], wrap: ["case", "box", 1, "read"], read: ["local", "main.x"] } },
          open: {
            parameters: ["b"],
            rules: [{ patterns: [["con", "box", 1, [["var", "content"]]]], body: "full" }, { patterns: [["con", "box", 0, []]], body: "nothing" }],
            sites: { full: ["local", "open.r0.content"], nothing: ["literal", "zero"] },
          },
        },
        selection: ["main", "use", 1],
      }),
    },
    {
      id: "no-rule",
      title: "17. No rule fits (a3b-pair)",
      text: "The same rules, but now they get a plain number instead of a box. No rule fits, so the run ends in a failure that names the function and what it was given. The call itself was paid.",
      document: start("no-rule", {
        profile: "a3b-pair", pool: { eight: 8, zero: 0 }, input: "eight", grant: { W: 30, C: 5 }, declarations: [["box", 2]],
        definitions: {
          main: { parameters: ["x"], root: "use", sites: { use: ["call", "open", ["read"]], read: ["local", "main.x"] } },
          open: {
            parameters: ["b"],
            rules: [{ patterns: [["con", "box", 1, [["var", "content"]]]], body: "full" }, { patterns: [["con", "box", 0, []]], body: "nothing" }],
            sites: { full: ["local", "open.r0.content"], nothing: ["literal", "zero"] },
          },
        },
        selection: ["main", "use", 1],
      }),
    },
    {
      id: "edition4-divmod",
      title: "18. Edition 4: quotient and remainder",
      text: "17 divided by 5: the answer is the pair ⟨3,2⟩, since 17 = 3 × 5 + 2. The division costs 95 work and 7 construction: 2 for the binary digits of 3, 2 for those of 2, and 3 for the pair. Now open the start document below, change the 17 after \"number\" to 23, and press \"Run this document\". 23 has as many binary digits as 17, so the division costs 95 work again. But the quotient is now 4, one digit longer than 3, and construction rises to 8. Dividing by 0 (put 0 for the 5 after \"divisor\") gives ⟨0,17⟩ for only 10 work and 3 construction, since there is nothing to divide. Otherwise the work follows from the lengths of the two numbers alone; the construction is known only when the answer is.",
      document: start("edition4-divmod", {
        profile: "a4-pair",
        pool: { number: 17, divisor: 5 },
        input: "number",
        grant: { W: 300, C: 40 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "answer",
            sites: { answer: ["prim", "divmod", ["left", "right"]], left: ["local", "main.x"], right: ["literal", "divisor"] },
          },
        },
        selection: ["main", "answer", 1],
      }),
    },
    {
      id: "edition4-others",
      title: "19. Edition 4: the six other new operations",
      text: "A tuple of six answers for 13 and 3: the product, 13 shifted left by 3, 13 shifted right by 3, then and, or, xor. In binary 13 is 1101 and 3 is 11, so \"and\" keeps the last digit alone, the only place where both have a 1. The steps say what each operation does. Compare the prices of the six: the product costs the most work, and the long answer of the shift to the left the most construction.",
      document: start("edition4-others", {
        profile: "a4-pair",
        pool: { number: 13, other: 3 },
        input: "number",
        grant: { W: 1000, C: 100 },
        definitions: {
          main: {
            parameters: ["x"],
            root: "answers",
            sites: {
              answers: ["tuple", ["product", "left", "right", "both", "either", "one"]],
              ...Object.fromEntries(
                [["product", "mul"], ["left", "shl"], ["right", "shr"], ["both", "and"], ["either", "or"], ["one", "xor"]].flatMap(([site, op]) => [
                  [site, ["prim", op, [`${site}-1`, `${site}-2`]]],
                  [`${site}-1`, ["local", "main.x"]],
                  [`${site}-2`, ["literal", "other"]],
                ]),
              ),
            },
          },
        },
        selection: ["main", "product", 1],
      }),
    },
  ];
});
