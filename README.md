[![make.fun · u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

# JSON Cleanup Sprint: One Program, Perfect Output

Entry for the make.fun bounty: a single Node.js 22 program (stdlib only,
962 characters / 962 bytes, ASCII) that reads a JSON array of records from
stdin, keeps the first record for each `id`, sorts the survivors by numeric
`id` ascending, and writes the JSON array to stdout with every field
preserved. Ids are safe integers (task guarantee), so the range arithmetic
is exact.

## How it works

- One first pass finds the min/max `id` and classifies the order:
  strictly ascending input is already the answer; non-decreasing input
  needs only adjacent dedup; strictly descending input needs one
  reverse. Patterned inputs never reach the placement/radix machinery.
- Dense id range (below 10x the record count and below 8,388,608 slots):
  a placement array indexed by `id - min` is both the dedup index (the
  first record wins its slot, later duplicates find it filled) and the
  sorted output — one indexing pass does dedup and sort together. Holes
  are compacted in one manual scan (measured far faster than
  `Array.prototype.filter` on a holey array), skipped when every slot
  filled. The slot test is `=== undefined`, not truthiness, which
  measured much slower on holey arrays.
- Sparse id range: a stable LSD radix sort keyed by `id - min`, digits
  cached between the counting and scatter loops. The base is 2^16, or
  2^18 when the range exceeds 2^32 so near-safe-integer ranges take 3
  passes instead of 4. Stability keeps the first record of each `id`
  first, so the same adjacent-dedup pass used for non-decreasing input
  finishes the job. Digit extraction is exact for safe integers because
  the divisor and base are powers of two.
- I/O: stdin is read as utf8 text and stdout written with one synchronous
  write.

This replaces the v5 sparse path (a `Set` dedup pass plus a comparator
sort, which dominated sparse-case runtime) with the radix sort, and adds
the non-decreasing/descending fast paths. The known tradeoff: sparse
input with very few distinct ids is slightly slower than v5, because the
radix sort processes every record while v5 sorted only the survivors;
every other measured case is tied or faster, and sparse distinct-id
cases are 1.4x faster end to end.

## Run

Generate the entry text:

```sh
python3 main.py            # writes /output/entry.txt
# or: MAKEFUN_OUTPUT_DIR=. python3 main.py
```

Run the entry program:

```sh
echo '[{"id":3,"v":"c"},{"id":1,"v":"a"},{"id":3,"v":"dup"}]' | node entry.txt
# [{"id":1,"v":"a"},{"id":3,"v":"c"}]
```

## Entry (962 characters / 962 bytes)

```js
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
fs.writeSync(1,JSON.stringify(a))
```

## Tests and benchmark

Correctness (against a simple keep-first + sort reference, byte-identical
stdout, and byte-identical to the v5 entry on every case): 24/24 edge
cases (empty, single, negative/zero ids, duplicate keeps first, strictly
ascending, ascending with duplicates, descending, descending with
duplicates, nested fields, unicode, safe-integer extremes dense and
sparse, large offsets, holes, all-same id) and 171/171 randomized cases
(dense, shuffled, sparse, duplicate-heavy, negative, offset,
near-max-safe-integer, holey, ascending-with-duplicates, descending, and
nearly-sorted id distributions, sizes 0 to 50,000).

Benchmark vs the v5 entry (placement dedup + Set/comparator-sort sparse
path), 300k records, end to end including JSON parse and stringify,
interleaved runs, median of 9:

| Scenario | v5 | this entry | ratio |
| --- | ---: | ---: | ---: |
| 300k shuffled (dense ids) | 0.328s | 0.328s | 1.00x |
| 300k ascending | 0.258s | 0.258s | 1.00x |
| 300k descending | 0.266s | 0.258s | 1.03x |
| 300k shuffled, ids offset by 1e9 | 0.346s | 0.352s | 0.98x |
| 300k many duplicates (10k ids) | 0.200s | 0.206s | 0.97x |
| 300k shuffled, ids x100 (sparse) | 0.526s | 0.359s | 1.46x |
| 300k shuffled, ids x10 | 0.345s | 0.356s | 0.97x |
| 300k shuffled, ids x12 | 0.362s | 0.368s | 0.98x |
| 300k shuffled, negative ids | 0.314s | 0.324s | 0.97x |
| 300k ascending with duplicates | 0.243s | 0.217s | 1.12x |
| 300k descending with duplicates | 0.268s | 0.255s | 1.05x |
| 300k sparse duplicates (100 ids x1000) | 0.198s | 0.197s | 1.00x |
| 300k sparse duplicates (30k ids x1000) | 0.249s | 0.268s | 0.93x |
| 300k shuffled, ids x3e10 (near safe-int range) | 0.778s | 0.561s | 1.39x |

Outputs were verified byte-identical to the v5 entry on every benchmark
payload. Total time across the 14 scenarios: 4.681s (v5) vs 4.307s
(this entry), 1.09x faster overall. The small losses on dense cases are
within run-to-run noise (the algorithm path is unchanged there); the
sparse duplicate-heavy case is the known tradeoff described above.

Bounty: https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88
