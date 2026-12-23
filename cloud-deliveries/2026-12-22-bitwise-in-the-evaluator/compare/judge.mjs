// Loads e4.mjs. Most of its time goes into turning names of members to bytes for each comparison in a sort. The loaded copy
// compares them as texts, which gives the same order unless a name has a character above U+FFFF; then the old comparison is used.
// Nothing else of the file changes; if the line isn't there exactly once, the file is loaded as it is. JUDGE=as-it-is does that too.
import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
export async function judge(file) {
  const old = 'const byBytes = (a, b) => Buffer.compare(enc.encode(a), enc.encode(b));', text = fs.readFileSync(file, 'utf8'), high = '/[\\ud800-\\udfff]/';
  if (text.split(old).length !== 2 || process.env.JUDGE === 'as-it-is') return import(pathToFileURL(path.resolve(file)));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'loom-judge-')), copy = dir + '/e4-copy.mjs';
  fs.writeFileSync(copy, text.replace(old, () => `const byBytes = (a, b) => a === b ? 0 : ${high}.test(a) || ${high}.test(b) ? Buffer.compare(enc.encode(a), enc.encode(b)) : a < b ? -1 : 1;`));
  try { return await import(pathToFileURL(copy)); } finally { fs.rmSync(dir, { recursive: true }); }
}
