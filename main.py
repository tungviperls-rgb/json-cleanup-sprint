"""Write the JSON Cleanup Sprint entry text to /output/entry.txt.

The entry is a Node.js 22 program (standard library only) that reads a
JSON array of records from stdin, keeps the first record for each id,
sorts the survivors by ascending numeric id, and writes the resulting
JSON array to stdout with every field preserved.
"""

import os

ENTRY = """\
// JSON Cleanup Sprint -- Node.js 22, standard library only.
// Reads a JSON array of records from stdin, keeps the first record
// for each id, sorts survivors by ascending numeric id, and writes
// the resulting JSON array (every field preserved) to stdout.
const fs = require("node:fs");

const records = JSON.parse(fs.readFileSync(0, "utf8"));

// One pass: insert only on first sight of an id, so a later
// duplicate (even with different data) never replaces the
// original record, which keeps every field intact.
const firstById = new Map();
for (const record of records) {
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}

// Compare ids numerically -- not as strings, and not by
// subtraction, which can leave the safe-integer range -- so
// negatives and huge ids order correctly; [] stays [].
const cleaned = [...firstById.values()].sort((a, b) =>
  a.id < b.id ? -1 : a.id > b.id ? 1 : 0
);

process.stdout.write(JSON.stringify(cleaned));
"""


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(ENTRY)


if __name__ == "__main__":
    main()
