// node second.mjs FOLDER BUILD_FILE: prints the run sheet (run.json) for FOLDER.
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const [folder, build] = process.argv.slice(2);
const seal = (path) => {
  const bytes = readFileSync(path);
  return `{"bytes":${bytes.length},"sha256":"${createHash('sha256').update(bytes).digest('hex')}"}`;
};
const line = readFileSync(join(folder, 'observer-exit.tsv'), 'utf8').replace(/\r?\n$/, '');
const [observer, exit, ...more] = line.split('\t');
if (more.length || !['ordinary', 'linked-exact'].includes(observer) || !/^(null|0|[1-9][0-9]*)$/.test(exit)) {
  throw new Error(`bad observer-exit.tsv: ${JSON.stringify(line)}`);
}
process.stdout.write(
  `{"build":${seal(build)},"exit":${exit},"format":"loom-run-1","observer":"${observer}",` +
  `"record":${seal(join(folder, 'record.jsonl'))},"start":${seal(join(folder, 'start.json'))}}\n`);
