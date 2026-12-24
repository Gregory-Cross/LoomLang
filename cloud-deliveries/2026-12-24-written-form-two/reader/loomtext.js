/*
 * A second reader for the text form of Loom, written from the pages alone (EXACT.md, 03-GRAMMAR.md).
 *   LoomText.read(text) -> { doc, lines }, or throws LoomText.Refused { line, message }
 *   LoomText.raw(doc)   -> compact JSON
 * Stages: scan (signs) -> parse (form) -> constants -> place (names, meaning, sites, pool) -> document.
 * G<n> is a number in GAPS2.md.
 */
(function (root, make) {
  const made = make();
  if (typeof module === "object" && module.exports) module.exports = made;
  else root.LoomText = made;
})(typeof globalThis === "object" ? globalThis : this, function () {
  "use strict";

  class Refused extends Error {
    constructor(line, message) { super(message); this.name = "Refused"; this.line = line; }
  }
  const refuse = (line, message) => { throw new Refused(line, message); };

  const DEEP = 250; // expressions inside each other (G25)
  const OPERATIONS = { compare: 2, length: 1, divmod: 2, shl: 2, shr: 2, and: 2, or: 2, xor: 2 };
  const RESERVED = new Set(["let", "if", "then", "else", "case", "of", "is", "not", "const", ...Object.keys(OPERATIONS)]);
  const LINES = new Set(["edition", "entry", "choice", "input", "grant", "start", "select", "builtin", "rules", "order"]);
  /** The number of `order` in the arm, and whether the then-part stands in it. */
  const COMPARE = { "=": [1n, true], "<": [0n, true], ">": [2n, true], "!=": [1n, false], ">=": [0n, false], "<=": [2n, false] };

  // ------------------------------------------------------------------ scan

  const HIDDEN = /(?! )[\p{C}\p{Z}\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180F\u2800\u3164\uFE00-\uFE0F\uFFA0\u{E0100}-\u{E01EF}]/u;
  const NAME = "[A-Za-z_][A-Za-z0-9_]*";
  const PIECE = new RegExp(`( +|#.*)|(?:(${NAME})|'((?:[^']|'')*)')(?:\\.([0-9]+))?|(0b[01]+|[0-9]+)|(->|<=|>=|!=|[-+*=<>()[\\],:;])`, "uy");

  /** Tokens { t, v, line, col, end, first, indent }; t is "name", "pick" (a case), "number", "binary", or the sign or reserved word itself. */
  function scan(text) {
    const tokens = [];
    text.split(/\r?\n/).forEach((row, i) => {
      const line = i + 1;
      const bad = HIDDEN.exec(row);
      if (bad) refuse(line, `a hidden sign, U+${bad[0].codePointAt(0).toString(16).toUpperCase().padStart(4, "0")}`);
      const wide = /[\u{10000}-\u{10FFFF}]/u.test(row); // columns count characters
      const digits = (s, base = "") => (/^0./.test(s) ? refuse(line, `${base}${s} has a zero too many in front`) : BigInt(base + s));
      let indent = 0;
      for (let at = 0; at < row.length; at = PIECE.lastIndex) {
        PIECE.lastIndex = at;
        const m = PIECE.exec(row);
        if (!m) refuse(line, `the sign ${String.fromCodePoint(row.codePointAt(at))} has no meaning here`);
        const [all, skip, bare, inQuotes, number, numeral, sign] = m;
        if (skip) continue;
        if ((numeral || number !== undefined) && /[A-Za-z0-9_]/.test(row[PIECE.lastIndex] ?? "")) refuse(line, "a name can't begin with a digit");
        if (number !== undefined && row[PIECE.lastIndex] === ".") refuse(line, "the sign . has no meaning here");
        const col = (wide ? [...row.slice(0, at)].length : at) + 1;
        const token = { t: sign, v: sign, line, col, end: PIECE.lastIndex, from: at, first: !indent, indent: indent ||= col, all };
        if (numeral?.startsWith("0b")) Object.assign(token, { t: "binary", v: digits(numeral.slice(2), "0b") });
        else if (numeral) Object.assign(token, { t: "number", v: digits(numeral) });
        else if (!sign) {
          if (/["\\]/.test(inQuotes ?? "")) refuse(line, `a quoted name has no backslash and no "`);
          token.quoted = bare === undefined;
          token.v = bare ?? inQuotes.replace(/''/g, "'");
          token.t = number !== undefined ? "pick" : RESERVED.has(bare) ? bare : "name";
          if (number !== undefined && RESERVED.has(bare)) refuse(line, `${bare} is a word of Loom; a choice of this name needs quotes`);
          if (number !== undefined) token.n = digits(number);
        }
        tokens.push(token);
      }
    });
    return tokens;
  }

  // ----------------------------------------------------------------- parse

  function parse(tokens) {
    let p = 0, end = 0; // the next token, and the end of this item
    let brackets = 0, nested = 0;
    let closed = false; // in a part that began in the line of its let, then, else or arm: no `;` here
    const nothing = { t: "", v: "nothing more", all: "nothing more", first: false, col: 0 };

    const peek = (ahead = 0) => (p + ahead < end ? tokens[p + ahead] : { ...nothing, line: tokens[end - 1].line });
    const is = (t) => peek().t === t;
    const take = (t) => (is(t) ? tokens[p++] : null);
    const wrong = (what) => refuse(peek().line, `expected ${what}, found ${peek().all}`);
    const need = (t, what = t) => take(t) ?? wrong(what);
    const name = (what = "a name") => need("name", what);
    const number = (what = "a number") => need("number", what).v;
    const node = (k, line, more) => {
      const depth = 1 + Object.values(more).flat().reduce((d, x) => Math.max(d, x?.depth ?? 0), 0);
      return depth > DEEP ? refuse(line, "too deep: give a part of it a name with let") : { k, line, depth, ...more };
    };
    const deeper = (work) => {
      if (++nested > DEEP) refuse(peek().line, "too deep: give a part of it a name with let");
      const made = work();
      nested--;
      return made;
    };
    const bracket = (close, work) => {
      const kept = closed;
      closed = false;
      brackets++;
      const made = work();
      need(close);
      brackets--;
      closed = kept;
      return made;
    };
    const listed = (close, one) => bracket(close, () => {
      const made = [];
      if (!is(close)) do made.push(one()); while (take(","));
      return made;
    });
    const caseHead = () => {
      const t = need("pick", "a case such as option.1");
      return !t.quoted && RESERVED.has(t.v) ? refuse(t.line, `${t.v} is a reserved word`) : { choice: t.v, n: t.n, line: t.line };
    };
    const content = () => (take("(") ? bracket(")", () => name("a name for the content")) : null);
    const semicolon = () => {
      if (!is(";")) return false;
      if (closed) refuse(peek().line, "a ; can't end anything in a part that began in the same line; use brackets or new lines");
      return !!tokens[p++];
    };

    // --- blocks

    /** What stands inside a let, then, else or arm whose line has this indentation. */
    const part = (indent) => {
      const t = peek(), kept = closed;
      if (t.first && t.col <= indent) refuse(t.line, `this line belongs further right than column ${indent}`);
      closed ||= !t.first;
      const made = block();
      closed = kept;
      return made;
    };
    const block = () => deeper(() => {
      const steps = [];
      for (;;) {
        const at = peek();
        const label = at.t === "name" && peek(1).t === ":" && ["if", "case", "let"].includes(peek(2).t) ? at : null;
        if (label) p += 2;
        let made;
        if (is("let")) {
          if (label) refuse(peek().line, "a let has its name already");
          p++;
          const v = name("a name after let");
          need("=");
          made = node("let", at.line, { name: v, value: part(at.indent) });
        } else if (is("if")) made = question(at, label);
        else {
          const answer = is("case") ? cases(at, label) : sum();
          if (!steps.length) return answer;
          const inner = answer.k === "block" ? answer : { steps: [], answer }; // spare brackets
          return node("block", steps[0].line, { steps: [...steps, ...inner.steps], answer: inner.answer });
        }
        if (made.else) return steps.length ? node("block", steps[0].line, { steps, answer: made }) : made;
        steps.push(made);
        const t = peek();
        if (semicolon() || (t.first && t.col === at.col && ![")", "]", ">", ","].includes(t.t))) continue;
        const gone = !t.first || [")", "]", ">", ","].includes(t.t);
        refuse(gone ? at.line : t.line, !gone ? `${t.all} stands in the wrong place, column ${t.col}`
          : made.k === "let" ? "this let has no line below it" : "this if has no else, and no line below it says what holds otherwise");
      }
    });

    const question = (at, label) => {
      const word = tokens[p++];
      const cols = [at.col];
      const before = tokens[p - (label ? 4 : 2)];
      if (before?.t === "then" && !at.first) refuse(at.line, "an if right after then stands in brackets or in a new line");
      if (before?.t === "else" && !label && !at.first) cols.push(before.col);
      const a = sum();
      const sign = peek();
      let test;
      if (COMPARE[sign.t]) {
        p++;
        test = { op: sign.t, on: node("prim", sign.line, { op: "compare", a, b: sum() }) };
      } else {
        need("is", "= != < <= > >= or is");
        const not = !!take("not");
        const head = caseHead();
        const touching = !not && peek().from === tokens[p - 1].end && peek().line === tokens[p - 1].line;
        test = { not, head, name: touching ? content() : null, on: a };
      }
      need("then");
      const yes = part(word.indent);
      const e = peek();
      const mine = e.t === "else" && peek(1).t !== "->";
      if (mine && e.first && !cols.includes(e.col)) refuse(e.line, `this else would belong to the if of line ${at.line}, but it doesn't stand in its column (${at.col})`);
      if (mine) p++;
      return node("if", at.line, { label, test, on: test.on, then: yes, else: mine ? part(e.indent) : null });
    };

    const cases = (at, label) => {
      const word = tokens[p++];
      const on = sum();
      let choice = take("of") ? name("a choice").v : null;
      const start = peek();
      if (!semicolon() && !(start.first && start.col > word.indent)) refuse(start.first && armAt(0) ? start.line : at.line, "below a case stand lines such as truth.1 -> ... or else -> ..., further right than it");
      if (!armAt(0)) refuse(at.line, "below a case stand lines such as truth.1 -> ... or else -> ...");
      const { col } = peek();
      const arms = [];
      let other = null;
      do {
        const t = peek();
        if (take("else")) {
          need("->");
          other = part(t.indent);
          break;
        }
        const head = caseHead();
        choice ??= head.choice;
        if (choice !== head.choice) refuse(t.line, `this case asks about ${choice}, not ${head.choice}`);
        if (arms.some((a) => a.head.n === head.n)) refuse(t.line, `${choice}.${head.n} stands twice in this case`);
        const given = content();
        need("->");
        arms.push({ head, name: given, body: part(t.indent) });
      } while ((peek().first && peek().col === col && armAt(0)) || (is(";") && armAt(1) && semicolon()));
      if (choice === null) refuse(at.line, "nothing here says which choice this case asks about");
      return node("case_of", at.line, { label, on, choice, arms, bodies: arms.map((a) => a.body), else: other });
    };
    const armAt = (i) => peek(i).t === "pick" || (peek(i).t === "else" && peek(i + 1).t === "->");

    // --- sums

    const goesOn = (from) => !peek().first || brackets > 0 || peek().col > from.indent;
    const sum = () => {
      const from = peek();
      let left = product();
      for (let before = null; (is("+") || is("-")) && goesOn(from);) {
        const { t, line } = tokens[p++];
        if (before && before !== t) refuse(line, "+ beside - needs parentheses, as in (a - b) + c");
        before = t;
        left = node("prim", line, { op: t === "+" ? "add" : "sub", a: left, b: product() });
      }
      return left;
    };
    const product = () => {
      const from = peek();
      let left = item();
      while (is("*") && goesOn(from)) left = node("prim", tokens[p++].line, { op: "mul", a: left, b: item() });
      return left;
    };
    const item = () => {
      const label = is("name") && peek(1).t === ":" ? peek() : null;
      if (label) p += 2;
      if (label && is("name") && peek(1).t === ":") refuse(peek().line, "an expression has one name at most");
      let made = atom();
      while (is("[") && !peek().first) made = node("get", tokens[p++].line, { a: made, b: bracket("]", block) });
      if (!label) return made;
      if (made.label || (made.k === "block" && made.steps[0].k === "let")) refuse(label.line, "an expression has one name at most, and a let has its own");
      if (made.k === "block") { // its first part is a guard
        const [head, ...rest] = made.steps;
        return head.label ? refuse(label.line, "an expression has one name at most") : { ...made, steps: [{ ...head, label }, ...rest] };
      }
      return { ...made, label };
    };
    const atom = () => {
      const t = peek();
      if (take("number")) return node("number", t.line, { v: t.v });
      if (take("(")) return bracket(")", block);
      if (take("<")) return node("tuple", t.line, { items: listed(">", block) });
      if (take("const")) return node("const", t.line, { v: name().v });
      const calls = () => !peek().first && take("(");
      if (is("pick")) return node("case", t.line, { head: caseHead(), content: calls() ? bracket(")", block) : null });
      if (take("name")) return calls() ? node("call", t.line, { v: t.v, args: listed(")", block) }) : node("name", t.line, { v: t.v, quoted: t.quoted });
      if (!Object.hasOwn(OPERATIONS, t.t)) wrong("an expression");
      p++;
      if (!calls()) refuse(t.line, `${t.t} needs its values in brackets, in the same line`);
      const [a, b, ...more] = listed(")", block);
      const count = OPERATIONS[t.t];
      if (!a || !b === (count === 2) || more.length) refuse(t.line, `${t.t} takes ${count === 1 ? "one value" : "two values"}`);
      return b ? node("prim", t.line, { op: t.t, a, b }) : node("length", t.line, { a });
    };

    // --- items

    const constant = () => deeper(() => {
      const t = peek();
      if (take("number")) return node("number", t.line, { v: t.v });
      if (take("name")) return node("name", t.line, { v: t.v });
      if (take("<")) return node("tuple", t.line, { items: listed(">", constant) });
      if (!is("pick")) wrong("a number, a tuple, a case or a constant");
      return node("case", t.line, { head: caseHead(), content: !peek().first && take("(") ? bracket(")", constant) : null });
    });
    const pattern = (seen) => deeper(() => {
      if (is("name")) {
        const { v, line } = tokens[p++];
        if (seen.has(v)) refuse(line, `${v} stands twice on the left`);
        seen.add(v);
        return v;
      }
      const head = caseHead();
      return { head, inner: !peek().first && take("(") ? bracket(")", () => pattern(seen)) : null };
    });
    const word = () => (is("name") || RESERVED.has(peek().t) ? tokens[p++].v : wrong("a name"));
    const words = () => {
      const made = [];
      while (p < end) made.push(word());
      return made;
    };

    const found = { constants: new Map(), defs: new Map(), choices: new Map([["option", 2n], ["order", 3n], ["truth", 2n]]), declared: [], builtin: [], orders: new Map() };
    const once = (map, key, value, line) => (map.has(key) ? refuse(line, `there is a line for ${key} already`) : map.set(key, value));
    const single = new Map();
    const readers = {
      edition: () => ({ n: [3n, 4n].includes(peek().v) ? tokens[p++].v : wrong("3 or 4") }),
      entry: () => ({ name: name().v }),
      input: () => ({ value: constant() }),
      grant: () => ({ W: number("the work"), C: number("the construction") }),
      start: () => ({ batch: name().v, name: name().v }),
      select: () => ({ of: [name().v, name("the name of a site").v, number()] }),
    };
    const readItem = () => {
      const at = peek();
      const { line } = at;
      if (at.col !== 1) refuse(line, "a line of its own begins in column 1");
      const v = name("a definition, a constant or a line such as input").v;
      if (at.t === "name" && !at.quoted && LINES.has(v) && !is("(")) {
        if (is("=")) refuse(line, `${v} is written without =; a constant of this name needs quotes`);
        if (readers[v]) {
          if (single.has(v)) refuse(line, `there is a line ${v} already`);
          single.set(v, { line, ...readers[v]() });
        } else if (v === "choice") {
          const choice = name(), count = number("the number of cases");
          once(found.choices, choice.v, count, choice.line);
          found.declared.push([choice.v, count]);
        } else if (v === "builtin") {
          if (single.has(v)) refuse(line, "there is a line builtin already");
          single.set(v, (found.builtin = words()));
        }
        else if (v === "rules") {
          const def = name();
          need("(");
          const params = new Set();
          listed(")", () => pattern(params));
          if (!params.size) refuse(line, "a definition needs a parameter");
          once(found.defs, def.v, { name: def.v, line, ruled: true, params: [...params], rows: [] }, def.line);
        } else {
          need("of");
          const def = name();
          const site = take("(") ? !!need(")") : !["definitions", "program", "document"].includes(def.v);
          need(":");
          once(found.orders, `${site ? "f " : ""}${def.v}`, { line, site, v: def.v, words: words() }, line);
        }
        return;
      }
      if (take("=")) {
        const it = { name: v, line };
        once(found.constants, v, it, line);
        const b = take("binary");
        it.value = b ? node("number", b.line, { v: b.v, binary: true }) : constant();
        return;
      }
      if (peek().first || !take("(")) refuse(line, `after ${v} in column 1 stands ( or =, in the same line`);
      const known = found.defs.get(v);
      if (known && !known.ruled) refuse(line, `there is a definition ${v} already, and it isn't one by rules`);
      const seen = new Set();
      const heads = listed(")", () => pattern(seen));
      if (!heads.length) refuse(line, "a definition needs a parameter");
      if (known && known.params.length !== heads.length) refuse(line, `${v} takes ${known.params.length}, not ${heads.length}`);
      need("=");
      const ruled = heads.some((h) => typeof h !== "string");
      const def = known ?? { name: v, line, ruled, params: ruled ? heads.map((_, i) => `p${i + 1}`) : heads, rows: [] };
      found.defs.set(v, def);
      def.rows.push({ heads, line, body: block() });
    };

    while (p < tokens.length) {
      end = p + 1;
      while (end < tokens.length && !(tokens[end].first && tokens[end].col === 1)) end++;
      readItem();
      if (p < end) refuse(peek().line, peek().first ? `this line begins in column ${peek().col}, where nothing goes on` : `${peek().all} is not expected here`);
    }
    return { ...found, ...Object.fromEntries(single) };
  }

  // --------------------------------------------------------------- meaning

  const ORDER = Symbol("members in order");
  /** A plain object. JavaScript moves members like "7" to the front, so their order is kept beside it. */
  function object(pairs) {
    const made = {};
    for (const [key, value] of pairs) Object.defineProperty(made, key, { value, enumerable: true, writable: true, configurable: true });
    if (pairs.some(([key]) => /^\d+$/.test(key))) Object.defineProperty(made, ORDER, { value: pairs.map(([key]) => key) });
    return made;
  }

  function write(found) {
    const { constants, defs, choices, orders } = found;
    const edition = found.edition?.n ?? 3n;
    const checkCase = ({ choice, n, line }) => {
      if (!choices.has(choice)) refuse(line, `there is no choice ${choice}`);
      if (n >= choices.get(choice)) refuse(line, `${choice} has ${choices.get(choice)} cases, counted from 0`); // G21
    };

    // --- values and the pool

    const values = new Map(), pool = new Map();
    const intern = (key, form, kids, text) => {
      const long = text.length > 1e6 || kids.some((k) => k.text === null);
      if (!values.has(key)) values.set(key, { id: values.size, form, kids, text: long ? null : text });
      return values.get(key);
    };
    const tuple = (kids) => intern(`t${kids.map((k) => k.id)}`, "tuple", kids, `<${kids.map((k) => k.text).join(", ")}>`);
    const valueOf = (n) => {
      switch (n.k) {
        case "number": return intern(`n${n.v}`, n.binary ? ["natural", BigInt(n.v.toString(2).length), [...n.v.toString(2)].reverse().join("")] : n.v, [], `${n.v}`);
        case "tuple": return tuple(n.items.map(valueOf));
        case "name": return constantOf(n.v, n.line);
        default: {
          checkCase(n.head);
          const { choice, n: k } = n.head;
          const kid = n.content ? valueOf(n.content) : tuple([]);
          const shown = new RegExp(`^${NAME}$`).test(choice) && !RESERVED.has(choice) ? choice : `'${choice.replace(/'/g, "''")}'`;
          return intern(`c${k},${kid.id},${choice}`, ["case", choice, choices.get(choice), k], [kid], `${shown}.${k}${kid.text === "<>" ? "" : `(${kid.text})`}`);
        }
      }
    };
    let chained = 0;
    const constantOf = (name, line) => {
      const it = constants.get(name) ?? refuse(line, `there is no constant ${name}`);
      if (it.open) refuse(it.line, `the constant ${name} contains itself`);
      if (it.made) return it.made;
      it.open = true;
      if (++chained > DEEP) refuse(it.line, "too many constants stand inside each other");
      it.made = valueOf(it.value);
      chained--;
      it.open = false;
      return it.made;
    };
    const formOf = ({ form, kids }, line) => (form === "tuple" ? ["tuple", kids.map((k) => labelOf(k, line))] : kids.length ? [...form, labelOf(kids[0], line)] : form);
    const labelOf = (value, line) => {
      if (value.constant !== undefined) return value.constant;
      if (!value.placed) {
        if (value.text === null) refuse(line, "this value is too long to be written out as its own label: make it a constant");
        const form = formOf(value, line);
        if (pool.has(value.text)) refuse(line, `a constant is called ${value.text} and has another value`); // G11
        value.placed = true;
        pool.set(value.text, form);
      }
      return value.text;
    };
    for (const it of constants.values()) {
      const made = constantOf(it.name, it.line);
      if (made.constant !== undefined) refuse(it.line, `${it.name} has the same value as ${made.constant}`);
      made.constant = it.name;
      pool.set(it.name, null);
    }
    for (const it of constants.values()) pool.set(it.name, formOf(it.made, it.line));

    // --- definitions

    const lines = [], definitions = [];
    const analysis = (n) => ["if", "case_of"].includes(n.k) || (n.k === "block" && (n.steps.some((s) => s.k === "if") || analysis(n.answer)));
    const givenName = (n) => (n.k === "block" ? n.steps[0].name?.v ?? n.steps[0].label?.v : n.label?.v);
    const plain = (n) => JSON.stringify(n, (key, x) => (["line", "depth", "col", "end", "from", "first", "indent", "all"].includes(key) ? undefined : typeof x === "bigint" ? `${x}n` : x));
    const OF_4 = new Set(["mul", "divmod", "shl", "shr", "and", "or", "xor"]);

    const define = (def) => {
      const sites = new Map();
      const checkName = (name, line) => {
        if (name === "" || name === "entry" || name.includes(".")) refuse(line, `'${name}' can't be a name here: it is empty, entry, or has a dot`);
      };
      lines.push([`${def.name}.entry`, def.line]);
      if (def.ruled && !def.rows.length) refuse(def.line, `${def.name} has no rules`);
      if (def.name === "" || def.name.includes(".")) refuse(def.line, "the name of a definition isn't empty and has no dot");
      def.params.forEach((name) => checkName(name, def.line));
      /** A new site with a place of its own among the sites; its form is filled in later. */
      const site = (name, line) => {
        checkName(name, line);
        if (sites.has(name) || def.params.includes(name)) refuse(line, `the name ${name} is taken in ${def.name}`);
        if ([...name].length > 400) refuse(line, "the name of this site has more than 400 characters: give a part a name with let");
        const form = [];
        sites.set(name, form);
        lines.push([`${def.name}.${name}`, line]);
        return form;
      };

      const patternOf = (h) => {
        if (typeof h === "string") return ["var", h];
        checkCase(h.head);
        return ["con", h.head.choice, h.head.n, h.inner === null ? [] : [patternOf(h.inner)]];
      };
      const rules = def.rows.map((row) => ({ patterns: row.heads.map(patternOf) }));

      let scope, left; // name -> name in full; the names on the left
      const bind = (name, full) => {
        const had = scope.get(name);
        scope.set(name, full);
        return () => (had === undefined ? scope.delete(name) : scope.set(name, had));
      };
      const inArm = (name, full, work) => {
        const undo = [bind(full, full)];
        if (name) {
          if (scope.has(name.v) || left.has(name.v)) refuse(name.line, `${name.v} means something here already`);
          undo.push(bind(name.v, full));
        }
        const made = work();
        undo.reverse().forEach((u) => u());
        return made;
      };

      /** Writes the expression and its parts; gives the name of its site. */
      const place = (n, way) => {
        if (n.k !== "block") return single(n, way);
        const undo = [];
        let guards = 0, first, link = () => {};
        const next = (name) => { first ??= name; link(name); };
        for (const s of n.steps) {
          if (s.k === "let") {
            const { v, quoted } = s.name;
            const form = site(v, s.line);
            next(v);
            form.push("let", place(s.value, `${v}-is`), null);
            if (!quoted && scope.has(v)) refuse(s.line, `${v} means something here already`);
            undo.push(bind(v, v));
            link = (name) => { form[2] = name; };
          } else {
            guards++;
            const name = s.label?.v ?? `${way}-if${guards}`;
            const form = site(name, s.line);
            next(name);
            const { then, straight } = ask(s, name, form);
            if (straight) then();
            else undo.push(then);
            link = (rest) => { if (straight) form[4] = rest; else form[3][0][1] = rest; };
          }
        }
        next(single(n.answer, way));
        while (undo.length) undo.pop()(); // also the then-parts that stand behind the rest
        return first;
      };
      const ask = (n, name, form) => {
        const { op, head, not } = n.test;
        if (head) checkCase(head);
        const [k, straight] = head ? [head.n, !not] : COMPARE[op];
        form.push("case_of", place(n.on, `${name}-look`), head ? head.choice : "order", [[k, null]], null);
        const put = (side, made) => { if (side) form[3][0][1] = made; else form[4] = made; };
        const body = () => place(n.then, `${name}-then`);
        return { straight, put, then: () => put(straight, straight && head ? inArm(n.test.name, `${name}.b0`, body) : body()) };
      };
      const single = (n, way) => {
        const name = n.label?.v ?? way;
        const form = site(name, n.line);
        const part = (kid, step) => place(kid, `${name}-${step}`);
        const operand = (kid) => { if (analysis(kid)) refuse(n.line, "an if or case can't be an operand: give it a name with let"); };
        const literal = () => form.push("literal", labelOf(valueOf(n), n.line));
        switch (n.k) {
          case "number": literal(); break;
          case "const": form.push("literal", constants.has(n.v) || pool.has(n.v) ? n.v : refuse(n.line, `there is no constant ${n.v}`)); break;
          case "name": {
            const full = scope.get(n.v), constant = !n.quoted && constants.has(n.v);
            if (constant && full !== undefined) refuse(n.line, `${n.v} means two things here; write '${n.v}' or const ${n.v}`);
            if (constant) form.push("literal", n.v);
            else form.push("local", `${def.name}.${full ?? refuse(n.line, `nothing here has the name ${n.v}`)}`);
            break;
          }
          case "tuple": form.push("tuple", []); n.items.forEach((x, i) => form[1].push(part(x, i))); break;
          case "case":
            if (!n.content) { literal(); break; }
            checkCase(n.head);
            form.push("case", n.head.choice, n.head.n, part(n.content, "in"));
            break;
          case "call": {
            const target = defs.get(n.v) ?? refuse(n.line, `there is no definition ${n.v}`);
            if (target.params.length !== n.args.length) refuse(n.line, `${n.v} takes ${target.params.length}, not ${n.args.length}`);
            form.push("call", n.v, []);
            n.args.forEach((x, i) => form[2].push(part(x, i)));
            break;
          }
          case "prim": {
            if (OF_4.has(n.op) && edition < 4n) refuse(n.line, `${n.op === "mul" ? "*" : n.op} came with edition 4; write a line edition 4`);
            operand(n.a);
            operand(n.b);
            const a = part(n.a, "left");
            const shared = givenName(n.a) !== undefined && givenName(n.a) === givenName(n.b) && plain(n.a) === plain(n.b);
            form.push("prim", n.op, [a, shared ? a : part(n.b, "right")]);
            break;
          }
          case "length": operand(n.a); form.push("length", part(n.a, "of")); break;
          case "get": operand(n.a); operand(n.b); form.push("get", part(n.a, "of"), part(n.b, "at")); break;
          case "if": {
            const { straight, put, then } = ask(n, name, form);
            const other = () => put(!straight, part(n.else, "else"));
            (straight ? [then, other] : [other, then]).forEach((work) => work());
            break;
          }
          case "case_of": {
            if (!choices.has(n.choice)) refuse(n.arms[0]?.head.line ?? n.line, `there is no choice ${n.choice}`);
            n.arms.forEach((arm) => checkCase(arm.head));
            form.push("case_of", part(n.on, "look"), n.choice, [], null);
            n.arms.forEach(({ head, name: given, body }, i) => form[3].push([head.n, inArm(given, `${name}.b${i}`, () => part(body, head.n))]));
            if (n.else) form[4] = part(n.else, "else");
            else if (BigInt(n.arms.length) < choices.get(n.choice)) refuse(n.line, `${n.choice} has ${choices.get(n.choice)} cases, but only ${n.arms.length} stand here: add the others, or else -> ...`);
          }
        }
        return name;
      };

      def.rows.forEach((row, r) => {
        left = new Set(row.heads.flatMap(function names(h) { return h === null ? [] : typeof h === "string" ? [h] : names(h.inner); }));
        scope = new Map();
        for (const name of left) for (const known of def.ruled ? [name, `r${r}.${name}`] : [name]) scope.set(known, def.ruled ? `r${r}.${name}` : name);
        rules[r].body = place(row.body, def.ruled ? `rule-${r}` : "body");
      });
      definitions.push({ def, sites, body: def.ruled ? ["rules", rules] : ["root", rules[0].body] });
    };
    defs.forEach(define);

    // --- the lines around, and the document

    const { input, grant, start } = found;
    const entry = found.entry?.name ?? "main";
    const main = defs.get(entry) ?? refuse(found.entry?.line ?? 1, `there is no definition ${entry}`);
    if (main.ruled || main.params.length !== 1) refuse(main.line, `the program begins with ${entry}, which needs one parameter and no rules`);
    for (const name of found.builtin) if (!constants.has(name)) refuse(1, `builtin: there is no constant ${name}`);
    const whole = input || grant || start;
    if (whole && !(input && grant)) refuse(1, `there is no line ${input ? "grant" : "input"}`);
    const label = input && labelOf(valueOf(input.value), input.line);

    const ordered = (key, pairs, alias = (w) => w) => {
      const order = orders.get(key);
      if (!order) return object(pairs);
      const members = new Map(pairs), wish = order.words.map(alias);
      if (new Set(wish).size !== members.size || wish.length !== members.size || !wish.every((w) => members.has(w))) refuse(order.line, "an order names each member once: " + [...members.keys()].join(" "));
      return object(wish.map((w) => [w, members.get(w)]));
    };
    for (const { site, v, line } of orders.values()) if (site && !defs.has(v)) refuse(line, `there is no definition ${v}`);
    const program = ordered("program", [["entry", entry], ["definitions", object(definitions.map(({ def, sites, body }) => {
      const members = [["parameters", def.params], body, ["sites", ordered(`f ${def.name}`, [...sites])]];
      return [def.name, ordered("definitions", members, (w) => (w === "root" || w === "rules" ? body[0] : w))];
    }))]]);
    const descriptors = { canonical: "K0", hash: "H0", profile: edition === 4n ? "a4-pair" : "a3b-pair" };
    const { declared, builtin } = found;
    const doc = ordered("document", whole ? [
      ["batch", start?.batch ?? "mine"], ["start", start?.name ?? "program"],
      ["context", { admission: "A0", admission_map: "M0", build: "B0", descriptors, export: "b", program: "P0", schedule: "no-external-interruption", scope: "serial-root" }],
      ["pool", object([...pool])], ["admissions", { input: label }], ["offered", ["input"]], ["grant", { W: grant.W, C: grant.C }],
      ["declarations", declared], ["program", program], ["selection", found.select?.of ?? [entry, "entry", 1n]], ["builtin_pool", builtin],
    ] : [["program", program], ["declarations", declared], ["builtin_pool", builtin], ["pool", object([...pool])]]);
    return { doc, lines: object(lines) };
  }

  function raw(value) {
    if (typeof value === "bigint") return value.toString();
    if (Array.isArray(value)) return `[${value.map(raw).join(",")}]`;
    if (value === null || typeof value !== "object") return JSON.stringify(value);
    return `{${(value[ORDER] ?? Object.keys(value)).map((key) => `${JSON.stringify(key)}:${raw(value[key])}`).join(",")}}`;
  }

  function read(text) {
    try {
      return write(parse(scan(text)));
    } catch (e) { // DEEP keeps the stack small; this is the net below it, also for a number beyond a BigInt
      if (e instanceof RangeError) refuse(1, "the text is too large or nested too deeply for this reader");
      throw e;
    }
  }

  return { read, raw, Refused };
});
