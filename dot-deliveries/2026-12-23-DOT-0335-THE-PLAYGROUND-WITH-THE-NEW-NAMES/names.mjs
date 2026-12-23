/* Focused, bounded naming panel; no other suites or source files are loaded. */
import { createReadStream, readFileSync } from "node:fs";
import { createInterface } from "node:readline";
import { playground, recordSide, difference, text } from "./compare.mjs";
const [panel, handFile, mode] = process.argv.slice(2);
const fault = mode?.startsWith("F") ? mode : null;
const sealed = mode === "--sealed";
const repair = mode === "--r2";
if (mode && !sealed && !repair && mode !== "--projection-only" && !/^F[1-5]$/.test(mode)) throw new Error("unknown naming panel mode");
const projectionOnly = mode === "--projection-only" || sealed;
const hand = new Map(readFileSync(handFile, "utf8").trimEnd().split("\n").map((l) => {
  const { start, formation } = JSON.parse(l);
  const nums = (v) => typeof v === "number" ? BigInt(v) : Array.isArray(v) ? v.map(nums) :
    v && typeof v === "object" ? Object.fromEntries(Object.entries(v).map(([k,x]) => [k, nums(x)])) : v;
  return [start, nums(formation)];
}));
const targets = { F1: "N01-hit-natural", F2: "N03-seeded-hit", F3: "N29-commit", F4: "N30-two-live-origins", F5: "N14-get-alias" };
const lines = createInterface({ input: createReadStream(panel), crlfDelay: Infinity });
let bad = 0, count = 0;
const identities = new Set();
for await (const line of lines) {
  const r = JSON.parse(line);
  if (fault && (r.start !== targets[fault] || r.observer !== "linked-exact")) continue;
  if (sealed && r.authority !== "0307 sealed linked stream") continue;
  const identity = JSON.stringify([r.start, r.observer]);
  if (identities.has(identity)) throw new Error("duplicate naming offer: " + identity);
  identities.add(identity); count++;
  if (r.exit !== 0 || !r.expected) {
    console.log(JSON.stringify({ start:r.start, observer:r.observer, incomplete:true, exit:r.exit, adapter_error:r.adapter_error }));
    bad++; continue;
  }
  const ours = playground(Buffer.from(r.doc,"base64"),r.observer);
  const old = recordSide(Buffer.from(r.raw,"base64"));
  const expected = recordSide(Buffer.from(r.expected,"base64"),r.drop_sample);
  if (fault) {
    const formed = ours.events.filter(e => e.formation);
    let event;
    const name = (e,n) => {
      e.formation.name=n; e.stagedFormation.name=n; e.valueName=n; e.stageName=n;
    };
    if (fault === "F1") name(formed[1],["formed",1n]); // same equal result name
    if (fault === "F2") name(formed[0],"c"); // equal seed name
    if (fault === "F3") { event=formed.at(-1); event.formation=null; event.stagedFormation=null; event.valueName=null; event.stageName=null; }
    if (fault === "F4") {
      event=formed.find(e => e.formation.slots.length===2 && text(e.formation.slots[0])!==text(e.formation.slots[1]));
      event.formation.slots.reverse(); event.stagedFormation.slots.reverse();
    }
    if (fault === "F5") { event=ours.events.at(-1);event.valueName=["formed",99n];event.stageName=event.valueName; }
    const diff=difference(ours,expected);
    console.log(JSON.stringify({ fault, start:r.start, mismatch:diff }));
    bad+=Boolean(diff); continue;
  }
  const oldDifference=difference(ours,old), newDifference=difference(ours,expected);
  const actualFormations=ours.events?.filter(e=>e.formation).map(e=>e.formation) ?? [];
  const handMatch=hand.has(r.start) ? text(hand.get(r.start))===text(actualFormations) : null;
  bad+=Boolean(newDifference || (!projectionOnly && handMatch===false));
  console.log(JSON.stringify({start:r.start,observer:r.observer,oldDifference,newDifference,handMatch,
    formations:actualFormations.length, oldByteMatch:r.old_byte_match??null, eventCount:ours.events?.length??0,
    end:ours.kind === "run" ? Object.keys(ours.outcome).filter(k=>["result","stop","failure"].includes(k))[0] : ours.kind }));
}
if (fault && count!==1) throw new Error("fault must identify one offer");
if (!fault && count !== (sealed ? 80 : repair ? 40 : 680)) throw new Error("wrong naming panel offer count: " + count);
console.error(JSON.stringify({count,bad,fault,mode:mode??null}));
process.exitCode=bad?1:0;
