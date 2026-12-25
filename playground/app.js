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
  let count = null; // how much the run holds at once, for each step made (alive.js)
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
    mul: "the binary digits of the answer", shl: "the binary digits of the answer", shr: "the binary digits of the answer",
    and: "the binary digits of the answer", or: "the binary digits of the answer", xor: "the binary digits of the answer",
    add: "the binary digits of the answer", sub: "the binary digits of the answer", length: "the binary digits of the answer",
  };

  const buildsText = ({ site, operands }) =>
    site.op !== "divmod" ? BUILDS[site.op] : operands[1].value === 0n ? "the pair alone: 0 and the number itself are there already"
      : "the binary digits of the quotient and of the remainder, and 3 for the pair";

  /** What the operations of edition 4 give, said at the step that does one. */
  const MEANS = {
    mul: "the product", divmod: "the pair ⟨quotient, remainder⟩; dividing by 0 gives ⟨0, the number itself⟩",
    shl: "the first number times 2 to the power of the second: as many binary digits 0 are put at its end",
    shr: "the first number without its last binary digits, as many as the second says: divided by a power of 2, rounded down",
    and: "each binary digit is 1 where both numbers have a 1", or: "each binary digit is 1 where at least one number has a 1",
    xor: "each binary digit is 1 where exactly one number has a 1",
  };

  /** Where the working space in the work of an operation of edition 4 comes from (T in table E4-b). */
  function spaceText({ site, operands: [x, y] }, space) {
    const counters = site.op === "mul" || site.op === "divmod" ? 8n : 4n;
    const digits = site.op === "mul" ? x.width + y.width : site.op === "divmod" && x.width >= y.width ? x.width + 2n : 0n;
    const each = (space - digits) / counters;
    const y1 = (1n << y.width) - 1n; // the largest number as long as the second one
    const most = 2n * (2n + (site.op === "shr" ? x.width : site.op !== "shl" ? x.width + y.width : x.value === 0n ? 1n : x.width + y1));
    const kept = digits === 0n ? "" : site.op === "mul" ? `, and ${digits} for the digits of the answer while they are found` : `, and ${digits} for the digits of the quotient and of the rest still to be divided`;
    return `room for notes while it works: ${counters} counters of ${each} binary digits each, so that each can count to ${most}${kept}. Only the lengths of the two numbers, and whether one of them is 0, fix all this`;
  }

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
    if (MEANS[site.op]) row("Means", operands.every((v) => v.kind === "natural") ? MEANS[site.op] : `${site.op} takes two numbers. For anything else it gives none, option.0(⟨⟩)`);
    drawPrice(event, row);
    if (event.status === "paid" || event.status === "interrupted commit") {
      if (event.value) row("Gives", element("span", "code", Loom.show(event.value, 2000)), event.formation ? (site.op === "divmod" && operands[1].value > 0n ? ` (new value ${event.formation[1]}; its two numbers are new values ${event.formation[1] - 2n} and ${event.formation[1] - 1n})` : ` (new value ${event.formation[1]})`) : Array.isArray(run.name(event.value)) && run.name(event.value)[0] === "formed" ? ` (uses value ${run.name(event.value)[1]})` : "");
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
    row("Waiting for it", ...[count > 0 ? list(capped(waiting, count)) : "nothing: its value is the result", callsNote(event)].filter(Boolean));
    $("step").replaceChildren(rows);
  }

  /**
   * loom.js keeps a call in last place as its edition does: edition 3 lists each,
   * edition 4 hands most over. The count of what is alive may take it otherwise.
   */
  function callsNote(event) {
    if (event.number > count.steps || event.number === 1) return "";
    let listed = 0;
    for (let frame = event.waiting; frame; frame = frame.up) if (frame.kind === "call") listed++;
    const more = way().rows.calls[event.number - 1] - 1 - listed; // without the first call, which is never listed
    if (more > 0) return element("p", "note", `Not listed: ${more} more call${more === 1 ? "" : "s"} with nothing left to do but hand the answer on. Under “Alive” ${more === 1 ? "it counts" : "they count"} as waiting; whether that is right is the open question there.`);
    if (more < 0) return element("p", "note", `${-more} of the calls listed ${more === -1 ? "does" : "do"} not count under “Alive”: ${$("goes").checked ? "the last thing the caller did was this call" : "there a definition called itself last, and such a caller doesn't wait"}.`);
    return "";
  }

  function drawPrice(event, row) {
    if (!event.price) {
      row("Price", event.status === "incomplete" ? "not worked out: the page gave up first" : "not worked out: the interruption came first");
      return;
    }
    const [work, construction] = event.price;
    const { parts } = event.parts ? event : Loom.quote(event.site.op, event.operands, event.before[0]);
    if (event.certified) row("Work", `more than ${event.before[0]}, which is all that is left. The width of the second number alone shows it, so the price is not worked out`);
    else row("Work", element("b", "", `${work}`), ` = ${parts.map(([label, amount]) => `${amount} (${label})`).join(" + ")}`);
    const space = MEANS[event.site.op] && parts.find(([label]) => label === "working space");
    if (space && space[1] > 0n) row("Working space", spaceText(event, space[1]));
    const { possible } = event;
    if (construction === null) row("Construction", `not measured, because work ran out first; ${possible.members ? possible.members.join(" or ") : `between ${possible.low} and ${possible.high}`}`);
    else if (construction === 0n) row("Construction", element("b", "", "0"), ", nothing new is built");
    else row("Construction", element("b", "", `${construction}`), `, for ${buildsText(event)}`);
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

  const way = () => ($("goes").checked ? count.goes : count.stays);
  const PARTS = [
    ["values", "values made and still held"], ["calls", "calls not finished"],
    ["names", "names and parts kept by waiting calls"], ["asked", "added by this step"],
  ];
  const COLUMNS = 400; // at most this many columns in the curve

  function drawAlive(event) {
    const shown = way();
    const { rows, peak, peakAt } = shown;
    const { steps, limit } = count;
    const i = at - 1;
    const cut = `This page counts only the first ${limit} steps of a run, so that it doesn't come to a standstill.`;
    if (!event) $("alive-now").textContent = "Nothing is alive before the first step.";
    else if (at > steps) $("alive-now").textContent = `Step ${at} was not counted. ${cut}`;
    else $("alive-now").replaceChildren(element("b", "", `Alive at step ${at}: ${shown.sum(i)}`), at === peakAt ? ", the peak" : peak > 0 && shown.sum(i) === peak ? `, as much as at the peak, step ${peakAt}` : "",
      event.status !== "paid" && !rows.asked[i] ? ". This step was not covered, so what it would have added is not counted" : "", run.outcome?.kind === "result" && at === run.events.length ? ". With this step the result is out, and after it nothing is held" : "");
    $("alive-parts").replaceChildren(...(event && at <= steps ? PARTS.map(([part, words]) => element("li", "", element("i", part), `${words}: ${rows[part][i]}${part === "asked" && event.site.op === "call" && rows.asked[i] > 1 ? ` (1 for the call, ${rows.asked[i] - 1} for what the caller keeps)` : ""}`)) : []));

    $("course").hidden = $("to-peak").hidden = steps === 0;
    $("to-peak").disabled = at === peakAt;
    $("to-peak").textContent = at === peakAt ? "This is the peak" : "Go to the peak";
    if (steps === 0) {
      $("peak").textContent = "";
      return;
    }
    const other = shown === count.goes ? count.stays : count.goes;
    const consists = PARTS.map(([part]) => rows[part][peakAt - 1]).join(" + ");
    $("peak").replaceChildren(...(peak === 0 ? ["Nothing was alive in any step."] : [element("b", "", `${count.heading(run.outcome)}: ${peak}`), ` at step ${peakAt} (${consists}). With the box below ${other === count.goes ? "ticked" : "not ticked"}: ${other.peak}.`]), count.full && at <= steps ? ` ${cut}` : "");
    drawCurve(shown);
    $("peak-mark").firstElementChild.style.left = `${((peakAt - 0.5) / steps) * 100}%`;
    $("along").max = steps;
    $("along").value = Math.min(Math.max(at, 1), steps);
    $("along").setAttribute("aria-valuetext", at > 0 && at <= steps ? `step ${at}, ${shown.sum(i)} alive` : "before the first step");
    $("axis-top").textContent = `▼ peak, ┆ this step; full height is ${peak}`;
    $("axis-end").textContent = `step ${steps}`;
    $("curve").setAttribute("aria-label", `Curve of what is alive over ${steps} steps. The largest is ${peak}, at step ${peakAt}. The numbers stand in the table of steps.`);
  }

  /** The four parts, one on the other. A column stands for one or more steps and shows the greatest of them. */
  function drawCurve(shown) {
    const { rows, peak } = shown;
    const { steps } = count;
    const columns = Math.min(steps, COLUMNS);
    const greatest = Array.from({ length: columns }, (_, c) => {
      let best = Math.floor((c * steps) / columns);
      for (let i = best + 1; i < Math.floor(((c + 1) * steps) / columns); i++) if (shown.sum(i) > shown.sum(best)) best = i;
      return best;
    });
    const svg = (tag, attributes) => {
      const made = document.createElementNS("http://www.w3.org/2000/svg", tag);
      for (const [name, value] of Object.entries(attributes)) made.setAttribute(name, value);
      return made;
    };
    const x = (c) => ((c * 1000) / columns).toFixed(2);
    const y = (amount) => (100 - (amount * 100) / (peak || 1)).toFixed(2);
    const below = greatest.map(() => 0);
    const bands = PARTS.map(([part]) => {
      const low = greatest.map((_, c) => `H${x(c + 1)}V${y(below[c])}H${x(c)}`).reverse().join("");
      greatest.forEach((i, c) => (below[c] += rows[part][i]));
      const high = greatest.map((_, c) => `V${y(below[c])}H${x(c + 1)}`).join("");
      return svg("path", { class: part, d: `M0 100${high}${low}Z` });
    });
    const here = at > 0 && at <= steps ? [(((at - 0.5) * 1000) / steps).toFixed(2)] : [];
    $("curve").replaceChildren(...bands, ...here.map((x1) => svg("line", { x1, x2: x1, y1: 0, y2: 100 })));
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
      lines.push(element("b", "", "Not finished: "), `${outcome.cause}. That is a limit of this page, not of Loom: no allowance ran out.`);
    } else if (outcome.axis) {
      const i = outcome.axis === "work" ? 0 : 1;
      lines.push(element("b", "", `Stopped: not enough ${outcome.axis}. `), event.certified ? `This step needs more than the ${event.before[0]} left. Nothing was taken for it.` : `This step needs ${event.price[i]} and ${event.before[i]} is left. Nothing was taken for it.`);
    } else {
      lines.push(element("b", "", "Interrupted: "), `${outcome.cause} (${event.status.replace("interrupted ", "at ")} of ${event.site.name}).`);
    }
    const paid = `Paid ${outcome.kind === "incomplete" ? "so far" : "in all"}: ${start.grant.get("W") - run.work} work and ${start.grant.get("C") - run.construction} construction.`;
    box.className = outcome.kind === "result" ? "good" : outcome.kind === "incomplete" ? "unfinished" : "bad";
    box.replaceChildren(element("p", "", ...lines), element("p", "", paid));
    if (observer === "linked-exact" && outcome.kind === "incomplete") add(box, element("p", "", "The price of the selected step is reported only for a finished run."));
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
      if (event.status !== "paid") gives = event.status === "incomplete" ? "not finished" : event.status;
      const [work, construction] = event.price ?? ["", ""];
      const numbers = [work ?? "too much", construction ?? "?", ...event.after, event.number <= count.steps ? way().sum(event.number - 1) : "–"].map((n) => element("td", "n", `${n}`));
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

  /** One step more, and counted; null after the last one. */
  function advance() {
    const event = run.next();
    if (event) count.take(event);
    return event;
  }

  function goTo(step) {
    while (run.events.length < step && advance());
    at = Math.min(step, run.events.length);
    const event = run.events[at - 1];
    const ended = run.outcome && at === run.events.length;

    $("position").textContent = at === 0 ? "Before the first step" : `Step ${at}${!run.outcome ? "" : run.outcome.kind === "incomplete" ? ` of the ${run.events.length} made here` : ` of ${run.events.length}`}`;
    $("first").disabled = $("back").disabled = at === 0;
    $("forward").disabled = $("last").disabled = ended;
    drawAllowances(event);
    drawAlive(event);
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
    while (run.events.length < limit && performance.now() < until && advance());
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
    $("edition").textContent = "";
    try {
      if (typeof source !== "string") throw source;
      start = Loom.readStart(source);
      $("edition").textContent = `Edition ${start.profile === "a4-pair" ? 4 : 3} (profile ${start.profile})`;
      const admitted = Loom.admit(start, $("linked").checked ? "linked-exact" : "ordinary");
      if (admitted.refused) {
        problem("Refused before the start. Nothing ran and nothing was paid.", element("p", "", factList(admitted.refused)));
        return;
      }
      run = admitted.run;
      count = new LoomAlive.Count(run);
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
  $("goes").addEventListener("change", () => goTo(at));
  $("along").addEventListener("input", () => goTo(Number($("along").value)));
  $("to-peak").addEventListener("click", () => {
    goTo(way().peakAt);
    $("along").focus(); // the button is off now, and must not take the keyboard with it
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
