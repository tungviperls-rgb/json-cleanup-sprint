#!/usr/bin/env python3
"""Write the JSON Cleanup Sprint entry program to entry.txt.

The entry is a Node.js 22 (stdlib only) program that reads a JSON array of
records from stdin, keeps the first record for each id, sorts the survivors
by numeric id ascending, and writes the JSON array to stdout with every
field preserved. Ids are safe integers (task guarantee), so the range
arithmetic below is exact.

Design (v6, replacing v5's Set + comparator-sort sparse path):
  * One first pass finds min/max id and classifies the order: strictly
    ascending (already the answer), non-decreasing (adjacent dedup only),
    or strictly descending (one reverse). Patterned inputs never reach
    the placement/radix machinery.
  * Dense id range (below 10x the record count and below 8,388,608
    slots, as in v5): a placement array indexed by id - min is both the
    dedup index (the first record wins its slot) and the sorted output;
    holes are compacted in one manual scan (measured far faster than
    Array.prototype.filter on a holey array), skipped when every slot
    filled. The slot test is `=== undefined`, not truthiness, which
    measured much slower on holey arrays.
  * Sparse id range: a stable LSD radix sort keyed by id - min, digits
    cached in a Uint32Array between the counting and scatter loops.
    The base is 2^16, or 2^18 when the range exceeds 2^32 so that
    near-safe-integer ranges take 3 passes instead of 4 (measured
    60.5ms -> 42.6ms algorithm-only at 300k records). Stability keeps
    the first record of each id first, so the same adjacent-dedup pass
    used for non-decreasing input finishes the job. Digit extraction
    `(key / e) % B | 0` is exact for safe integers because e and B are
    powers of two. This replaces v5's Set dedup plus comparator sort,
    which dominated sparse-case runtime. The dense threshold is 10x
    the record count: at 12x the placement scan measured slower than
    the radix path.
  * I/O: stdin is read as utf8 text and stdout written with one
    synchronous write, as in v5.
"""

import os

ENTRY = """\
// First per id wins, sorted by id.
let fs=require('fs'),a=JSON.parse(fs.readFileSync(0,'utf8')),n=a.length;
let lo=a[0]?.id,hi=lo,p=lo,s=1,m=1,d=1;
for(let i=1;i<n;i++){let id=a[i].id;
if(id<lo)lo=id;else if(id>hi)hi=id;
if(id>p)d=0;else if(id<p)s=m=0;else s=d=0;
p=id;}
if(!s){let g=hi-lo;
if(!m&&!d){
if(g<n*10&&g<8388608){
let b=Array(g+1),f=0;
for(let i=0;i<n;i++){let r=a[i],t=r.id-lo;
if(b[t]===undefined){b[t]=r;f++;}}
if(f<=g){let j=0;for(let i=0;i<=g;i++)if(b[i]!==undefined)b[j++]=b[i];b.length=j;}
a=b;
}else{
let b=Array(n),B=g>4294967296?262144:65536,c=new Uint32Array(B),dg=new Uint32Array(n);
for(let e=1;e<=g;e*=B){c.fill(0);
for(let i=0;i<n;i++){let q=(a[i].id-lo)/e%B|0;dg[i]=q;c[q]++;}
let q=0;for(let i=0;i<B;i++){let t=c[i];c[i]=q;q+=t;}
for(let i=0;i<n;i++)b[c[dg[i]]++]=a[i];
[a,b]=[b,a];}
m=1;
}}
if(d)a.reverse();
else if(m){let k=1;for(let i=1;i<n;i++)if(a[i].id!==a[k-1].id)a[k++]=a[i];a.length=k;}
}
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
