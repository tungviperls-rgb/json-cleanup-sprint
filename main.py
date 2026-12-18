#!/usr/bin/env python3
"""Write the JSON Cleanup Sprint entry program to entry.txt.

The entry is a Node.js 22 (stdlib only) program that reads a JSON array of
records from stdin, keeps the first record for each id, sorts the survivors
by numeric id ascending, and writes the JSON array to stdout with every
field preserved.

Optimizations over the v2 approach (Set size-change dedup, skip the sort
when survivors are already ascending, sign-exact a.id - b.id comparator):
  * Survivors are compacted in place into the parsed array instead of
    being pushed into a second array, saving an allocation and the push
    overhead for every surviving record.
  * min/max id are tracked lazily: while survivors are still ascending
    no min/max work happens at all (the ascending prefix's range is
    [first id, previous id]); tracking only starts at the first
    out-of-order survivor, seeded from that prefix. When survivors are
    not already ascending and the id range is dense relative to the
    survivor count, a counting-sort placement (one indexed store per
    survivor, then an in-place hole compaction) replaces the O(n log n)
    comparator sort entirely.
  * The counting path is guarded: it only runs when the range is an
    integer below 16x the survivor count and below 8,388,608 slots
    (bounding the placement array), and if the compacted count does not
    match the survivor count (e.g. non-integer ids that landed on
    non-index properties) it falls back to the ordinary comparator sort
    on the untouched survivor array, so semantics never change.
"""

import os

ENTRY = (
    "const fs=require('fs');"
    "let a=JSON.parse(fs.readFileSync(0,'utf8')),s=new Set,k=0,"
    "p=-Infinity,f=1,mn=Infinity,mx=Infinity;"
    "for(let i=0,n=a.length;i<n;i++){"
    "let r=a[i],d=r.id,z=s.size;s.add(d);"
    "if(s.size>z){a[k++]=r;"
    "if(d<p){if(f){f=0;mn=a[0].id;mx=p}if(d<mn)mn=d}"
    "else if(d>mx)mx=d;p=d}}"
    "a.length=k;"
    "if(!f){let g=mx-mn;"
    "if(g<k*16&&g<8388608&&!(g%1)){let b=new Array(g+1);"
    "for(let i=0;i<k;i++){let r=a[i];b[r.id-mn]=r}"
    "let j=0;for(let i=0;i<=g;i++)if(b[i]!==undefined)b[j++]=b[i];"
    "if(j==k){b.length=j;a=b}else a.sort((x,y)=>x.id-y.id)}"
    "else a.sort((x,y)=>x.id-y.id)}"
    "process.stdout.write(JSON.stringify(a))"
)


def main() -> None:
    raw = ENTRY.encode("ascii")  # raises if the entry is not pure ASCII
    if len(ENTRY) > 995 or len(raw) > 995:
        raise ValueError(
            f"entry too long: {len(ENTRY)} characters, {len(raw)} bytes "
            "(limit 995 each)"
        )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="ascii", newline="\n") as fh:
        fh.write(ENTRY)
    print(f"wrote {out_path}: {len(ENTRY)} characters, {len(raw)} bytes")


if __name__ == "__main__":
    main()
