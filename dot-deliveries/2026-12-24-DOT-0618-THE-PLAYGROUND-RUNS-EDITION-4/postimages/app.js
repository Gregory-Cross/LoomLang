/* The page: draws a start and its run. All rules of the language are in loom.js. */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);

  // Characters that cannot be seen or that turn the writing direction, and all
  // blanks but the plain space. They are written out: with U+202E in a name,
  // 1234 would read 4321.
  const HIDDEN = /(?! )[\p{Cf}\p{Default_Ignorable_Code_Point}\p{Z}\p{Cs}\u007F-\u009F\u2800\u{1D159}]/gu;
  const visible = (text) => text.replace(HIDDEN, (c) => `\\u{${c.codePointAt(0).toString(16)}}`);

  /** Puts nodes and texts into a node. Every text of a document goes through here. */
  const add = (node, ...children) => node.append(...children.map((child) => (typeof child === "string" ? visible(child) : child)));
  const element = (tag, className, ...children) => {
    const made = document.createElement(tag);
    if (className) made.className = className;
    add(made, ...children);
    return made;
  };

  const SHORT = 60; // characters of a value inside an expression
  const LONG = 20000; // characters of a value on its own
  const JUMP = 100000; // steps for one press of "To the end"
  const PAUSE = 2000; // milliseconds for one press of "To the end"
  const FILE_LIMIT = 8000000; // bytes; loom.js refuses a longer document
  const ROWS = 100; // log rows drawn on each side of the current step
  const LISTED = 20; // names in scope and waiting expressions
  const DEPTH = 40; // nesting drawn in an expression
  const WIDTH = 50; // operands drawn of one tuple or call
  const SITES = 3000; // expressions drawn in the program

  let source = null; // the text of the loaded document, or the error if a file has none
  let start = null;
  let run = null;
  let at = 0; // steps shown; step `at` is the current one, 0 is before the first
  let places = new Map(); // site -> its elements in the drawn program

  // ------------------------------------------------------------ expressions

  const OPERATOR = { add: " + ", sub: " − ", mul: " × " };
  const HOLE = Symbol("the value that is awaited");
  const short = (value) => Loom.show(value, SHORT);

  function nameOf(binder, definition) {
    // A rule variable may share its short name with a let.
    const clash = binder.written.split(".").length === 3 && definition.sites.has(binder.name);
    return clash ? binder.written.slice(definition.name.length + 1) : binder.name;
  }

  function patternText(pattern, definition) {
    if (pattern.form === "var") return nameOf(pattern.binder, definition);
    return `${pattern.choice}.${pattern.number}(${pattern.inner ? patternText(pattern.inner, definition) : "⟨⟩"})`;
  }

  /**
   * An expression as nodes. `drawn.places` collects the element of each site,
   * `drawn.left` limits how many are drawn. `values` replaces the operands of
   * the outermost expression: a value, HOLE, or undefined for "as written".
   */
  function draw(site, drawn, indent = "", depth = 0, values = []) {
    const inner = `${indent}  `;
    if (depth > DEPTH || drawn.left-- <= 0) return element("span", "hole", "…");
    const box = element("span");
    if (drawn.places.has(site)) drawn.places.get(site).push(box);
    else drawn.places.set(site, [box]);
    const operand = (i) => {
      if (values[i] === HOLE) return element("span", "hole", "▢");
      if (values[i]) return short(values[i]);
      const child = site.operands[i];
      const part = draw(child, drawn, inner, depth + 1);
      return OPERATOR[child.op] && OPERATOR[site.op] ? element("span", "", "(", part, ")") : part;
    };
    const operands = () => {
      const nodes = site.operands.slice(0, WIDTH).flatMap((_, i) => (i > 0 ? [", ", operand(i)] : [operand(i)]));
      return site.operands.length > WIDTH ? [...nodes, `, … ${site.operands.length} in all`] : nodes;
    };
    const { definition } = site;
    switch (site.op) {
      case "entry": add(box, `start ${definition.name}(`, values[0] ? short(values[0]) : definition.parameters[0].name, ")"); break;
      case "local": add(box, nameOf(site.binder, definition)); break;
      case "literal": add(box, short(site.entry.value)); break;
      case "tuple": add(box, "⟨", ...operands(), "⟩"); break;
      case "case": add(box, `${site.choice}.${site.number}(`, operand(0), ")"); break;
      case "call": add(box, `${site.target.name}(`, ...operands(), ")"); break;
      case "add": case "sub": case "mul": add(box, operand(0), OPERATOR[site.op], operand(1)); break;
      case "let": case "case_of": {
        const body = depth === 0 ? indent : inner;
        const lines = block(site, drawn, body, depth);
        add(box, ...(depth === 0 ? lines : ["(", ...lines, ")"]));
        break;
      }
      default: add(box, `${site.op}(`, ...operands(), ")"); // compare, get, length
    }
    return box;
  }

  /** Lets and case analyses, one part per line. A chain of lets is a loop. */
  function block(site, drawn, indent, depth) {
    const parts = [];
    for (; site.op === "let" && drawn.left > 0; site = site.body) {
      drawn.left--;
      parts.push(`let ${site.binder.name} = `, draw(site.initializer, drawn, indent, depth + 1), `\n${indent}`);
    }
    if (site.op !== "case_of") return [...parts, draw(site, drawn, indent, depth)];
    const branch = (label, body) => parts.push(`\n${indent}  ${label} → `, draw(body, drawn, `${indent}    `, depth + 1));
    parts.push("look at ", draw(site.subject, drawn, indent, depth + 1), `, a case of ${site.choice}:`);
    for (const arm of site.arms) if (drawn.left > 0) branch(`${site.choice}.${arm.number}(${arm.binder.name})`, arm.body);
    if (site.otherwise) branch("otherwise", site.otherwise);
    return parts;
  }

  const drawOne = (site, values) => element("span", "code", draw(site, { places: new Map(), left: 200 }, "", 1, values));

  function drawProgram() {
    const box = $("program");
    box.replaceChildren();
    const drawn = { places: new Map(), left: SITES };
    for (const [name, count] of start.declarations) add(box, `choice ${name}: ${count} case${count === 1n ? "" : "s"}\n`);
    if (start.declarations.length > 0) add(box, "\n");
    const { entry, definitions } = start.program;
    for (const definition of new Set([entry, ...definitions.values()])) {
      if (drawn.left <= 0) break;
      const head = element("span", "", `${definition.name}(${definition.parameters.map((p) => p.name).join(", ")})`);
      drawn.places.set(definition.entry, [head]);
      if (definition.root) add(box, head, " =\n  ", draw(definition.root, drawn, "  "), "\n\n");
      else {
        add(box, head, ", the first rule that fits:\n");
        for (const { patterns, body } of definition.rules) {
          if (drawn.left <= 0) break;
          add(box, `  (${patterns.map((p) => patternText(p, definition)).join(", ")}) → `, draw(body, drawn, "    ", 1), "\n");
        }
        add(box, "\n");
      }
    }
    if (drawn.left <= 0) add(box, "The program is too long to draw in full.\n");
    places = drawn.places;
  }

  // --------------------------------------------------------------- one step

  const BUILDS = {
    tuple: "the tuple and one slot per field", case: "the label and its content", compare: "a new case of order",
    mul: "the binary digits of the product", divmod: "the quotient, remainder and pair (zero division reuses its contents)", shl: "the binary digits of the shift", shr: "the binary digits of the shift", and: "the binary digits of the answer", or: "the binary digits of the answer", xor: "the binary digits of the answer", add: "the binary digits of the answer", sub: "the binary digits of the answer", length: "the binary digits of the answer",
  };

  const list = (items) => element("ul", "", ...items.map((item) => element("li", "", item)));

  function capped(items, total) {
    return total > items.length ? [...items, `and ${total - items.length} more`] : items;
  }

  function drawStep(event) {
    const rows = element("dl");
    const row = (label, ...content) => add(rows, element("dt", "", label), element("dd", "", ...content));
    const { site, operands } = event;

    row("Expression", drawOne(site), " ", element("span", "soft", `${site.name}, visit ${event.visit}`));
    if (operands.length > 0) row("With values", drawOne(site, operands));
    drawPrice(event, row);
    if (event.status === "paid" || event.status === "interrupted commit") {
      if (event.value) row("Gives", element("span", "code", Loom.show(event.value, 2000)), event.formation ? ` (new value ${event.formation[1]})` : Array.isArray(run.name(event.value)) && run.name(event.value)[0] === "formed" ? ` (uses value ${run.name(event.value)[1]})` : "");
      else row("Gives", `enters ${(site.target ?? site.definition).name}`);
    } else row("Gives", "nothing, this step was not completed or paid");
    if (event.then.length > 0) row("Then, free", list(event.then.map((note) => noteText(note, site))));

    const names = [];
    const seen = new Set();
    for (let env = event.env; env; env = env.up) {
      if (!env.binder || seen.has(env.binder)) continue;
      seen.add(env.binder);
      if (names.length < LISTED) names.push(element("span", "code", `${nameOf(env.binder, site.definition)} = ${short(env.value)}`));
    }
    row("Names", names.length > 0 ? list(capped(names, seen.size)) : "none yet");

    const waiting = [];
    let count = 0;
    for (let frame = event.waiting; frame; frame = frame.up) if (++count <= LISTED) waiting.push(frameNode(frame));
    row("Waiting for it", count > 0 ? list(capped(waiting, count)) : "nothing: its value is the result");
    $("step").replaceChildren(rows);
  }

  function drawPrice(event, row) {
    if (!event.price) {
      row("Price", event.status === "incomplete" ? "not worked out: browser limit" : "not worked out: the interruption came first");
      return;
    }
    const [work, construction] = event.price;
    const { parts } = event.parts ? event : Loom.quote(event.site.op, event.operands, event.before[0]);
    if (event.certified) row("Work", "too much work; a width certificate establishes it without computing the price");
    else row("Work", element("b", "", `${work}`), ` = ${parts.map(([label, amount]) => `${amount} (${label})`).join(" + ")}`);
    if (construction === null) row("Construction", event.possible?.members ? `not measured; possible sizes ${event.possible.members.join(", ")}` : event.possible ? `not measured; between ${event.possible.low} and ${event.possible.high}` : "not measured");
    else if (construction === 0n) row("Construction", element("b", "", "0"), ", nothing new is built");
    else row("Construction", element("b", "", `${construction}`), `, for ${BUILDS[event.site.op]}`);
  }

  function noteText(note, site) {
    if (note.kind === "let") return `${note.binder.name} now stands for ${short(note.value)}`;
    if (note.kind === "rule") return `rule ${note.rule + 1} of ${note.target.name} fits`;
    if (note.outside) return `${short(note.value)} is not a case of ${note.site.choice}, so the analysis gives none`;
    if (!note.arm) return `no branch for ${short(note.value)}, so "otherwise" is taken`;
    return `the branch ${note.site.choice}.${note.arm.number} is taken; ${nameOf(note.arm.binder, site.definition)} is ${short(note.value.payload)}`;
  }

  /** Something that waits for the current value, shown as ▢. */
  function frameNode(frame) {
    const { site } = frame;
    if (frame.kind === "call") return `the call of ${site.target.name} at ${site.name} hands it back`;
    if (frame.kind === "let") return element("span", "code", `let ${site.binder.name} = ▢`);
    if (frame.kind === "case_of") return element("span", "code", `look at ▢, a case of ${site.choice}`);
    return drawOne(site, [...Loom.inOrder(frame.obtained), HOLE]);
  }

  // ------------------------------------------------------------- the frame

  function drawAllowances(event) {
    const box = $("allowances");
    box.replaceChildren();
    ["work", "construction"].forEach((name, i) => {
      const grant = start.grant.get(name === "work" ? "W" : "C");
      const before = event ? event.before[i] : grant;
      const after = event ? event.after[i] : grant;
      // Percent in tenths, worked out on BigInts; only the CSS sees a decimal.
      const width = (amount) => {
        const tenths = grant === 0n ? 0n : (amount * 1000n) / grant;
        return `${tenths / 10n}.${tenths % 10n}%`;
      };
      const was = element("span", "was");
      const is = element("span");
      was.style.width = width(before);
      is.style.width = width(after);
      let text = `${after} of ${grant} left`;
      if (before !== after) text += ` (was ${before}, paid ${before - after})`;
      add(box, element("div", `allowance ${name}`, element("b", "", name[0].toUpperCase() + name.slice(1)), element("div", "bar", was, is), element("p", "", text)));
    });
  }

  function drawOutcome() {
    const box = $("outcome");
    const { outcome, sample, events, observer } = run;
    box.hidden = !outcome || at < events.length;
    if (box.hidden) return;
    const event = events[events.length - 1];
    const lines = [];
    if (outcome.kind === "result") {
      lines.push(element("b", "", "Result: "), element("span", "code", Loom.show(outcome.value, LONG)));
    } else if (outcome.kind === "failure") {
      lines.push(element("b", "", "Failed: "), `no rule of ${outcome.definition} fits (${outcome.arguments.map((v) => short(v)).join(", ")}).`);
    } else if (outcome.kind === "incomplete") {
      lines.push(element("b", "", "Incomplete browser run: "), outcome.cause, ". This is not a Loom allowance refusal.");
    } else if (outcome.axis) {
      const i = outcome.axis === "work" ? 0 : 1;
      lines.push(element("b", "", `Stopped: not enough ${outcome.axis}. `), event.certified ? "A width certificate shows the work cannot fit. Nothing was taken for it." : `This step needs ${event.price[i]} and ${event.before[i]} is left. Nothing was taken for it.`);
    } else {
      lines.push(element("b", "", "Interrupted: "), `${outcome.cause} (${event.status.replace("interrupted ", "at ")} of ${event.site.name}).`);
    }
    const paid = `Paid in all: ${start.grant.get("W") - run.work} work and ${start.grant.get("C") - run.construction} construction.`;
    box.className = outcome.kind === "result" ? "good" : "bad";
    box.replaceChildren(element("p", "", ...lines), element("p", "", paid));
    if (observer === "linked-exact" && outcome.kind === "incomplete") add(box, element("p", "", "Only a prefix ran; no completed linked-exact sample is claimed."));
    else if (observer === "linked-exact") {
      const { definition, occurrence, visit } = start.selection;
      add(box, element("p", "", `Selected step ${definition}.${occurrence}, visit ${visit}: paid ${sample.debit[0]} work and ${sample.debit[1]} construction. Left right after it, or at the end if it was never paid: ${sample.available[0]} work and ${sample.available[1]} construction.`));
    }
  }

  function drawLog() {
    const { events } = run;
    const from = Math.max(0, at - ROWS);
    const to = Math.min(events.length, at + ROWS);
    const rows = events.slice(from, to).map((event) => {
      const jump = element("button", "", `${event.number}`);
      jump.type = "button";
      jump.setAttribute("aria-label", `Go to step ${event.number}`);
      jump.addEventListener("click", () => goTo(event.number));
      let gives = event.value ? short(event.value) : "";
      if (event.status !== "paid") gives = event.status;
      const [work, construction] = event.price ?? ["", ""];
      const numbers = [work ?? "proved too much", construction ?? "?", ...event.after].map((n) => element("td", "n", `${n}`));
      const line = element("tr", event.number === at ? "current" : "", element("td", "", jump), element("td", "", drawOne(event.site, event.operands)), element("td", "code", gives), ...numbers);
      if (event.number === at) line.setAttribute("aria-current", "step");
      return line;
    });
    $("log").tBodies[0].replaceChildren(...rows);
    $("log-note").textContent = rows.length < events.length ? `Rows ${from + 1} to ${to} of the ${events.length} steps made so far.` : "";
    const current = $("log").querySelector(".current");
    if (current) reveal(current, current.closest(".scroll"));
  }

  /** Scrolls a box, but never the page, so that an element inside it shows. */
  function reveal(inside, box) {
    const a = inside.getBoundingClientRect();
    const b = box.getBoundingClientRect();
    if (a.top < b.top + 40 || a.bottom > b.bottom) box.scrollTop += a.top - b.top - box.clientHeight / 2;
  }

  function goTo(step) {
    while (run.events.length < step && run.next());
    at = Math.min(step, run.events.length);
    const event = run.events[at - 1];
    const ended = run.outcome && at === run.events.length;

    $("position").textContent = at === 0 ? "Before the first step" : `Step ${at}${run.outcome ? ` of ${run.events.length}` : ""}`;
    $("first").disabled = $("back").disabled = at === 0;
    $("forward").disabled = $("last").disabled = ended;
    drawAllowances(event);
    if (event) drawStep(event);
    else $("step").textContent = visible(`Press Forward to start ${start.program.entry.name} with the input ${short(start.input.value)}.`);
    for (const marked of document.querySelectorAll("#program .current")) marked.classList.remove("current");
    const here = event ? places.get(event.site) ?? [] : [];
    for (const place of here) place.classList.add("current");
    if (here.length > 0) reveal(here[0], $("program"));
    drawLog();
    drawOutcome();
  }

  function toTheEnd() {
    const limit = at + JUMP;
    const until = performance.now() + PAUSE;
    while (run.events.length < limit && performance.now() < until && run.next());
    goTo(run.outcome ? run.events.length : Math.min(limit, run.events.length));
    if (!run.outcome) $("position").textContent += ". Still running: press again to go on.";
  }

  // ---------------------------------------------------------------- loading

  const factList = (record) => {
    const text = (v) => (v !== null && typeof v === "object" ? (Array.isArray(v) ? v.join(", ") : Object.entries(v).map(([k, x]) => `${k} ${text(x)}`).join(", ")) : `${v}`);
    return `${record.cause.replaceAll("-", " ")} (${text(record.locus)}${Object.keys(record.extras).length ? `; ${text(record.extras)}` : ""})`;
  };

  function problem(title, ...content) {
    $("problem").replaceChildren(element("p", "", element("b", "", title)), ...content);
    $("problem").hidden = false;
  }

  /** Runs the loaded document again, up to a step. */
  function begin(step) {
    at = step;
    $("run").hidden = true;
    $("problem").hidden = true;
    $("edition").textContent = "Edition: not yet read";
    try {
      if (typeof source !== "string") throw source;
      start = Loom.readStart(source);
      $("edition").textContent = start.profile === "a4-pair" ? "Edition 4 (a4-pair)" : `Edition 3 (${start.profile})`;
      const admitted = Loom.admit(start, $("linked").checked ? "linked-exact" : "ordinary");
      if (admitted.refused) {
        problem("Refused before the start. Nothing ran and nothing was paid.", element("p", "", factList(admitted.refused)));
        return;
      }
      run = admitted.run;
    } catch (error) {
      if (!(error instanceof Loom.DocumentError)) throw error;
      const shown = error.grounds?.list.map(factList) ?? [];
      problem("This start document cannot be run.", element("p", "", error.message), ...(shown.length ? [list(capped(shown, Number(error.grounds.count)))] : []));
      return;
    }
    $("run").hidden = false;
    drawProgram();
    goTo(step);
  }

  /** `given` is the text of a document, or the error if a file has none. */
  function load(about, given) {
    source = given;
    $("about").textContent = visible(about);
    $("document").value = typeof given === "string" ? given : "";
    begin(0);
  }

  async function textOf(file) {
    if (file.size > FILE_LIMIT) return new Loom.DocumentError("the document is longer than 8,000,000 bytes");
    try {
      return Loom.decode(new Uint8Array(await file.arrayBuffer()));
    } catch (error) {
      return error instanceof Loom.DocumentError ? error : new Loom.DocumentError("the file cannot be read");
    }
  }

  function chooseExample() {
    const example = LoomExamples[$("example").selectedIndex];
    load(example.text, example.document);
  }

  for (const { title } of LoomExamples) $("example").append(element("option", "", title));
  $("example").addEventListener("change", chooseExample);
  $("load").addEventListener("click", () => {
    $("example").selectedIndex = -1;
    load("Your own document.", $("document").value);
  });
  $("linked").addEventListener("change", () => begin(at));
  $("file").addEventListener("change", async () => {
    const [file] = $("file").files;
    if (!file) return;
    $("example").selectedIndex = -1;
    load(`From the file ${file.name}.`, await textOf(file));
    $("file").value = "";
  });
  $("first").addEventListener("click", () => goTo(0));
  $("back").addEventListener("click", () => goTo(at - 1));
  $("forward").addEventListener("click", () => goTo(at + 1));
  $("last").addEventListener("click", toTheEnd);
  document.addEventListener("keydown", (event) => {
    if (event.altKey || event.ctrlKey || event.metaKey || event.shiftKey || $("run").hidden) return;
    if (["TEXTAREA", "SELECT"].includes(event.target.tagName)) return;
    if (event.key === "ArrowRight" && !$("forward").disabled) goTo(at + 1);
    else if (event.key === "ArrowLeft" && at > 0) goTo(at - 1);
    else return;
    event.preventDefault();
  });
  chooseExample();
})();
