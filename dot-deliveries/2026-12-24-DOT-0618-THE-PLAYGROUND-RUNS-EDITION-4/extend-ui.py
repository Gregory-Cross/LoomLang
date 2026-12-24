from pathlib import Path
import sys
p=Path(sys.argv[1]);f=p/'app.js';s=f.read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,a[:80]
 s=s.replace(a,b)
sub('const OPERATOR = { add: " + ", sub: " − " };','const OPERATOR = { add: " + ", sub: " − ", mul: " × " };')
sub('case "add": case "sub": add(box, operand(0), OPERATOR[site.op], operand(1)); break;','case "add": case "sub": case "mul": add(box, operand(0), OPERATOR[site.op], operand(1)); break;')
sub('add: "the binary digits of the answer", sub:', 'mul: "the binary digits of the product", divmod: "the quotient, remainder and pair (zero division reuses its contents)", shl: "the binary digits of the shift", shr: "the binary digits of the shift", and: "the binary digits of the answer", or: "the binary digits of the answer", xor: "the binary digits of the answer", add: "the binary digits of the answer", sub:')
sub('    const { parts } = Loom.quote(event.site.op, event.operands);\n    row("Work", element("b", "", `${work}`), ` = ${parts.map(([label, amount]) => `${amount} (${label})`).join(" + ")}`);\n    if (construction === null) row("Construction", `not measured, because work ran out first; between ${event.possible.low} and ${event.possible.high}`);','''    const { parts } = event.parts ? event : Loom.quote(event.site.op, event.operands, event.before[0]);
    if (event.certified) row("Work", "too much work; a width certificate establishes it without computing the price");
    else row("Work", element("b", "", `${work}`), ` = ${parts.map(([label, amount]) => `${amount} (${label})`).join(" + ")}`);
    if (construction === null) row("Construction", event.possible?.members ? `not measured; possible sizes ${event.possible.members.join(", ")}` : event.possible ? `not measured; between ${event.possible.low} and ${event.possible.high}` : "not measured");''')
sub('    } else if (outcome.axis) {','    } else if (outcome.kind === "incomplete") {\n      lines.push(element("b", "", "Incomplete browser run: "), outcome.cause, ". This is not a Loom allowance refusal.");\n    } else if (outcome.axis) {')
sub('`This step needs ${event.price[i]} and ${event.before[i]} is left. Nothing was taken for it.`','event.certified ? "A width certificate shows the work cannot fit. Nothing was taken for it." : `This step needs ${event.price[i]} and ${event.before[i]} is left. Nothing was taken for it.`')
sub('    $("problem").hidden = true;\n    try {','    $("problem").hidden = true;\n    $("edition").textContent = "Edition: not yet read";\n    try {')
sub('      start = Loom.readStart(source);\n      const admitted','      start = Loom.readStart(source);\n      $("edition").textContent = start.profile === "a4-pair" ? "Edition 4 (a4-pair)" : `Edition 3 (${start.profile})`;\n      const admitted')
f.write_text(s);f=p/'index.html';s=f.read_text();sub('      <p id="about"></p>','      <p id="about"></p>\n      <p id="edition" role="status">Edition: not yet read</p>');f.write_text(s)
f=p/'examples.js';s=f.read_text();sub('  ];\n});','''    {
      id: "edition4-divmod",
      title: "18. Edition 4: quotient and remainder",
      text: "Divide 17 by 5. Edition 4 returns both answers as a pair, ⟨3,2⟩. Work pays for the digit steps and construction for two new naturals and their pair. Change 17 to 23 and run again.",
      document: start("edition4-divmod", {
        profile: "a4-pair", pool: { number: 17, divisor: 5 }, input: "number", grant: { W: 300, C: 40 },
        definitions: { main: { parameters: ["x"], root: "answer",
          sites: { answer: ["prim","divmod",["left","right"]], left: ["local","main.x"], right: ["literal","divisor"] } } },
        selection:["main","answer",1],
      }),
    },
  ];
});''');f.write_text(s)
