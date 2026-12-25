/*
 * An evaluator for editions 3 and 4 of Loom, for the browser playground.
 *
 * Written from the rules: compiler/m2/editions/E3/EDITION.md and REFERENCE.md,
 * compiler/m2/editions/E4/EDITION.md (its tags begin with "E4-"),
 * reference/ocaml/PROGRAM-INPUT.md and the pages in docs/spec/evaluator/.
 * It is not a port of the OCaml evaluator. Short tags such as "E3-b" name the
 * section of EDITION.md a piece of code follows; "PI" is PROGRAM-INPUT.md.
 *
 * Every number of the language is a BigInt. A plain JavaScript number is used
 * only as a position in a host array or string.
 *
 * Works as a classic script (window.Loom) and as a CommonJS module.
 */
(function (root, make) {
  const api = make();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.Loom = api;
})(typeof globalThis === "object" ? globalThis : this, function () {
  "use strict";

  /** The document is not a start that its edition accepts. Nothing runs. */
  class DocumentError extends Error {}
  let edition = 3; // of the document being read, for the messages

  const refuse = (where, what) => {
    throw new DocumentError(where ? `${where}: ${what}` : what);
  };

  // ---------------------------------------------------------------- reading

  const BYTE_LIMIT = 8000000;
  const OPEN_LIMIT = 64;

  /** Bytes of a file to text. Only strict UTF-8 is accepted (PI, The document). */
  function decode(bytes) {
    try {
      return new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(bytes);
    } catch {
      return refuse("", "the file is not valid UTF-8");
    }
  }

  /**
   * The start-document reader. JSON.parse will not do: it rounds large
   * numerals, reorders names that look like array positions, and drops
   * repeated names. Objects become Maps in written order, numerals BigInts.
   */
  function read(text) {
    if (/\p{Surrogate}/u.test(text)) refuse("", "the text is not valid Unicode");
    if (new TextEncoder().encode(text).length > BYTE_LIMIT) refuse("", "the document is longer than 8,000,000 bytes");
    let at = 0;
    let open = 0;

    const fail = (what) => {
      const before = text.slice(0, at).split("\n");
      refuse(`line ${before.length}, column ${before[before.length - 1].length + 1}`, what);
    };
    const space = () => {
      while (at < text.length && " \t\n\r".includes(text[at])) at++;
    };
    const enter = () => {
      if (++open > OPEN_LIMIT) fail("more than 64 arrays and objects are open at once");
      at++;
      space();
    };
    const leave = () => {
      open--;
      at++;
    };
    // After an item: true when a comma promises another, false at the end mark.
    const more = (end) => {
      space();
      if (text[at] === end) return false;
      if (text[at] !== ",") fail(`expected "," or "${end}"`);
      at++;
      space();
      return true;
    };

    const string = () => {
      if (text[at] !== '"') fail("expected a string");
      const from = ++at;
      for (; text[at] !== '"'; at++) {
        if (at >= text.length) fail("the string has no end");
        if (text[at] === "\\") fail("escape sequences are not allowed in strings");
        if (text[at] < " ") fail("control characters are not allowed in strings");
      }
      return text.slice(from, at++);
    };
    const value = () => {
      const c = text[at];
      if (c === '"') return string();
      if (c === "[") {
        const items = [];
        enter();
        if (text[at] !== "]") do items.push(value()); while (more("]"));
        leave();
        return items;
      }
      if (c === "{") {
        const members = new Map();
        enter();
        if (text[at] !== "}") {
          do {
            const name = string();
            if (members.has(name)) fail(`the name "${name}" appears twice in one object`);
            space();
            if (text[at] !== ":") fail('expected ":"');
            at++;
            space();
            members.set(name, value());
          } while (more("}"));
        }
        leave();
        return members;
      }
      if (text.startsWith("null", at)) {
        at += 4;
        return null;
      }
      const from = at;
      while (text[at] >= "0" && text[at] <= "9") at++;
      if (at === from) fail("expected an object, an array, a string, a natural number or null");
      if (text[from] === "0" && at - from > 1) fail("a number may not start with an extra 0");
      return BigInt(text.slice(from, at));
    };

    space();
    const document = value();
    space();
    if (at < text.length) fail("nothing may follow the document");
    return document;
  }

  // Shape checks. Each returns its value so that it can be used in place.
  const isNatural = (v) => typeof v === "bigint";
  const isString = (v) => typeof v === "string";
  const aString = (v, where) => (isString(v) ? v : refuse(where, "must be a string"));
  const aNatural = (v, where) => (isNatural(v) ? v : refuse(where, "must be a natural number"));
  const aList = (v, where) => (Array.isArray(v) ? v : refuse(where, "must be a list"));
  const aMap = (v, where) => (v instanceof Map ? v : refuse(where, "must be an object"));
  const aRecord = (v, where, required, optional = []) => {
    aMap(v, where);
    for (const name of v.keys()) {
      if (!required.includes(name) && !optional.includes(name)) refuse(where, `edition ${edition} has no member "${name}" here`);
    }
    for (const name of required) if (!v.has(name)) refuse(where, `the member "${name}" is missing`);
    return v;
  };
  const aSelection = (v, where) => {
    if (!Array.isArray(v) || v.length !== 3 || !isString(v[0]) || !isString(v[1]) || !isNatural(v[2])) {
      refuse(where, "must be [definition, occurrence, visit]");
    }
    return { definition: v[0], occurrence: v[1], visit: v[2] };
  };
  // Definition, site, parameter and variable names (E3-a and PI, reports).
  const aName = (name, where) => {
    aString(name, where);
    if (name === "") refuse(where, "a name may not be empty");
    if (name.includes(".")) refuse(where, `the name "${name}" may not contain a dot`);
    return name;
  };

  // ----------------------------------------------------------------- values

  /** Number of binary digits. Zero has one digit. */
  const bits = (n) => BigInt(n.toString(2).length);
  const max = (a, b) => (a > b ? a : b);

  const natural = (value) => ({ kind: "natural", value, width: bits(value), text: null });
  const tuple = (fields) => ({ kind: "tuple", fields });
  const caseOf = (choice, count, number, payload) => ({ kind: "case", choice, count, number, payload });

  /**
   * A value in full: 5, ⟨5,7⟩, shape.1(5). Shared parts are written out at each
   * place, so the text can be far longer than the value; `limit` cuts it.
   */
  function show(value, limit = Infinity) {
    let text = "";
    const todo = [value];
    while (todo.length > 0) {
      const next = todo.pop();
      if (isString(next)) text += next;
      else if (next.kind === "natural") text += next.text ??= next.value.toString();
      else if (next.kind === "case") {
        text += `${next.choice}.${next.number}(`;
        todo.push(")", next.payload);
      } else {
        text += "⟨";
        todo.push("⟩");
        for (let i = next.fields.length - 1; i >= 0; i--) {
          todo.push(next.fields[i]);
          if (i > 0) todo.push(",");
        }
      }
      if (text.length > limit) return text.slice(0, limit) + "…";
    }
    return text;
  }

  /** A catalogue content check, not the names of values formed in a run. */
  class Catalogue {
    constructor() {
      this.known = new Map();
      this.ids = new Map();
    }
    key(v) {
      if (v.kind === "natural") return `n${v.value.toString(16)}`;
      if (v.kind === "tuple") return `t${v.fields.map((f) => this.ids.get(f)).join()}`;
      return `c${this.ids.get(v.payload)}.${v.number}.${v.count}.${v.choice}`;
    }
    /** Returns the held value with this content, and whether it was already there. */
    hold(v) {
      const key = this.key(v);
      const found = this.known.get(key);
      if (found) return { value: found, reused: true };
      this.known.set(key, v);
      this.ids.set(v, this.ids.size);
      return { value: v, reused: false };
    }
  }

  // --------------------------------------------------------------- the pool

  /** Pool labels to values: references, cycles and distinct contents (E3-a). */
  function resolvePool(raw) {
    const entries = new Map();
    for (const [label, written] of aMap(raw, "pool")) {
      const where = `pool "${label}"`;
      if (isNatural(written)) {
        entries.set(label, { label, children: [], make: () => natural(written) });
        continue;
      }
      aList(written, where);
      if (written[0] === "natural" && written.length === 3) {
        const [, width, digits] = written;
        if (!isNatural(width) || !isString(digits) || !/^[01]+$/.test(digits)) refuse(where, 'must be ["natural", width, "binary digits"]');
        if (BigInt(digits.length) !== width) refuse(where, "the width differs from the number of digits");
        if (digits.length > 1 && digits.at(-1) !== "1") refuse(where, "the last (highest) binary digit must be 1");
        const value = BigInt("0b" + [...digits].reverse().join(""));
        entries.set(label, { label, children: [], make: () => natural(value) });
      } else if (written[0] === "tuple" && written.length === 2) {
        const children = aList(written[1], where).map((c) => aString(c, where));
        entries.set(label, { label, children, make: (held) => tuple(held) });
      } else if (written[0] === "case" && written.length === 5) {
        const [, choice, count, number, payload] = written;
        aString(choice, where);
        aNatural(count, where);
        aNatural(number, where);
        entries.set(label, { label, children: [aString(payload, where)], make: ([held]) => caseOf(choice, count, number, held) });
      } else {
        refuse(where, 'must be a number, ["natural", …], ["tuple", …] or ["case", …]');
      }
    }
    for (const entry of entries.values()) {
      entry.children = entry.children.map((label) => entries.get(label) ?? refuse(`pool "${entry.label}"`, `there is no pool entry "${label}"`));
    }

    // Build children before parents, with an own stack: a chain can be long.
    const order = [];
    const contents = new Catalogue();
    const state = new Map();
    for (const first of entries.values()) {
      const todo = [first];
      while (todo.length > 0) {
        const entry = todo[todo.length - 1];
        if (state.get(entry) === "done") todo.pop();
        else if (state.get(entry) === "open") {
          todo.pop();
          state.set(entry, "done");
          const made = contents.hold(entry.make(entry.children.map((c) => c.value)));
          if (made.reused) refuse(`pool "${entry.label}"`, "another pool entry has the same value");
          entry.value = made.value;
          order.push(entry);
        } else {
          state.set(entry, "open");
          for (const child of entry.children) {
            if (state.get(child) === "open") refuse(`pool "${entry.label}"`, "the pool entries refer to each other in a circle");
            if (state.get(child) !== "done") todo.push(child);
          }
        }
      }
    }
    return { entries, order };
  }

  // ------------------------------------------------------------ the program

  const OLD_PRIMITIVES = ["add", "sub", "compare"];
  const NEW_PRIMITIVES = ["mul", "divmod", "shl", "shr", "and", "or", "xor"];
  const PRIMITIVES = [...OLD_PRIMITIVES, ...NEW_PRIMITIVES];
  // Limits of this page for edition 4. They are no rule of the language. All
  // steps are kept for stepping back: some 500 MB for a million small ones.
  const E4_BITS = 1000000n; // digits of one new value
  const E4_KEPT = 8000000000n; // digits of all new values and of the allowances after each step, 1 GB
  const E4_EVENTS = 1000000; // steps
  const STRUCTURAL = ["let", "case_of"]; // no event and no price of their own

  /** One written site: its form, the sites it names, and where it stands. */
  function resolveSite(definition, occurrence, written, profile) {
    const name = `${definition.name}.${occurrence}`;
    const bad = () => refuse(name, `is not a form of edition ${edition}`);
    const site = (label) => definition.sites.get(aString(label, name)) ?? refuse(name, `there is no site "${label}" in ${definition.name}`);
    const node = definition.sites.get(occurrence);
    const [form, a, b, c, d] = written;
    const size = written.length;
    node.op = form;
    if (form === "local" && size === 2) node.written = aString(a, name);
    else if (form === "literal" && size === 2) node.label = aString(a, name);
    else if (form === "let" && size === 3) {
      node.initializer = site(a);
      node.body = site(b);
      node.binder = { name: occurrence, written: name };
    } else if (form === "call" && size === 3) {
      node.target = aString(a, name);
      node.operands = aList(b, name).map(site);
    } else if (form === "tuple" && size === 2) node.operands = aList(a, name).map(site);
    else if (form === "case" && size === 4) {
      node.choice = aString(a, name);
      node.number = aNatural(b, name);
      node.operands = [site(c)];
    } else if (form === "case_of" && size === 5) {
      node.subject = site(a);
      node.choice = aString(b, name);
      node.arms = aList(c, name).map((arm, i) => {
        if (!Array.isArray(arm) || arm.length !== 2) refuse(name, "a branch must be [case number, site]");
        const written = `${name}.b${i}`;
        return { number: aNatural(arm[0], name), body: site(arm[1]), binder: { name: `${occurrence}.b${i}`, written } };
      });
      node.otherwise = d === null ? null : site(d);
    } else if (form === "prim" && size === 3) {
      if (profile === "a4-pair") {
        if (!PRIMITIVES.includes(a)) refuse(name, `there is no primitive "${a}"; those of edition 4 are ${PRIMITIVES.join(", ")}`);
      } else if (!OLD_PRIMITIVES.includes(a)) {
        refuse(name, `the primitives of edition 3 are add, sub and compare${NEW_PRIMITIVES.includes(a) ? `; ${a} came with edition 4, which a start asks for with "profile": "a4-pair"` : `. There is no "${a}"; edition 4, "profile": "a4-pair", also has ${NEW_PRIMITIVES.join(", ")}`}`);
      }
      if (!Array.isArray(b) || b.length !== 2) refuse(name, `${a} takes two operands`);
      node.op = a;
      node.operands = b.map(site);
    } else if (form === "length" && size === 2) node.operands = [site(a)];
    else if (form === "get" && size === 3) node.operands = [site(a), site(b)];
    else bad();
  }

  function resolvePattern(written, where, rule) {
    aList(written, where);
    if (written[0] === "var" && written.length === 2) {
      const name = aName(written[1], where);
      const known = rule.variables.get(name);
      const binder = known ?? { name, written: `${where}.${name}` };
      rule.variables.set(name, binder);
      return { form: "var", binder, repeated: known !== undefined };
    }
    if (written[0] === "con" && written.length === 4) {
      const [, choice, number, children] = written;
      if (aList(children, where).length > 1) refuse(where, "a constructor pattern holds at most one pattern");
      return {
        form: "con",
        choice: aString(choice, where),
        number: aNatural(number, where),
        inner: children.length === 1 ? resolvePattern(children[0], where, rule) : null,
      };
    }
    return refuse(where, 'a pattern must be ["var", name] or ["con", choice, number, […]]');
  }

  function resolveProgram(raw, pool, profile) {
    aRecord(raw, "program", ["entry", "definitions"]);
    const definitions = new Map();
    for (const [name, written] of aMap(raw.get("definitions"), "definitions")) {
      aName(name, "definition");
      aRecord(written, name, ["parameters", "sites"], ["root", "rules"]);
      if (written.has("root") === written.has("rules")) refuse(name, "needs either a root or rules");
      const definition = { name, sites: new Map(), parameters: [], root: null, rules: null, written };
      definition.entry = { op: "entry", definition, occurrence: "entry", name: `${name}.entry` };
      for (const occurrence of aMap(written.get("sites"), `${name} sites`).keys()) {
        if (aName(occurrence, `${name} site`) === "entry") refuse(name, 'a site may not be named "entry"');
        definition.sites.set(occurrence, { definition, occurrence, name: `${name}.${occurrence}`, operands: [] });
      }
      for (const parameter of aList(written.get("parameters"), `${name} parameters`)) {
        if (aName(parameter, `${name} parameter`) === "entry") refuse(name, 'a parameter may not be named "entry"');
        if (definition.parameters.some((p) => p.name === parameter)) refuse(name, `two parameters are named "${parameter}"`);
        if (definition.sites.has(parameter)) refuse(name, `"${parameter}" names both a parameter and a site`);
        definition.parameters.push({ name: parameter, written: `${name}.${parameter}` });
      }
      definitions.set(name, definition);
    }

    for (const definition of definitions.values()) {
      const { name, written } = definition;
      const site = (label) => definition.sites.get(aString(label, name)) ?? refuse(name, `there is no site "${label}"`);
      for (const [occurrence, form] of written.get("sites")) resolveSite(definition, occurrence, aList(form, `${name}.${occurrence}`), profile);
      if (written.has("root")) definition.root = site(written.get("root"));
      else {
        definition.rules = aList(written.get("rules"), `${name} rules`).map((r, i) => {
          const where = `${name}.r${i}`;
          aRecord(r, where, ["patterns", "body"]);
          const rule = { variables: new Map() };
          rule.patterns = aList(r.get("patterns"), where).map((p) => resolvePattern(p, where, rule));
          rule.body = site(r.get("body"));
          return rule;
        });
      }
      delete definition.written;
    }

    for (const definition of definitions.values()) checkTree(definition, definitions, pool);
    const entry = definitions.get(aString(raw.get("entry"), "entry")) ?? refuse("program", "the entry names no definition");
    if (!entry.root || entry.parameters.length !== 1) refuse("program", "the entry needs a root and exactly one parameter");
    return { entry, definitions };
  }

  /**
   * Every site stands at one place below the root or one rule body, except that
   * both operands of add, sub or compare may name one site. Each local names
   * exactly one binder in scope (E3-a; PI, What is a start).
   */
  function checkTree(definition, definitions, pool) {
    const inScope = new Map(); // written name -> binders now in scope
    const open = (binder) => inScope.set(binder.written, [...(inScope.get(binder.written) ?? []), binder]);
    const close = (binder) => inScope.get(binder.written).pop();
    const seen = new Set();
    // The stack holds sites to visit and binders to open or close.
    const walk = (first) => {
      const todo = [first];
      const under = (binder, body) => todo.push({ close: binder }, body, { open: binder });
      while (todo.length > 0) {
        const node = todo.pop();
        if (node.open) open(node.open);
        else if (node.close) close(node.close);
        else {
          if (seen.has(node)) refuse(node.name, "stands at more than one place in the program");
          seen.add(node);
          if (node.op === "local") {
            const binders = inScope.get(node.written) ?? [];
            if (binders.length !== 1) refuse(node.name, binders.length ? `"${node.written}" could mean two binders` : `"${node.written}" is not in scope`);
            node.binder = binders[0];
          } else if (node.op === "literal") {
            node.entry = pool.entries.get(node.label) ?? refuse(node.name, `there is no pool entry "${node.label}"`);
          } else if (node.op === "let") {
            under(node.binder, node.body);
            todo.push(node.initializer);
          } else if (node.op === "case_of") {
            if (node.otherwise) todo.push(node.otherwise);
            for (const arm of node.arms) under(arm.binder, arm.body);
            todo.push(node.subject);
          } else {
            if (node.op === "call") {
              node.target = definitions.get(node.target) ?? refuse(node.name, `there is no definition "${node.target}"`);
              if (node.operands.length === 0) refuse(node.name, "a call needs at least one argument");
              if (node.operands.length !== node.target.parameters.length) refuse(node.name, `${node.target.name} takes ${node.target.parameters.length} argument(s)`);
            }
            pushAll(todo, PRIMITIVES.includes(node.op) ? new Set(node.operands) : node.operands);
          }
        }
      }
    };
    if (definition.root) {
      definition.parameters.forEach(open);
      walk(definition.root);
    } else {
      for (const rule of definition.rules) {
        // A ruled body sees the variables of its own head and no parameter.
        const variables = [...rule.variables.values()];
        variables.forEach(open);
        walk(rule.body);
        variables.forEach(close);
      }
    }
    for (const node of definition.sites.values()) if (!seen.has(node)) refuse(node.name, "is not part of the program tree");
  }

  // ------------------------------------------------------ the start document

  const MEMBERS = ["batch", "start", "context", "pool", "admissions", "offered", "grant", "declarations", "program", "selection", "builtin_pool"];
  const BUILT_IN = [["option", 2n], ["order", 3n], ["truth", 2n]];
  const PROFILES = ["a3a-pair", "a3b-pair", "a4-pair"];

  function readDeclarations(raw) {
    const pairs = raw instanceof Map ? [...raw] : aList(raw, "declarations");
    return pairs.map((pair) => {
      if (!Array.isArray(pair) || pair.length !== 2) refuse("declarations", "each declaration must be [name, count]");
      const name = aString(pair[0], "declarations");
      if (/[.(),⟨⟩]/.test(name)) refuse("declarations", `the choice name "${name}" may not contain any of . ( ) , ⟨ ⟩`);
      return [name, aNatural(pair[1], "declarations")];
    });
  }

  /** Text of a start document to a resolved start. Throws DocumentError. */
  function readStart(text) {
    const written = read(text);
    const member = (v, name) => (v instanceof Map ? v.get(name) : undefined);
    edition = member(member(member(written, "context"), "descriptors"), "profile") === "a4-pair" ? 4 : 3;
    const document = aRecord(written, "document", MEMBERS);
    const batch = aString(document.get("batch"), "batch");
    const start = aString(document.get("start"), "start");
    const context = aRecord(document.get("context"), "context", [
      "admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope",
    ]);
    for (const [name, value] of context) if (name !== "descriptors" && name !== "schedule") aString(value, `context ${name}`);
    const descriptors = aRecord(context.get("descriptors"), "descriptors", ["canonical", "hash", "profile"]);
    for (const [name, value] of descriptors) aString(value, `descriptors ${name}`);
    for (const [name, label] of [["canonical", "K0"], ["hash", "H0"]]) if (descriptors.get(name) !== label) refuse(`descriptors ${name}`, `must be "${label}"`);
    const profile = descriptors.get("profile");
    if (!PROFILES.includes(profile)) refuse("profile", `"${profile}" belongs to neither edition 3 nor edition 4 (use a3a-pair, a3b-pair or a4-pair)`);
    if (context.get("export") !== "b") refuse("context export", 'must be "b"');
    if (context.get("scope") !== "serial-root") refuse("context scope", 'must be "serial-root"');

    const pool = resolvePool(document.get("pool"));
    const label = (value, where) => pool.entries.get(aString(value, where)) ?? refuse(where, `there is no pool entry "${value}"`);
    const admissions = new Map();
    for (const [handle, value] of aMap(document.get("admissions"), "admissions")) admissions.set(handle, label(value, "admissions"));
    const offered = aList(document.get("offered"), "offered");
    if (offered.length !== 1) refuse("offered", "must hold exactly one handle");
    aString(offered[0], "offered");
    const grant = aRecord(document.get("grant"), "grant", [], ["W", "C"]);
    for (const [name, value] of grant) aNatural(value, `grant ${name}`);
    const declarations = readDeclarations(document.get("declarations"));
    const program = resolveProgram(document.get("program"), pool, profile);
    const selection = aSelection(document.get("selection"), "selection");
    const builtinPool = aList(document.get("builtin_pool"), "builtin_pool").map((l) => label(l, "builtin_pool"));

    const find = ({ definition, occurrence }) => {
      const home = program.definitions.get(definition);
      return occurrence === "entry" ? home?.entry : home?.sites.get(occurrence);
    };
    const hasPrice = (site) => (site.op === "entry" ? site.definition === program.entry : !STRUCTURAL.includes(site.op));
    selection.site = find(selection);

    let schedule = null;
    if (context.get("schedule") !== "no-external-interruption") {
      const written = aRecord(context.get("schedule"), "schedule", ["selection", "after", "cause"]);
      schedule = {
        ...aSelection(written.get("selection"), "schedule selection"),
        after: written.get("after"),
        cause: aString(written.get("cause"), "schedule cause"),
      };
      schedule.site = find(schedule);
      if (!["before-quote", "hold", "commit"].includes(schedule.after)) refuse("schedule after", 'must be "before-quote", "hold" or "commit"');
      if (!schedule.site || !hasPrice(schedule.site) || schedule.visit === 0n) refuse("schedule selection", "must name a priced site and a visit from 1");
    }

    return {
      batch, start, profile, context, pool, admissions, handle: offered[0], grant,
      declarations, program, selection, builtinPool, schedule, hasPrice,
      input: admissions.get(offered[0]) ?? null,
    };
  }

  // -------------------------------------------------- checks before the run

  const WALK_LIMIT = 100000;
  const SHOWN_GROUNDS = 20;

  /**
   * All independent reasons to refuse the start before it runs (E3-d). A start
   * with none runs. One gives a report. Several give a tool error with their
   * number, so only the first few are kept in full.
   */
  function grounds(start, observer) {
    const found = { count: 0n, list: [] };
    const add = (category, cause, locus, extras = {}) => {
      found.count++;
      if (found.list.length < SHOWN_GROUNDS) found.list.push({ category, cause, locus, extras });
    };
    const { program, selection, context, declarations } = start;

    if (!start.grant.has("W") || !start.grant.has("C")) add("configuration", "missing-required-grant", { kind: "export", export: context.get("export") });
    if (observer === "linked-exact") {
      const locus = { kind: "selection", selection: [selection.definition, selection.occurrence, selection.visit] };
      if (selection.visit === 0n) add("configuration", "visit-zero", locus);
      if (!selection.site) add("configuration", "unknown-occurrence", locus);
      else if (!start.hasPrice(selection.site)) add("admission", "structural-selection", locus);
    }
    if (!start.input) add("admission", "unadmitted-handle", { kind: "handle", admission_map: context.get("admission_map"), offered: [start.handle] });

    // Choices: a name declared twice, or declared although built in, resolves
    // to nothing. That is one fault, not also a missing name or a wrong count.
    const choices = new Map(BUILT_IN);
    const ambiguous = new Set();
    const written = new Set();
    declarations.forEach(([name, count], position) => {
      const locus = { kind: "declaration", declaration_position: BigInt(position) };
      const builtIn = BUILT_IN.some(([known]) => known === name);
      if (builtIn) add("admission", "built-in-choice-redeclared", locus, { choice: name });
      if (written.has(name)) add("admission", "duplicate-choice-declaration", locus, { choice: name });
      if (builtIn || written.has(name)) ambiguous.add(name);
      written.add(name);
      choices.set(name, count);
    });
    const countOf = (choice) => (ambiguous.has(choice) ? null : choices.get(choice));
    // null: ambiguous, undefined: not declared.

    rootGrounds(start, add, found, (value) => {
      if (value.kind !== "case") return [];
      const causes = [];
      const count = countOf(value.choice);
      if (count !== null && count !== value.count) causes.push("choice-descriptor-outside-program");
      if (value.number >= value.count) causes.push("root-case-number-out-of-range");
      return causes;
    });

    for (const definition of program.definitions.values()) {
      for (const site of definition.sites.values()) {
        const at = { definition: definition.name, occurrence: site.occurrence };
        if (site.op === "case") {
          const count = countOf(site.choice);
          const extras = { choice: site.choice, alternative: site.number };
          if (count === undefined) add("admission", "undeclared-choice", { kind: "constructor", ...at }, extras);
          else if (count !== null && site.number >= count) add("admission", "case-number-out-of-range", { kind: "constructor", ...at }, { ...extras, count });
        } else if (site.op === "case_of") {
          analysisGrounds(site, countOf(site.choice), { kind: "occurrence", ...at }, add);
          if (start.profile === "a3a-pair") add("profile", "missing-operation-row", { kind: "occurrence", ...at }, { operation: "analysis", profile: start.profile });
        }
      }
      if (definition.rules) {
        ruleGrounds(definition, countOf, add);
        if (start.profile === "a3a-pair") add("profile", "missing-operation-row", { kind: "definition", definition: definition.name }, { operation: "rule-selection", profile: start.profile });
      }
    }
    return found;
  }

  function analysisGrounds(site, count, locus, add) {
    const { choice } = site;
    if (count === undefined) add("admission", "undeclared-analysis-choice", locus, { choice });
    const known = typeof count === "bigint";
    const taken = new Set();
    site.arms.forEach(({ number }, i) => {
      const extras = { choice, position: BigInt(i), alternative: number, ...(known && { count }) };
      if (taken.has(number)) add("admission", "duplicate-branch-number", locus, extras);
      if (known && number >= count) add("admission", "branch-number-out-of-range", locus, extras);
      taken.add(number);
    });
    if (known && !site.otherwise) {
      const covered = [...taken].filter((number) => number < count).length;
      if (BigInt(covered) < count) add("admission", "incomplete-case-coverage", locus);
    }
  }

  function ruleGrounds(definition, countOf, add) {
    const { name, parameters, rules } = definition;
    if (rules.length === 0) add("admission", "empty-rule-definition", { kind: "definition", definition: name });
    rules.forEach(({ patterns }, i) => {
      const head = { kind: "rule-head", definition: name, rule: BigInt(i) };
      if (patterns.length !== parameters.length) {
        add("admission", "rule-head-arity", head, { expected: BigInt(parameters.length), observed: BigInt(patterns.length) });
      }
      patterns.forEach((first, position) => {
        let depth = 0n;
        for (let pattern = first; pattern; pattern = pattern.inner, depth++) {
          const locus = { ...head, parameter_position: BigInt(position + 1), payload_depth: depth };
          if (pattern.form === "var") {
            if (pattern.repeated) add("admission", "duplicate-pattern-variable", locus, { variable: pattern.binder.name });
            continue;
          }
          const count = countOf(pattern.choice);
          const extras = { choice: pattern.choice };
          if (count === undefined) add("admission", "undeclared-pattern-choice", locus, extras);
          else if (count !== null && pattern.number >= count) {
            add("admission", "pattern-alternative-out-of-range", locus, { ...extras, alternative: pattern.number, count });
          }
        }
      });
    });
  }

  /** Cases inside the input, the literals and builtin_pool, along every path. */
  function rootGrounds(start, add, found, causesOf) {
    // Grounds at an entry and below it, counted along every path.
    const faults = new Map();
    for (const entry of start.pool.order) {
      let total = BigInt(causesOf(entry.value).length);
      for (const child of entry.children) total += faults.get(child);
      faults.set(entry, total);
    }
    const report = (entry, locus) => {
      const total = faults.get(entry);
      const before = found.count;
      const todo = [{ entry, path: [entry.label] }];
      while (todo.length > 0 && found.count < before + total && found.list.length < SHOWN_GROUNDS) {
        const { entry: at, path } = todo.pop();
        const v = at.value;
        for (const cause of causesOf(v)) {
          add("admission", cause, locus, { catalogue_reference: at.label, choice: v.choice, count: v.count, alternative: v.number, path });
        }
        for (const child of [...at.children].reverse()) if (faults.get(child) > 0n) todo.push({ entry: child, path: [...path, child.label] });
      }
      found.count = before + total;
    };

    // The input and the literals share one walk; every path counts (PI, tool error).
    let visits = 0;
    const walk = (first) => {
      const todo = [first];
      while (todo.length > 0) {
        if (++visits > WALK_LIMIT) refuse("pool", "the input and the literals reach more than 100,000 entries");
        pushAll(todo, todo.pop().children);
      }
    };
    if (start.input) {
      walk(start.input);
      report(start.input, { kind: "input", handle: start.handle, reference: start.input.label });
    }
    for (const definition of start.program.definitions.values()) {
      for (const site of definition.sites.values()) {
        if (site.op !== "literal") continue;
        walk(site.entry);
        report(site.entry, { kind: "literal", definition: definition.name, occurrence: site.occurrence, reference: site.label, site: site.name });
      }
    }
    const reserved = closure(start.builtinPool);
    if (reserved.size > WALK_LIMIT) refuse("builtin_pool", "reaches more than 100,000 entries");
    let inReserved = 0n;
    for (const entry of start.builtinPool) inReserved += faults.get(entry);
    if (inReserved > BigInt(WALK_LIMIT)) refuse("builtin_pool", "holds more than 100,000 faults");
    for (const entry of start.builtinPool) report(entry, { kind: "builtin", reference: entry.label });
  }

  /** push(...items) would overflow the call stack on very long lists. */
  const pushAll = (list, items) => items.forEach((item) => list.push(item));

  /** The pool entries reached from these by zero or more steps. */
  function closure(entries) {
    const reached = new Set(entries);
    for (const entry of reached) for (const child of entry.children) reached.add(child);
    return reached;
  }

  /**
   * a3b-pair only: a direct operand of add, sub, compare, get or length may not
   * be a case analysis, also not through the bodies of lets (E3-d, B14).
   */
  function checkOperands(start) {
    const reached = new Set([start.program.entry]);
    for (const definition of reached) {
      let bodies = [definition.root];
      if (definition.rules) {
        const last = definition.rules.findIndex(({ patterns }) => patterns.every((p) => p.form === "var"));
        bodies = definition.rules.slice(0, last < 0 ? undefined : last + 1).map((r) => r.body);
      }
      const todo = bodies;
      while (todo.length > 0) {
        const site = todo.pop();
        if (site.op === "call") reached.add(site.target);
        if ([...PRIMITIVES, "get", "length"].includes(site.op)) {
          for (let operand of site.operands) {
            while (operand.op === "let") operand = operand.body;
            if (operand.op === "case_of") refuse(site.name, `an operand of ${site.op} may not be a case analysis; read it through a let instead`);
          }
        }
        if (site.op === "let") todo.push(site.initializer, site.body);
        else if (site.op === "case_of") {
          todo.push(site.subject);
          pushAll(todo, site.arms.map((a) => a.body));
          if (site.otherwise) todo.push(site.otherwise);
        }
        else pushAll(todo, new Set(site.operands)); // a shared operand needs one look
      }
    }
  }

  // ----------------------------------------------------------------- prices

  /** What an operand adds to a price: a natural its width, anything else one. */
  const contribution = (v) => (v.kind === "natural" ? v.width : 1n);
  const range = (low, high) => ({ low, high });

  /**
   * The price of one event (the table of E3-b). `parts` add up to the work.
   * For add and sub the construction price is the size of the result, which may
   * only be measured once the work is covered: construction is null, `possible`
   * bounds it from the widths alone, and `size()` measures it.
   */
  function quote(op, operands, remainingWork = null) {
    const price = (parts, construction, more) => ({
      parts, construction, work: parts.reduce((sum, [, n]) => sum + n, 0n), ...more,
    });
    const [x, y] = operands;
    switch (op) {
      case "entry": return price([["start the program", 1n]], 0n);
      case "local": return price([["read a name", 1n]], 0n);
      case "literal": return price([["read a constant", 1n]], 0n);
      case "call": return price([["enter the definition", 1n]], 0n);
      case "tuple": {
        const j = BigInt(operands.length);
        const s = operands.reduce((sum, v) => sum + contribution(v), 0n);
        return price([["size of the fields", s], ["one per field", j], ["the tuple itself", 1n]], j + 1n);
      }
      case "case": return price([["size of the content", contribution(x)], ["the mark and its slot", 2n]], 2n);
      case "length": {
        if (x.kind !== "tuple") return price([["size of the operand", contribution(x)], ["wrong kind", 1n]], 0n);
        const size = bits(BigInt(x.fields.length));
        return price([["size of the operand", 1n], ["binary digits of the length", size]], size);
      }
      case "get": return price([["size of the first operand", contribution(x)], ["size of the position", contribution(y)], ["the lookup", 1n]], 0n);
    }
    // add, sub and compare
    if (x.kind !== "natural" || y.kind !== "natural") {
      return price([["size of the first operand", contribution(x)], ["size of the second operand", contribution(y)], ["wrong kind", 1n]], 0n);
    }
    const a = x.width;
    const b = y.width;
    const m = max(a, b);
    const p = bits(2n * (a + b + 2n));
    const sizes = ["binary digits of both numbers", a + b];
    const scratch = ["working space for counters", 4n * p];
    // E4-b numerical rows. BigInt for every allowance, width and price.
    if (NEW_PRIMITIVES.includes(op)) {
      const lower = () => b === 1n ? 0n : 1n << (b - 1n);
      let R, T, gamma, c = null, possible, measure;
      const set = (...xs) => ({ low: xs.reduce((u,v)=>u<v?u:v), high: xs.reduce(max), members: [...new Set(xs)] });
      // No limit here: one on the length of a result comes after every refusal
      // and after a stop at hold (E4-e). next() has it.
      const computed = (f) => () => bits(f());
      if (op === "mul") {
        R=a+b; T=R+8n*p; gamma=a*b+2n*R;
        possible=a===1n||b===1n?set(1n,m):set(a+b-1n,a+b);
        measure=computed(()=>x.value*y.value);
      } else if (op === "divmod") {
        if(y.value===0n){ R=3n; T=0n; gamma=1n; c=3n; }
        else if(a<b){ R=a+4n; T=8n*p; gamma=R; c=R; }
        else {
          const B=b+1n,K=max(1n,a-b+1n); R=a+4n; T=B+K+8n*p; gamma=B+K*(B+1n)+b+R;
          possible=b===1n?range(R,R):range(max(5n,a-b+4n),R);
          measure=()=>3n+bits(x.value/y.value)+bits(x.value%y.value);
        }
      } else if(op==="shl") {
        if(x.value===0n){R=1n;T=4n*bits(2n*(R+2n));gamma=1n;c=1n;}
        else {
          if(remainingWork!==null && b>=bits(remainingWork)+2n) {
            return { parts: [], work: null, construction: null, possible: { symbolic: true,
              low: "2^"+(b-1n)+" + "+a, high:"2^"+b+" + "+a+" − 1" }, certified: true };
          }
          const u=(1n<<b)-1n; R=a+u;T=4n*bits(2n*(R+2n));gamma=b+R;
          possible=range(a+lower(),a+u);measure=()=>a+y.value;
        }
      } else if(op==="shr") {
        const near=b<=bits(a), l=near?lower():0n;
        R=near?max(1n,a-l):1n;T=4n*bits(2n*(a+2n));gamma=near?b+R:1n;
        // Far has a header-sized result; near uses the exact width.
        possible=near?range(max(1n,a-((1n<<b)-1n)),max(1n,a-l)):range(1n,1n);
        measure=()=>near?max(1n,a-y.value):1n;
      } else {
        R=op==="and"?(a<b?a:b):m; T=4n*p; gamma=R+1n;
        if(op==="and")possible=a===b?set(a):range(1n,R);
        else if(op==="or"||a!==b)possible=set(m);
        else possible=range(1n,max(1n,a-1n));
        measure=computed(()=>op==="and"?x.value&y.value:op==="or"?x.value|y.value:x.value^y.value);
      }
      const parts=[sizes,["room kept for the answer",R],["working space",T],["steps, digit by digit",gamma]];
      return price(parts,c,c===null?{possible,size:measure}:undefined);
    }
    if (op === "compare") {
      const parts = [sizes, ["set up the answer", 3n], scratch, ["compare the two sizes", 1n]];
      if (a !== b) return price(parts, 2n);
      return price([...parts, ["compare digit by digit", 2n * m]], 2n);
    }
    const passes = ["measure and write the answer", 2n * (m + 1n)];
    if (op === "add") {
      return price([sizes, ["set up the answer", m + 1n], scratch, passes], null, {
        possible: a === b && a >= 2n ? range(a + 1n, a + 1n) : range(m, m + 1n),
        size: () => bits(x.value + y.value),
      });
    }
    let possible;
    if (a < b) possible = range(1n, 1n);
    else if (a === b) possible = range(1n, max(1n, a - 1n));
    else possible = range(a === b + 1n ? 1n : a - 1n, a);
    return price([sizes, ["set up the answer", a], scratch, passes], null, {
      possible,
      size: () => bits(difference(x, y)),
    });
  }

  const difference = (x, y) => max(x.value - y.value, 0n);

  // ---------------------------------------------------------------- running

  const bind = (env, binder, value) => ({ binder, value, up: env });
  function lookUp(env, binder) {
    while (env.binder !== binder) env = env.up;
    return env.value;
  }

  /** The operands a frame has so far, first one first. */
  function inOrder(obtained) {
    const values = [];
    for (let o = obtained; o; o = o.before) values.push(o.value);
    return values.reverse();
  }

  /** Does a value match a pattern? Returns the extended bindings or null. */
  function match(pattern, value, env) {
    for (;;) {
      if (pattern.form === "var") return bind(env, pattern.binder, value);
      if (value.kind !== "case" || value.choice !== pattern.choice || value.number !== pattern.number) return null;
      value = value.payload;
      if (!pattern.inner) return value.kind === "tuple" && value.fields.length === 0 ? env : null;
      pattern = pattern.inner;
    }
  }

  /**
   * One run. `next()` performs one priced event and returns its record; the
   * records stay in `events` and never change, so a viewer can step back.
   * Bindings and pending work are linked lists that are extended, not edited.
   *
   * `ready` is the event about to be priced. `outcome` is set at the end:
   *   { kind: "result", value }
   *   { kind: "stop", axis: "work" | "construction" }   an allowance ran out
   *   { kind: "stop", cause }                           a scheduled interruption
   *   { kind: "failure", definition, arguments }        no rule matched
   */
  class Run {
    constructor(start, observer) {
      this.start = start;
      this.observer = observer;
      this.work = start.grant.get("W");
      this.construction = start.grant.get("C");
      this.events = [];
      this.outcome = null;
      this.kept = 0n; // digits of what the steps keep, for E4_KEPT
      this.balances = bits(this.work) + bits(this.construction); // at most this for the two allowances of one step
      this.sample = null; // linked-exact: the selected debit and what was left
      this.activations = 0n;
      this.visits = new Map();

      // Starting values: every natural of the pool, and the tuples and cases the
      // input, the literals and builtin_pool reach. Then the two constants (E3-c).
      const { pool, program, input, builtinPool } = start;
      this.names = new WeakMap();
      this.formed = 0n;
      const literals = [...program.definitions.values()].flatMap((d) => [...d.sites.values()]).filter((s) => s.op === "literal");
      const rooted = closure([input, ...literals.map((s) => s.entry), ...builtinPool]);
      for (const entry of pool.order) {
        const v = entry.value;
        if (v.kind !== "natural" && !rooted.has(entry)) continue;
        this.names.set(v, v.kind === "natural" && v.value === 0n ? ["canonical", "natural-zero"] : entry.label);
        if (v.kind === "tuple" && v.fields.length === 0) this.empty = v;
        if (v.kind === "case" && v.choice === "option" && v.count === 2n && v.number === 0n &&
            v.payload.kind === "tuple" && v.payload.fields.length === 0) this.none = v;
      }
      // E4-c: standing zero exists even if not supplied in the catalogue.
      if (start.profile === "a4-pair") {
        this.zero = [...pool.entries.values()].find(e=>e.value.kind==="natural" && e.value.value===0n)?.value ?? natural(0n);
        this.names.set(this.zero, ["canonical", "natural-zero"]);
      }
      if (!this.empty) {
        this.empty = tuple([]);
        this.names.set(this.empty, ["builtin", "empty-tuple"]);
      }
      if (!this.none) {
        this.none = caseOf("option", 2n, 0n, this.empty);
        this.names.set(this.none, ["builtin", "none"]);
      }

      this.ready = { site: program.entry.entry, operands: [input.value], env: null, activation: null, waiting: null };
    }

    /** Names of supplied values and of paid formations (one number per formation). */
    name(value) {
      const name = this.names.get(value);
      if (name === undefined) throw new Error("a value has no name");
      return name;
    }

    form(value) {
      const formation = ["formed", ++this.formed];
      this.names.set(value, formation);
      return { value, formation };
    }

    next() {
      if (this.outcome) return null;
      if (this.start.profile === "a4-pair" && this.events.length >= E4_EVENTS) {
        this.finish({ kind: "incomplete", cause: "this page makes at most 1,000,000 steps of a run" }); return null;
      }
      const { site, operands, env, activation, waiting } = this.ready;
      const visit = (this.visits.get(site) ?? 0n) + 1n;
      this.visits.set(site, visit);
      const { schedule, selection } = this.start;
      const interrupt = schedule && schedule.site === site && schedule.visit === visit ? schedule.after : null;
      const before = [this.work, this.construction];
      const event = {
        number: this.events.length + 1, site, visit, operands, env, waiting,
        activation, // null for the entry: it opens the first activation
        price: null, possible: null, before, debit: [0n, 0n], after: before,
        status: "paid", value: null, formation: null, then: [],
      };
      this.events.push(event);
      this.ready = null;
      const stop = (status, outcome) => {
        event.status = status;
        this.finish(outcome);
        return event;
      };

      if (interrupt === "before-quote") return stop("interrupted before-quote", { kind: "stop", cause: schedule.cause });
      const quoted = quote(site.op, operands, this.work);
      const { work, construction: known, possible, size, certified } = quoted;
      if (this.start.profile === "a4-pair") { event.parts = quoted.parts; event.certified=!!certified; }
      if (certified) { event.price=[null,null];event.possible=possible;
        return stop("refused",{kind:"stop",axis:"work"}); }
      // The widths alone may already fix the size of the answer.
      event.price = [work, known ?? (possible.low === possible.high ? possible.low : null)];
      event.possible = possible ?? null;
      if (this.work < work) return stop("refused", { kind: "stop", axis: "work" });
      const construction = known ?? size();
      event.price = [work, construction];
      if (this.construction < construction) return stop("refused", { kind: "stop", axis: "construction" });
      if (interrupt === "hold") return stop("interrupted hold", { kind: "stop", cause: schedule.cause });

      // Result length limit is after logical work/construction refusals and hold-stop,
      // but before committing or allocating a large result (E4-e).
      if (this.start.profile === "a4-pair") {
        if (NEW_PRIMITIVES.includes(site.op) && construction > E4_BITS) return stop("incomplete", { kind: "incomplete", cause: "the answer of this step has more than 1,000,000 binary digits" });
        this.kept += construction + this.balances;
        if (this.kept > E4_KEPT) return stop("incomplete", { kind: "incomplete", cause: "the values and allowances of this run take more than 1 GB" });
      }
      this.work -= work;
      this.construction -= construction;
      event.debit = event.price;
      event.after = [this.work, this.construction];
      if (selection.site === site && selection.visit === visit) this.sample = { debit: event.debit, available: event.after };
      if (site.op === "entry" || site.op === "call") {
        this.activations++;
        if (interrupt === "commit") return stop("interrupted commit", { kind: "stop", cause: schedule.cause });
        this.enter(event, waiting);
      } else {
        const held = this.answer(site, operands, env);
        event.value = held.value;
        event.formation = held.formation;
        if (interrupt === "commit") return stop("interrupted commit", { kind: "stop", cause: schedule.cause });
        this.give(event, held.value, waiting);
      }
      return event;
    }

    /** The value a paid event yields. */
    answer(site, operands, env) {
      const [x, y] = operands;
      const plain = (value) => ({ value, formation: null });
      const numbers = x?.kind === "natural" && y?.kind === "natural";
      switch (site.op) {
        case "local": return plain(lookUp(env, site.binder));
        case "literal": return plain(site.entry.value);
        case "tuple": return this.form(tuple(operands));
        case "case": return this.form(caseOf(site.choice, site.count, site.number, x));
        case "length": return x.kind === "tuple" ? this.form(natural(BigInt(x.fields.length))) : plain(this.none);
        case "get": {
          const inside = x.kind === "tuple" && y.kind === "natural" && y.value < BigInt(x.fields.length);
          return plain(inside ? x.fields[Number(y.value)] : this.none);
        }
        case "add": return numbers ? this.form(natural(x.value + y.value)) : plain(this.none);
        case "sub": return numbers ? this.form(natural(difference(x, y))) : plain(this.none);
        case "mul": return numbers ? this.form(natural(x.value*y.value)) : plain(this.none);
        case "divmod": {
          if (!numbers) return plain(this.none);
          if (y.value===0n) return this.form(tuple([this.zero,x]));
          const q=this.form(natural(x.value/y.value)).value;
          const r=this.form(natural(x.value%y.value)).value;
          return this.form(tuple([q,r]));
        }
        case "shl": return numbers ? this.form(natural(x.value===0n?0n:x.value<<y.value)) : plain(this.none);
        case "shr": return numbers ? this.form(natural(y.value>=x.width?0n:x.value>>y.value)) : plain(this.none);
        case "and": return numbers ? this.form(natural(x.value&y.value)) : plain(this.none);
        case "or": return numbers ? this.form(natural(x.value|y.value)) : plain(this.none);
        case "xor": return numbers ? this.form(natural(x.value^y.value)) : plain(this.none);
        case "compare": {
          if (!numbers) return plain(this.none);
          const order = x.value < y.value ? 0n : x.value === y.value ? 1n : 2n;
          return this.form(caseOf("order", 3n, order, this.empty));
        }
      }
    }

    /** A paid entry or call: bind the arguments and go to the body. */
    enter(event, waiting) {
      const { site, operands } = event;
      const target = site.op === "entry" ? site.definition : site.target;
      const activation = this.activations;
      // Last-place call has no intervening continuation; retain the opening call
      // frame, but the committed call always increments the logical activation.
      const tail = this.start.profile==="a4-pair" && site.op==="call" &&
        (waiting?.kind==="call" || (waiting===null && target===site.definition));
      const frame = site.op === "entry" ? null : tail ? waiting : { kind: "call", site, activation, up: waiting };
      if (target.root) {
        const env = target.parameters.reduce((e, binder, i) => bind(e, binder, operands[i]), null);
        return this.go(event, target.root, env, activation, frame);
      }
      // Rules in written order; the first whose whole head matches (MATCH.md).
      for (const [i, rule] of target.rules.entries()) {
        const env = rule.patterns.reduce((e, p, k) => e && match(p, operands[k], e), { up: null });
        if (!env) continue;
        event.then.push({ kind: "rule", target, rule: i });
        return this.go(event, rule.body, env, activation, frame);
      }
      return this.finish({ kind: "failure", definition: target.name, arguments: operands });
    }

    /** Go to a site; stop at the next event that is ready to be priced. */
    go(event, site, env, activation, waiting) {
      while (site.op === "let" || site.op === "case_of" || site.operands.length > 0) {
        const frame = { kind: site.op === "let" || site.op === "case_of" ? site.op : "operands", site, env, activation, up: waiting };
        if (site.op === "let") site = site.initializer;
        else if (site.op === "case_of") site = site.subject;
        else {
          frame.obtained = null; // the operands so far, last one first
          frame.count = 0;
          site = site.operands[0];
        }
        waiting = frame;
      }
      this.ready = { site, operands: [], env, activation, waiting };
    }

    /** Hand a value to whatever waits for it. None of these steps has a price. */
    give(event, value, waiting) {
      for (;;) {
        if (!waiting) return this.finish({ kind: "result", value });
        const { kind, site, env, activation, up } = waiting;
        if (kind === "call") waiting = up;
        else if (kind === "let") {
          event.then.push({ kind: "let", binder: site.binder, value });
          return this.go(event, site.body, bind(env, site.binder, value), activation, up);
        } else if (kind === "case_of") {
          const mine = value.kind === "case" && value.choice === site.choice;
          const arm = mine ? site.arms.find((a) => a.number === value.number) : null;
          event.then.push({ kind: "select", site, value, arm: arm ?? null, outside: !mine });
          if (arm) return this.go(event, arm.body, bind(env, arm.binder, value.payload), activation, up);
          if (mine) return this.go(event, site.otherwise, env, activation, up);
          value = this.none;
          waiting = up;
        } else {
          const obtained = { value, before: waiting.obtained };
          const count = waiting.count + 1;
          if (count < site.operands.length) return this.go(event, site.operands[count], env, activation, { ...waiting, obtained, count });
          this.ready = { site, operands: inOrder(obtained), env, activation, waiting: up };
          return undefined;
        }
      }
    }

    finish(outcome) {
      this.outcome = outcome;
      this.sample ??= { debit: [0n, 0n], available: [this.work, this.construction] };
    }
  }

  /**
   * Cases carry the count of their choice. After admission a name has one count
   * everywhere, so comparing the names of two choices is enough.
   */
  function resolveCounts(start) {
    const counts = new Map([...BUILT_IN, ...start.declarations]);
    for (const { sites } of start.program.definitions.values()) {
      for (const site of sites.values()) if (site.op === "case") site.count = counts.get(site.choice);
    }
  }

  /**
   * Admit a start for an observer ("ordinary" or "linked-exact").
   * Returns { run } or { refused: ground }; throws DocumentError with
   * `grounds` when several grounds hold.
   */
  function admit(start, observer = "ordinary") {
    const found = grounds(start, observer);
    edition = start.profile === "a4-pair" ? 4 : 3;
    if (found.count > 1n) {
      const error = new DocumentError(`${found.count} independent faults; edition ${edition} reports a start only when it has exactly one`);
      error.grounds = found;
      throw error;
    }
    if (found.count === 1n) return { refused: found.list[0] };
    checkOperands(start);
    resolveCounts(start);
    return { run: new Run(start, observer) };
  }

  return { DocumentError, decode, readStart, admit, quote, show, inOrder };
});
