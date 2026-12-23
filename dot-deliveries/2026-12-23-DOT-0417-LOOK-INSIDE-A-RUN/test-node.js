"use strict";
const fs=require("fs"),crypto=require("crypto"),{parseLine,typed,scan}=require("./parser.js");
const input=fs.readFileSync(0,"utf8");
let lines=input.split("\n");if(lines.at(-1)==="")lines.pop();
for(let line of lines){try{let a=typed(parseLine(line));console.log(crypto.createHash("sha256").update(JSON.stringify(a)).digest("hex"))}catch(e){console.log("REFUSED "+e.message)}}
