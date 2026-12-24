// Direct Node fallback using the two modules consumed by index.html.
const Path = require('node:path');
const assert = require('node:assert/strict');
const base = Path.resolve(__dirname, '../visitor-packet');
const Loom = require(Path.join(base,'loom.js'));
const examples = require(Path.join(base,'examples.js'));
for (const [idx, before, after, want] of [
  [1, '"five": 5', '"five": 6', [['7','36','3'],['8','36','4']]],
  [17, '"number": 17','"number": 23',[['⟨3, 2⟩','98','7'],['⟨4, 3⟩','98','8']]]
]) {
  const e = examples[idx];
  assert.equal(e.document.split(before).length, 2);
  const edited = e.document.replace(before,after);
  for (const [which, source] of [e.document,edited].entries()) {
    const start = Loom.readStart(source);
    const edition = start.profile === "a4-pair" ? "Edition 4 (a4-pair)" : `Edition 3 (${start.profile})`;
    const {run, refused} = Loom.admit(start,'ordinary');
    assert.ok(run && !refused);
    let n=0;
    while (!run.outcome && n++ < 100 && run.next()) {}
    assert.equal(run.outcome?.kind,'result');
    const result = Loom.show(run.outcome.value,20000);
    const W = start.grant.get("W") - run.work;
    const C = start.grant.get("C") - run.construction;
    const last = run.events.at(-1);
    console.log(JSON.stringify({example:e.title,modified:Boolean(which),edition,result,paid:[String(W),String(C)],left:[String(run.work),String(run.construction)],steps:run.events.length,lastStepPaid:last.price.map(String),lastStepBefore:last.before.map(String)}));
    assert.equal(result.replaceAll(' ',''),want[which][0].replaceAll(' ',''));
    assert.equal(String(W),want[which][1]);
    assert.equal(String(C),want[which][2]);
  }
}
