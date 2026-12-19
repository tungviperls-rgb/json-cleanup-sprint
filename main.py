#!/usr/bin/env python3
"""Write the JSON Cleanup Sprint entry program to entry.txt.

The entry is a Node.js 22 (stdlib only) program that reads a JSON array of
records from stdin, keeps the first record for each id, sorts the survivors
by numeric id ascending, and writes the JSON array to stdout with every
field preserved.

Improvements over the v3 approach (Set dedup, in-place compaction, lazy
min/max, counting sort when the id range is dense):
  * Dedup is bitmap-first: a Uint8Array window of 2n slots centred on the
    first record's id (base = firstId - n) covers every id of any dense
    n-record input, whatever position the first id holds in the range,
    including negative and large-offset ranges. One array probe replaces
    the Set hash probe for in-window integer ids; out-of-window,
    non-integer, or non-number ids fall back to the same Set size-change
    dedup as before, so semantics never change.
  * The hot dedup loop carries no min/max branches: it only tracks
    whether survivors stayed ascending. min/max are computed in one
    simple second pass over survivors, and only when a sort is actually
    needed. stdin is read as a Buffer (JSON.parse coerces it), skipping
    an explicit utf8 decode argument.
  * Counting sort keeps the dense-range guard and the placement-count
    fallback, and additionally skips the hole-compaction scan entirely
    when the range is exactly dense (range + 1 == survivor count) and
    the placement loop saw only integer numeric ids, because the
    placement array is then already full and ordered.
"""

import os

ENTRY = (
    "const fs=require('fs');"
    "let a=JSON.parse(fs.readFileSync(0)),n=a.length,s=new Set,"
    "k=0,p=-Infinity,f=1,base=(n?a[0].id:0)-n,cap=n*2,seen=new Uint8Array(cap);"
    "for(let i=0;i<n;i++){let r=a[i],d=r.id,x=d-base;"
    "if(typeof d=='number'&&x>=0&&x<cap&&(x|0)===x){if(seen[x])continue;seen[x]=1}"
    "else{let z=s.size;s.add(d);if(s.size==z)continue}"
    "a[k++]=r;if(d<p)f=0;p=d}"
    "a.length=k;"
    "if(!f){let mn=Infinity,mx=-Infinity,q=1;"
    "for(let i=0;i<k;i++){let d=a[i].id;if(d<mn)mn=d;if(d>mx)mx=d}"
    "let g=mx-mn;"
    "if(g>=0&&g<k*16&&g<8388608&&!(g%1)){let b=new Array(g+1);"
    "for(let i=0;i<k;i++){let r=a[i],t=r.id-mn;"
    "if(t%1||typeof r.id!='number')q=0;b[t]=r}"
    "if(q&&g+1==k)a=b;"
    "else{let j=0;for(let i=0;i<=g;i++)if(b[i]!==undefined)b[j++]=b[i];"
    "if(j==k){b.length=j;a=b}else a.sort((x,y)=>x.id-y.id)}}"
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
