"""Write the JSON Cleanup Sprint v2 entry text to /output/entry.txt.

The entry is a Node.js 22 program (standard library only) that reads a
JSON array of records from stdin, keeps the first record for each id,
sorts the survivors by ascending numeric id, and writes the resulting
JSON array to stdout with every field preserved.

v2 improves on v1's Map has()+set() loop: a Set size-change check
needs only one hash probe per record and stores no values, survivors
that already ascend skip the sort entirely, and the comparator uses
subtraction, whose sign is exact for safe-integer ids.
"""

import os

ENTRY = """\
// JSON Cleanup Sprint -- Node.js 22, standard library only.
// Reads a JSON array from stdin; first record per id wins,
// survivors sorted by ascending numeric id, fields preserved.
const fs = require("node:fs");
const records = JSON.parse(fs.readFileSync(0, "utf8"));

// One hash probe per record: add() is a no-op for a seen id, so a
// size change means first sighting; later duplicates, even with
// different data, never replace the original, fields intact.
const seen = new Set(), cleaned = [];
let ascending = true, previousId = -Infinity;
for (const record of records) {
  const size = seen.size;
  seen.add(record.id);
  if (seen.size === size) continue;
  ascending &&= record.id > previousId;
  previousId = record.id;
  cleaned.push(record);
}

// Ascending survivors skip the sort; otherwise a.id - b.id
// is sign-exact for safe-integer ids, negatives included.
if (!ascending) cleaned.sort((a, b) => a.id - b.id);
process.stdout.write(JSON.stringify(cleaned));
"""


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY)


if __name__ == "__main__":
    main()
