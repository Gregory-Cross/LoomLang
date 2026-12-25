/*
 * How much a run holds at once, counted beside the evaluator in loom.js.
 *
 * Nothing in Loom limits this yet. The rules of counting are a draft, and one
 * of them is an open question, so everything is counted both ways:
 *   stays: a call in last place of ANOTHER definition waits for that call;
 *   goes:  it lets go of all it held, as a call of the same definition always does.
 * docs/start/alive.py counts the same from a record. The two were written apart.
 *
 * At each priced step: what is held just before it, in three parts, and what it
 * asks for on top. A step that was not covered asks for nothing here.
 */
(function (root, make) {
  if (typeof module === "object" && module.exports) module.exports = make();
  else root.LoomAlive = make();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const LIMIT = 300000; // steps counted; later ones are left out, and the page says so

  /** Digits of a number, 1 and 1 for each field of a tuple, 2 for a case. */
  const size = (value) => (value.kind === "natural" ? Number(value.width) : value.kind === "tuple" ? 1 + value.fields.length : 2);
  const parts = (value) => (value.kind === "tuple" ? value.fields : value.kind === "case" ? [value.payload] : []);

  function variables(pattern, value, found) {
    if (pattern.form === "var") found.push(value);
    else if (pattern.inner) variables(pattern.inner, value.payload, found);
    return found;
  }

  class Way {
    constructor(run, goes) {
      this.run = run;
      this.goes = goes;
      this.owners = new Map(); // value made by the run -> how many places hold it
      this.now = { values: 0, calls: 0, names: 0 };
      // One open call each: the values its names stand for, what is under way in it, and
      // `waits`, the finished parts of that; `kept` while it waits for another call.
      this.frames = [];
      this.expected = null; // the site of the next step
      this.rows = { values: [], calls: [], names: [], asked: [] };
      this.peak = 0;
      this.peakAt = 0;
    }

    made(value) {
      const name = this.run.name(value);
      return Array.isArray(name) && name[0] === "formed";
    }

    hold(value) {
      if (this.made(value)) this.owners.set(value, (this.owners.get(value) ?? 0) + 1);
    }

    /** Some places let go. A value that nobody holds is gone, and lets go of its parts. */
    drop(places) {
      const values = [...places];
      while (values.length > 0) {
        const value = values.pop();
        if (!this.made(value)) continue;
        const left = this.owners.get(value) - 1;
        if (left > 0) this.owners.set(value, left);
        else {
          this.owners.delete(value);
          this.now.values -= size(value);
          for (const part of parts(value)) values.push(part);
        }
      }
    }

    form(value) {
      this.now.values += size(value);
      for (const part of parts(value)) this.hold(part);
    }

    sum(i) {
      const { values, calls, names, asked } = this.rows;
      return values[i] + calls[i] + names[i] + asked[i];
    }

    /** The next step of the run. */
    take(event) {
      const { site, operands, status } = event;
      const frame = this.frames.at(-1);
      const call = site.op === "call";
      if (this.expected && this.expected !== site) throw new Error(`the count expected ${this.expected.name}, not ${site.name}`);
      const last = call && (site.target === site.definition || this.goes) && frame.doing.every((d, i) => d.kind === "end" || i === frame.doing.length - 1);
      const keeps = call && !last ? frame.names.length + frame.waits - operands.length : 0;
      const covered = status === "paid" || status === "interrupted hold" || status === "interrupted commit";
      const asked = !covered ? 0 : site.op === "entry" ? 1 : call ? (last ? 0 : 1 + keeps) : Number(event.price[1]);
      const { rows, now } = this;
      rows.values.push(now.values);
      rows.calls.push(now.calls);
      rows.names.push(now.names);
      rows.asked.push(asked);
      const sum = this.sum(rows.asked.length - 1);
      if (asked > 0 && sum > this.peak) [this.peak, this.peakAt] = [sum, rows.asked.length];
      if (status !== "paid") return;

      if (site.op === "entry" || call) {
        if (call) {
          frame.doing.pop(); // its arguments go on to the names of the new call
          frame.waits -= operands.length;
          if (last) {
            this.drop(frame.names);
            this.frames.pop();
          } else {
            frame.kept = keeps;
            now.names += keeps;
          }
        }
        if (!last) now.calls++;
        const target = call ? site.target : site.definition;
        const names = [...operands];
        this.frames.push({ names, doing: [], waits: 0, kept: 0 });
        if (target.root) return void this.go(target.root);
        const fits = event.then.find((note) => note.kind === "rule");
        if (!fits) return; // the run has failed
        const rule = target.rules[fits.rule];
        rule.patterns.forEach((pattern, i) => {
          for (const value of variables(pattern, operands[i], [])) {
            this.hold(value);
            names.push(value);
          }
        });
        return void this.go(rule.body);
      }

      const { value } = event;
      if (event.formation) {
        if (site.op === "divmod" && operands[1].value > 0n) value.fields.forEach((field) => this.form(field));
        this.form(value);
      }
      this.hold(value);
      if (operands.length > 0) {
        frame.doing.pop();
        frame.waits -= operands.length;
        this.drop(operands);
      }
      this.give(value);
    }

    /** Down to the next step. */
    go(site) {
      const { doing } = this.frames.at(-1);
      for (;;) {
        if (site.op === "let") doing.push({ kind: "let", site }), (site = site.initializer);
        else if (site.op === "case_of") doing.push({ kind: "case_of", site }), (site = site.subject);
        else if (site.operands.length > 0) doing.push({ kind: "operands", site, done: 0 }), (site = site.operands[0]);
        else break;
      }
      this.expected = site;
    }

    /** A value, held once on its way, goes to whatever waits for it. */
    give(value) {
      for (;;) {
        const frame = this.frames.at(-1);
        const doing = frame.doing.at(-1);
        if (!doing) {
          this.drop(frame.names);
          this.frames.pop();
          this.now.calls--;
          const caller = this.frames.at(-1);
          if (!caller) {
            this.drop([value]);
            this.expected = null;
            return;
          }
          this.now.names -= caller.kept;
          caller.kept = 0;
          continue;
        }
        const { kind, site } = doing;
        if (kind === "operands") {
          frame.waits++;
          doing.done++;
          if (doing.done === site.operands.length) this.expected = site;
          else this.go(site.operands[doing.done]);
          return;
        }
        frame.doing.pop();
        if (kind === "end") this.drop([frame.names.pop()]);
        else if (kind === "let") {
          frame.names.push(value);
          frame.doing.push({ kind: "end" });
          return void this.go(site.body);
        } else {
          const mine = value.kind === "case" && value.choice === site.choice;
          const arm = mine && site.arms.find((a) => a.number === value.number);
          if (arm) {
            this.hold(value.payload);
            frame.names.push(value.payload);
            frame.doing.push({ kind: "end" });
          }
          this.drop([value]);
          if (mine) return void this.go(arm ? arm.body : site.otherwise);
          value = this.run.none;
        }
      }
    }
  }

  class Count {
    constructor(run, limit = LIMIT) {
      this.limit = limit;
      this.steps = 0; // steps counted
      this.full = false; // a step came after the limit
      this.stays = new Way(run, false);
      this.goes = new Way(run, true);
    }

    /** What the largest count so far may be called: only a run that gave its result, counted to the end, has a peak without an "until". */
    heading(outcome) {
      if (!outcome || this.full) return "Peak so far";
      return outcome.kind === "result" ? "Peak" : "Peak up to where the run stopped";
    }

    /** To be told of every step, once and in order. */
    take(event) {
      if (this.steps >= this.limit) {
        if (!this.full) for (const way of [this.stays, this.goes]) way.owners.clear(), (way.frames = []);
        this.full = true;
        return;
      }
      this.steps++;
      this.stays.take(event);
      this.goes.take(event);
    }
  }

  return { Count, LIMIT };
});
