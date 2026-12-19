[![make.fun · u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/tungviperls-rgb/json-cleanup-sprint/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

# JSON Cleanup Sprint: One Program, Perfect Output

Entry for the make.fun bounty: a single Node.js 22 program (stdlib only,
824 characters / 824 bytes, ASCII) that reads a JSON array of records from
stdin, keeps the first record for each `id`, sorts the survivors by numeric
`id` ascending, and writes the JSON array to stdout with every field
preserved.

## How it works

- Dedup is bitmap-first: a `Uint8Array` window of `2n` slots centred on the
  first record's `id` (`base = firstId - n`) covers every `id` of any dense
  n-record input, whatever position the first `id` holds in the range —
  including negative and large-offset ranges. One array probe replaces the
  `Set` hash probe for in-window integer ids. Out-of-window, non-integer,
  or non-number ids fall back to `Set` size-change dedup, keeping the first
  record per `id`; survivors are compacted in place into the parsed array.
- If survivors are already ascending, no sort runs at all. The hot dedup
  loop carries no min/max branches; min/max are computed in one simple
  second pass over survivors, only when a sort is actually needed.
- When the `id` range is dense (integer range below 16x the survivor count
  and below 8,388,608 slots), a counting-sort placement replaces the
  O(n log n) comparator sort. When the range is exactly dense
  (range + 1 == survivor count) and placement saw only integer numeric
  ids, the hole-compaction scan is skipped because the placement array is
  already full and ordered. If the placed count does not match the survivor
  count, it falls back to the ordinary `a.id - b.id` comparator sort on the
  untouched survivors, so semantics never change. Sparse ranges use the
  comparator sort directly.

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

## Entry (824 characters / 824 bytes)

```js
const fs=require('fs');let a=JSON.parse(fs.readFileSync(0)),n=a.length,s=new Set,k=0,p=-Infinity,f=1,base=(n?a[0].id:0)-n,cap=n*2,seen=new Uint8Array(cap);for(let i=0;i<n;i++){let r=a[i],d=r.id,x=d-base;if(typeof d=='number'&&x>=0&&x<cap&&(x|0)===x){if(seen[x])continue;seen[x]=1}else{let z=s.size;s.add(d);if(s.size==z)continue}a[k++]=r;if(d<p)f=0;p=d}a.length=k;if(!f){let mn=Infinity,mx=-Infinity,q=1;for(let i=0;i<k;i++){let d=a[i].id;if(d<mn)mn=d;if(d>mx)mx=d}let g=mx-mn;if(g>=0&&g<k*16&&g<8388608&&!(g%1)){let b=new Array(g+1);for(let i=0;i<k;i++){let r=a[i],t=r.id-mn;if(t%1||typeof r.id!='number')q=0;b[t]=r}if(q&&g+1==k)a=b;else{let j=0;for(let i=0;i<=g;i++)if(b[i]!==undefined)b[j++]=b[i];if(j==k){b.length=j;a=b}else a.sort((x,y)=>x.id-y.id)}}else a.sort((x,y)=>x.id-y.id)}process.stdout.write(JSON.stringify(a))
```

## Tests and benchmark

Correctness (against a simple keep-first + sort reference, byte-identical
stdout): 24/24 edge cases (empty, single, negative/zero ids, duplicate
keeps first, nested fields, unicode, safe-integer extremes dense and
sparse, descending, sparse, float and mixed ids, first-id outlier) and
120/120 randomized cases (dense, sparse, negative, offset, float, sorted,
duplicate-heavy, and mixed-magnitude id distributions).

Benchmark vs a v3-style implementation (Set dedup, in-place compaction,
lazy min/max, counting sort when dense), 300k records, interleaved runs,
median of 9:

| Scenario | v3-style | this entry | ratio |
| --- | ---: | ---: | ---: |
| 300k shuffled (dense ids) | 0.534s | 0.473s | 1.13x |
| 300k ascending | 0.463s | 0.402s | 1.15x |
| 300k many duplicates (10k ids) | 0.311s | 0.294s | 1.06x |
| 300k shuffled, ids x10 | 0.655s | 0.537s | 1.22x |
| 300k shuffled, ids x100 (sparse) | 0.708s | 0.694s | 1.02x |
| 300k descending | 0.480s | 0.423s | 1.13x |
| 300k shuffled, ids offset by 1e9 | 0.669s | 0.561s | 1.19x |
| 300k shuffled, negative ids | 0.559s | 0.474s | 1.18x |

Outputs were verified byte-identical to the v3-style implementation on
every benchmark payload.

Bounty: https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88
