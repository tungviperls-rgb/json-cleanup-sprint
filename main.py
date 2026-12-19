#!/usr/bin/env python3
"""Write the JSON Cleanup Sprint entry program to entry.txt.

The entry is a Node.js 22 (stdlib only) program that reads a JSON array of
records from stdin, keeps the first record for each id, sorts the survivors
by numeric id ascending, and writes the JSON array to stdout with every
field preserved. Ids are safe integers (task guarantee), so the range
arithmetic below is exact.

Design (v5, replacing v4's bitmap-window dedup):
  * One first pass finds min/max id and whether ids are strictly
    ascending. Strictly ascending input has no duplicates and is already
    sorted, so it is written out untouched.
  * Dense id range (below 16x the record count and below 8,388,608
    slots): a placement array indexed by id - min is both the dedup
    index (the first record wins its slot, later duplicates find it
    filled) and the sorted output. When every slot filled, the array is
    already the answer and the hole-compaction scan is skipped.
  * Sparse id range: one Set pass keeps the first record per id
    (size-change probe), compacting survivors in place, then a numeric
    comparator sort. The comparator's sign is exact for safe integers.
  * I/O: stdin is read as utf8 text and stdout written with one
    synchronous write, which measured faster end to end than parsing a
    Buffer and using process.stdout.write on 300k-record inputs.
"""

import os

ENTRY = """\
// First record per id wins; survivors sorted by ascending id.
const fs=require('fs');
let a=JSON.parse(fs.readFileSync(0,'utf8')),n=a.length;
let min=Infinity,max=-Infinity,prev=-Infinity,sorted=1;
for(let i=0;i<n;i++){let id=a[i].id;
if(id<min)min=id;if(id>max)max=id;
if(id<=prev)sorted=0;prev=id;}
if(!sorted){let range=max-min;
if(range<n*16&&range<8388608){
// Dense ids (safe integers, exact range): the placement array
// is both the dedup index and the sorted output.
let b=new Array(range+1),filled=0;
for(let i=0;i<n;i++){let slot=a[i].id-min;
if(b[slot]===undefined){b[slot]=a[i];filled++;}}
if(filled<range+1){let j=0; // compact the holes
for(let i=0;i<=range;i++)if(b[i]!==undefined)b[j++]=b[i];
b.length=j;}
a=b;
}else{
// Sparse ids: a Set keeps first records, then numeric sort.
let seen=new Set,k=0;
for(let i=0;i<n;i++){let size=seen.size;seen.add(a[i].id);
if(seen.size>size)a[k++]=a[i];}
a.length=k;a.sort((x,y)=>x.id-y.id);
}}
fs.writeSync(1,JSON.stringify(a))"""


def main() -> None:
    raw = ENTRY.encode("ascii")  # raises if the entry is not pure ASCII
    if len(ENTRY) > 995 or len(raw) > 995:
        raise ValueError(
            f"entry too long: {len(ENTRY)} characters, {len(raw)} bytes "
            "(limit 995 each, gate is 1000)"
        )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="ascii", newline="\n") as fh:
        fh.write(ENTRY)
    print(f"wrote {out_path}: {len(ENTRY)} characters, {len(raw)} bytes")


if __name__ == "__main__":
    main()
