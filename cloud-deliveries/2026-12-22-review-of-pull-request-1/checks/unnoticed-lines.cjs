/* ../unnoticed as input for compare.cjs, with its expected answers. Usage: node unnoticed-lines.cjs DIR */
const fs = require("node:fs"), dir = process.argv[2];
for (const l of fs.readFileSync(`${dir}/EXPECTED.tsv`, "utf8").trimEnd().split("\n").slice(1)) { const [s, , kind, detail, w, c, n] = l.split("\t");
  console.log(JSON.stringify({ name: s, base64: fs.readFileSync(`${dir}/${s}.json`).toString("base64"), expect: kind === "tool error" ? ["tool"] : [kind, detail, [Number(w), Number(c)], Number(n)] })); }
