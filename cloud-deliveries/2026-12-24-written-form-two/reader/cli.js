"use strict";
// node cli.js FILE...   one JSON line for each file
const { readFileSync } = require("node:fs");
const LoomText = require("./loomtext.js");
const utf8 = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true });
for (const file of process.argv.slice(2)) {
  let said;
  const bytes = readFileSync(file);
  try {
    let text;
    try { text = utf8.decode(bytes); } catch {
      let line = 1; // the first line that isn't UTF-8; no other byte of UTF-8 is a line feed
      for (let at = 0; at < bytes.length; line++) {
        const end = bytes.indexOf(10, at) < 0 ? bytes.length : bytes.indexOf(10, at);
        try { utf8.decode(bytes.subarray(at, end)); } catch { break; }
        at = end + 1;
      }
      throw new LoomText.Refused(line, "the file isn't valid UTF-8");
    }
    said = { file, doc: LoomText.raw(LoomText.read(text).doc) };
  } catch (e) {
    if (!(e instanceof LoomText.Refused)) throw e;
    said = { file, line: e.line, refused: e.message };
  }
  console.log(JSON.stringify(said));
}
