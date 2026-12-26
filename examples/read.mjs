// Run node examples/read.mjs data/netflix/current/titles.jsonl [WORK_ID]
import { createReadStream } from "node:fs";
import { createInterface } from "node:readline";

const [, , path, wanted] = process.argv;
const input = createReadStream(path, { encoding: "utf8" });
const lines = createInterface({ input, crlfDelay: Infinity });
for await (const line of lines) {
  const work = JSON.parse(line);
  // Keep opaque identifiers as strings, including large numeric-looking IDs.
  if (wanted !== undefined && work.id !== wanted) continue;
  console.log(work.id, work.titles, work.year);
  for (const season of work.seasons) {
    for (const ep of season.episodes) {
      console.log(work.id, season.id, season.number, ep.id, ep.n);
    }
  }
  break;
}
input.destroy();
