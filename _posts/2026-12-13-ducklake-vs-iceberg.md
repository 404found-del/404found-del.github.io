---
title: "DuckLake vs Iceberg, Measured: Where the Metadata Lives Matters"
kicker: "Measured"
topic: "Engineering"
description: "Same Parquet, same bytes on disk. After 500 small commits Iceberg carried 1,501 metadata files and 10x slower commits; DuckLake kept two. Measured."
date: 2026-12-13 10:00:00 +0530
last_modified_at: 2026-12-13
benchmark:
  script: "ducklake-vs-iceberg-benchmark.py"
  results: "results-ducklake-vs-iceberg-2026-12-13.json"
  setup: "DuckLake 1.0 via DuckDB 1.5.5 · pyiceberg 0.12.0 · local disk"
  run: "December 13, 2026"
faq:
  - q: "What is the difference between DuckLake and Apache Iceberg?"
    a: "Both store table data as Parquet files on object storage. The difference is the metadata. Iceberg writes it as files next to the data: every commit adds a new metadata.json, a manifest list and a manifest. DuckLake keeps all metadata as rows in a SQL database — SQLite, PostgreSQL or DuckDB — so a commit is a database transaction rather than a set of new files. Measured on identical data, the Parquet files were the same size; the metadata was not."
  - q: "Is DuckLake faster than Iceberg?"
    a: "For many small commits, measurably. Over 500 commits of 1,000 rows, DuckLake's median commit time stayed flat at 17–18 ms while pyiceberg's grew from 34.6 ms to 370.8 ms, because Iceberg's metadata grows with every snapshot. Reads through DuckDB were also faster on DuckLake after 500 commits: 35 ms against 201 ms for an aggregation. For a single bulk load the two were close. The writers differ — pyiceberg for Iceberg, DuckDB for DuckLake — so commit times compare implementations as well as formats."
  - q: "Does DuckLake store data in the database?"
    a: "Only small inserts, and only if you let it. DuckLake's data inlining stores inserts at or below a row limit in the catalog database instead of writing a Parquet file. The shipped limit is 10 rows, so a 1,000-row insert still becomes a Parquet file. Raising the limit to 1,000 removed every data file in the test, but commits took about 100 ms instead of 17 ms and reads got slower as inlined rows accumulated. Inlined data is meant to be flushed to Parquet periodically."
  - q: "How does a DELETE compare between DuckLake and Iceberg?"
    a: "Deleting 1% of a 2-million-row table, DuckLake wrote an 89 KB delete file in 0.06 seconds. pyiceberg 0.12 rewrote the entire 25 MB data file, taking 2.0 seconds and writing 283 times as many bytes, because it falls back to copy-on-write. The trade-off showed up on read: the aggregation afterwards took 75 ms on DuckLake, which has to apply the delete file, against 41 ms on the rewritten Iceberg table."
  - q: "Which engines can read and write DuckLake?"
    a: "The reference implementation is DuckDB's ducklake extension. There are DuckLake clients for Apache Spark (from MotherDuck), Trino (community projects), Apache DataFusion and pandas, and MotherDuck offers a hosted DuckLake service. Iceberg's ecosystem is far broader: Spark, Flink, Trino, Snowflake, Databricks, BigQuery, Athena and most commercial engines read and write it natively."
  - q: "What database does DuckLake need for its catalog?"
    a: "Any SQL database with primary keys; the DuckDB extension supports SQLite, PostgreSQL and DuckDB. A DuckDB or SQLite file is fine for one writer. For several engines or processes writing at once, use PostgreSQL, which is how multiple DuckDB instances coordinate on one DuckLake."
  - q: "Should I choose DuckLake or Iceberg?"
    a: "Choose DuckLake if DuckDB is your main engine, the platform is small to mid-sized, and you write often in small batches — streaming, CDC or frequent micro-batches — and want to avoid running Iceberg metadata maintenance. Choose Iceberg if several engines from different vendors must read and write the same tables, or if managed services like Snowflake, Databricks or Athena are in the picture. If you already run Iceberg, schedule snapshot expiry and manifest rewrites before considering a migration."
---

DuckLake and Iceberg both store your table as Parquet files on object storage.
What they disagree about is where the *metadata* lives — the record of which
files make up the table right now. **Iceberg writes that record as more files
next to the data. DuckLake keeps it as rows in a SQL database.** Almost everything
published comparing them is by DuckDB Labs or MotherDuck, so I measured it: same
data, same read engine, one machine.

The short version: **the Parquet was the same size. The metadata was not.** After
500 small commits, the Iceberg table carried 1,501 metadata files and its commits
had slowed tenfold. The DuckLake table carried two metadata files and its commits
took the same 17–18 ms throughout. A small `DELETE` cost DuckLake an 89 KB file
and pyiceberg a full 25 MB rewrite. Iceberg still wins on the thing that usually
decides it — how many engines can use your tables — and the measurements say
exactly what that costs you if you write often.

The [script](/benchmarks/ducklake-vs-iceberg-benchmark.py) and
[raw results](/benchmarks/results-ducklake-vs-iceberg-2026-12-13.json) are
published, as for every [benchmark on this site](/benchmarks/).

## What was measured

Same dataset as the site's other benchmarks: eleven columns of order data, seeded.
DuckLake 1.0 through DuckDB 1.5.5. Iceberg through pyiceberg 0.12.0 with a SQLite
catalog. **Reads go through DuckDB for both** — the `ducklake` and `iceberg`
extensions — so read latency is one engine reading two layouts. Parquet
compression is zstd on both sides; why that matters is below.

Three experiments:

- **Bulk load.** One commit of 2,000,000 rows.
- **Small commits.** 500 commits of 1,000 rows — the pattern of a streaming job,
  a CDC feed or a busy micro-batch. Iceberg measured twice: with pyiceberg's
  defaults, and tuned the way an operator would set up a streaming table.
  DuckLake measured twice: as shipped, and with data inlining raised so every
  commit stays in the database.
- **Delete 1%.** Remove 20,122 rows scattered across a 2-million-row table.

One caveat governs everything that follows. **The writers differ**: pyiceberg is
Python, DuckDB's DuckLake writer is C++. Commit latency therefore compares two
implementations, not just two formats. File counts and bytes are much closer to
properties of the formats themselves.

## Bulk load: a tie, with one trap

| 2,000,000 rows, one commit | DuckLake | Iceberg |
|---|---:|---:|
| Parquet data | 25.22 MB | 25.17 MB |
| Metadata files | 2 | 4 |
| Metadata bytes | 27 KB | 10 KB |
| Aggregation (DuckDB) | 0.021 s | 0.031 s |
| Point lookup (DuckDB) | 0.015 s | 0.064 s |

Same Parquet, same size to within 0.2%. Nothing about DuckLake makes data
smaller or larger; it's Parquet either way, and the
[format comparison](/essays/parquet-vs-orc-vs-avro-benchmark/) still applies.

The trap is a default. **DuckDB writes Parquet with snappy compression unless
told otherwise, and the same 2 million rows came to 52.98 MB — 2.1 times the
zstd size.** pyiceberg defaults to zstd. If you try DuckLake and wonder why your
lake doubled, it's the codec, not the format:

```sql
ATTACH 'ducklake:postgres:dbname=lake host=catalog-db' AS lake
       (DATA_PATH 's3://my-bucket/lake/');
CALL lake.set_option('parquet_compression', 'zstd');
```

## Small commits: where the formats diverge

This is the experiment the design argument is actually about.

| After 500 commits of 1,000 rows | DuckLake | DuckLake, inlined | Iceberg | Iceberg, tuned |
|---|---:|---:|---:|---:|
| Files on disk | 502 | 2 | 2,001 | 1,516 |
| — of which metadata | 2 | 2 | 1,501 | 1,016 |
| Metadata bytes | 1.37 MB | 19.37 MB* | 94.69 MB | 8.58 MB |
| Data bytes | 8.55 MB | 0 | 13.17 MB | 13.17 MB |
| Median commit, around commit 10 | 17.0 ms | 97.6 ms | 34.6 ms | 34.2 ms |
| Median commit, commits 251–500 | 18.4 ms | 107.3 ms | 370.8 ms | 365.1 ms |
| Aggregation at 500 commits | 0.035 s | 0.090 s | 0.201 s | 0.073 s |
| Point lookup at 500 commits | 0.008 s | 0.188 s | 0.165 s | 0.043 s |

<small>\* includes the inlined rows themselves.</small>

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 640" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dli-mt dli-md">
  <title id="dli-mt">Files on disk and commit latency after 500 small commits</title>
  <desc id="dli-md">Two bar charts. First, files on disk after 500 commits of 1,000 rows: DuckLake 502, DuckLake with inlining 2, Iceberg with pyiceberg defaults 2,001, Iceberg tuned 1,516. Second, median commit time around commit 10 and over commits 251 to 500: DuckLake 17.0 then 18.4 milliseconds, essentially flat; Iceberg 34.6 then 370.8 milliseconds, a tenfold increase. Iceberg writes three metadata files per commit and its metadata grows with every snapshot; DuckLake records each commit as rows in a database.</desc>
  <text x="200" y="24" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Files on disk, 500 commits</text>
  <line x1="30" y1="250" x2="370" y2="250" stroke="#1c1a17" stroke-width="1.5"/>
  <rect x="45" y="200" width="60" height="50" fill="#1c1a17"/>
  <text x="75" y="192" font-size="11" fill="#1c1a17" text-anchor="middle">502</text>
  <rect x="125" y="248" width="60" height="2" fill="#1c1a17"/>
  <text x="155" y="240" font-size="11" fill="#1c1a17" text-anchor="middle">2</text>
  <rect x="205" y="50" width="60" height="200" fill="#c8472b"/>
  <text x="235" y="42" font-size="11" fill="#a4391f" text-anchor="middle">2,001</text>
  <rect x="285" y="98" width="60" height="152" fill="#e0a596"/>
  <text x="315" y="90" font-size="11" fill="#a4391f" text-anchor="middle">1,516</text>
  <text x="75" y="268" font-size="10" fill="#56514a" text-anchor="middle">DuckLake</text>
  <text x="155" y="268" font-size="10" fill="#56514a" text-anchor="middle">inlined</text>
  <text x="235" y="268" font-size="10" fill="#56514a" text-anchor="middle">Iceberg</text>
  <text x="315" y="268" font-size="10" fill="#56514a" text-anchor="middle">tuned</text>
  <text x="200" y="292" font-size="10" fill="#6b655b" text-anchor="middle">Iceberg: 3 metadata files per commit</text>
  <text x="200" y="336" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Median commit time</text>
  <line x1="30" y1="560" x2="370" y2="560" stroke="#1c1a17" stroke-width="1.5"/>
  <rect x="60" y="551" width="50" height="9" fill="#8b857a"/>
  <rect x="120" y="550" width="50" height="10" fill="#1c1a17"/>
  <text x="90" y="543" font-size="10" fill="#56514a" text-anchor="middle">17.0</text>
  <text x="145" y="542" font-size="10" fill="#1c1a17" text-anchor="middle">18.4</text>
  <rect x="230" y="541" width="50" height="19" fill="#e0a596"/>
  <rect x="290" y="360" width="50" height="200" fill="#c8472b"/>
  <text x="255" y="533" font-size="10" fill="#a4391f" text-anchor="middle">34.6</text>
  <text x="315" y="352" font-size="11" fill="#a4391f" text-anchor="middle">370.8 ms</text>
  <text x="115" y="578" font-size="10" fill="#56514a" text-anchor="middle">DuckLake</text>
  <text x="285" y="578" font-size="10" fill="#56514a" text-anchor="middle">Iceberg</text>
  <text x="200" y="606" font-size="10" fill="#6b655b" text-anchor="middle">left bar: ~commit 10 · right: commits 251–500</text>
  <text x="200" y="626" font-size="10" fill="#6b655b" text-anchor="middle">flat vs 10.7x slower</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 360" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dli-t dli-d">
  <title id="dli-t">Files on disk and commit latency after 500 small commits</title>
  <desc id="dli-d">Two bar charts. Left, files on disk after 500 commits of 1,000 rows: DuckLake 502, DuckLake with inlining 2, Iceberg with pyiceberg defaults 2,001, Iceberg tuned 1,516. Right, median commit time around commit 10 and over commits 251 to 500: DuckLake 17.0 then 18.4 milliseconds, essentially flat; Iceberg 34.6 then 370.8 milliseconds, a tenfold increase. Iceberg writes three metadata files per commit and its metadata grows with every snapshot; DuckLake records each commit as rows in a database.</desc>
  <text x="210" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Files on disk after 500 commits</text>
  <line x1="40" y1="270" x2="380" y2="270" stroke="#1c1a17" stroke-width="1.5"/>
  <rect x="55" y="220" width="60" height="50" fill="#1c1a17"/>
  <text x="85" y="212" font-size="12" fill="#1c1a17" text-anchor="middle">502</text>
  <rect x="135" y="268" width="60" height="2" fill="#1c1a17"/>
  <text x="165" y="260" font-size="12" fill="#1c1a17" text-anchor="middle">2</text>
  <rect x="215" y="70" width="60" height="200" fill="#c8472b"/>
  <text x="245" y="62" font-size="12" fill="#a4391f" text-anchor="middle">2,001</text>
  <rect x="295" y="118" width="60" height="152" fill="#e0a596"/>
  <text x="325" y="110" font-size="12" fill="#a4391f" text-anchor="middle">1,516</text>
  <text x="85" y="288" font-size="11" fill="#56514a" text-anchor="middle">DuckLake</text>
  <text x="165" y="288" font-size="11" fill="#56514a" text-anchor="middle">inlined</text>
  <text x="245" y="288" font-size="11" fill="#56514a" text-anchor="middle">Iceberg</text>
  <text x="325" y="288" font-size="11" fill="#56514a" text-anchor="middle">tuned</text>
  <text x="210" y="312" font-size="11" fill="#6b655b" text-anchor="middle">Iceberg: 3 metadata files per commit</text>
  <line x1="400" y1="40" x2="400" y2="320" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="600" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Median commit time</text>
  <line x1="430" y1="270" x2="770" y2="270" stroke="#1c1a17" stroke-width="1.5"/>
  <rect x="460" y="261" width="50" height="9" fill="#8b857a"/>
  <rect x="520" y="260" width="50" height="10" fill="#1c1a17"/>
  <text x="485" y="252" font-size="11" fill="#56514a" text-anchor="middle">17.0</text>
  <text x="545" y="250" font-size="11" fill="#1c1a17" text-anchor="middle">18.4</text>
  <rect x="640" y="251" width="50" height="19" fill="#e0a596"/>
  <rect x="700" y="70" width="50" height="200" fill="#c8472b"/>
  <text x="665" y="243" font-size="11" fill="#a4391f" text-anchor="middle">34.6</text>
  <text x="725" y="62" font-size="12" fill="#a4391f" text-anchor="middle">370.8 ms</text>
  <text x="515" y="288" font-size="11" fill="#56514a" text-anchor="middle">DuckLake</text>
  <text x="695" y="288" font-size="11" fill="#56514a" text-anchor="middle">Iceberg</text>
  <text x="600" y="312" font-size="11" fill="#6b655b" text-anchor="middle">left bar: around commit 10 · right: commits 251–500</text>
  <text x="400" y="348" font-size="12" fill="#6b655b" text-anchor="middle">same rows, same Parquet: the difference is entirely where each commit is recorded</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">Linear scales. DuckLake's commit time stayed flat over 500 commits; pyiceberg's grew 10.7x.</figcaption>
</figure>

Read the Iceberg column first. **Every commit wrote three metadata files** — a new
metadata.json, a manifest list and a manifest — so 500 commits left 1,501 of them
next to 500 data files. With pyiceberg's defaults, those metadata files added up
to **94.69 MB, 7.2 times the 13.17 MB of actual data**. That's because
metadata.json is rewritten in full on every commit and carries the whole snapshot
history, and pyiceberg keeps every previous version by default. The same growth
is why commit time climbed from 34.6 ms to 370.8 ms: each commit reads and
rewrites a larger file than the one before.

Tuning helped the storage and the reads, not the commit time. Merging manifests
and keeping only ten previous metadata.json versions cut metadata to 8.58 MB and
the aggregation from 0.201 s to 0.073 s. Commit time still reached 365.1 ms,
because snapshot history keeps accumulating *inside* the current metadata.json
until you expire snapshots. **Iceberg's answer to frequent commits is
maintenance — snapshot expiry, manifest rewrites, metadata cleanup — and it isn't
optional.** The Java implementation merges manifests by default, so a
Spark-written table would sit closer to the tuned column than the default one.

The DuckLake column is the design argument working as advertised. **Two metadata
files from start to finish** — the catalog database and its write-ahead log —
because a commit is a few inserted rows, not a set of new files. Commit time was
17.0 ms around commit 10 and 18.4 ms over the last 250. The catalog grew to
1.37 MB, and reads stayed fastest of the four. On object storage, where every
metadata file is a separate request, the gap in file counts would matter more
than it does on this local disk, not less.

DuckLake still wrote 500 data files, one per commit; it doesn't solve the
[small file problem](/essays/small-file-problem-measured/), it just doesn't add a
metadata problem on top. (Its 8.55 MB of data against Iceberg's 13.17 MB for the
same rows is a Parquet-writer difference — DuckDB's writer against pyarrow's on
small files — not a format one.)

**Inlining is not free.** With the inlining limit raised to 1,000 rows, DuckLake
wrote no data files at all — every commit landed in the catalog. But commits took
about 100 ms instead of 17, the catalog grew to 19.37 MB, and reads degraded as
inlined rows piled up: the point lookup took 0.188 s, slower than any other
variant. Inlining is built to absorb many tiny writes and be flushed to Parquet
periodically (`ducklake_flush_inlined_data`), not to be where your table lives.
The shipped limit is 10 rows, which is about right.

## Delete 1%: the copy-on-write tax again

| Delete 20,122 of 2,000,000 rows | DuckLake | Iceberg (pyiceberg) |
|---|---:|---:|
| Time | 0.058 s | 2.005 s |
| Bytes written | 89,450 | 25,347,170 |
| Files after | 1 data + 1 delete file | 2 data files |
| Aggregation afterwards | 0.075 s | 0.041 s |

DuckLake wrote a small delete file recording which rows are gone. pyiceberg
rewrote the entire 25 MB data file — **283 times the bytes** — because pyiceberg
0.12 doesn't do merge-on-read and silently uses copy-on-write, exactly as
[measured in September](/essays/merge-on-read-vs-copy-on-write/). The bill
arrives on the other side: the aggregation afterwards was slower on DuckLake,
which has to apply the delete file at read time. That's the
[merge-on-read trade](/essays/merge-on-read-vs-copy-on-write/) in miniature, and
it's a property of what each writer chose to do, not of the formats.

## What the numbers don't change

**Ecosystem decides most real choices, and Iceberg's is far larger.** Spark,
Flink, Trino, Snowflake, Databricks, BigQuery and Athena read and write Iceberg
natively, and every major
[catalog](/essays/how-to-choose-an-iceberg-catalog/) speaks its REST protocol.
DuckLake's reference implementation is DuckDB; since
[DuckLake 1.0 in April 2026](https://ducklake.select/2026/04/13/ducklake-10/)
there are clients for Spark (from MotherDuck), Trino (community projects),
DataFusion and pandas, and MotherDuck runs a hosted service. That's real
progress, and it's still not the same thing as first-party support in the
warehouse your finance team uses.

**DuckLake needs a database you operate.** Its catalog can be SQLite, PostgreSQL
or DuckDB. A DuckDB or SQLite file is fine for one writer; for several writers,
it's PostgreSQL — which means the lakehouse now has a transactional database at
its centre, with backups, failover and upgrades. Iceberg moves that burden into
the catalog service instead. Neither is free; they're different places to put
the same responsibility.

**They interoperate more than the framing suggests.** Both use Parquet data
files, and DuckLake has had Iceberg interoperability since its 0.3 release, so
moving between them is a metadata exercise, not a data migration.

## The decision rule

```text
DuckDB is the main engine, the platform is small to mid-sized,
and you write often in small batches (streaming, CDC, micro-batches)?
   → DuckLake, with a PostgreSQL catalog if more than one process writes.
     Set parquet_compression to zstd on day one.

Several engines from different vendors read and write the same tables,
or Snowflake / Databricks / BigQuery / Athena are in the picture?
   → Iceberg. The ecosystem outweighs the metadata overhead.

Already on Iceberg and committing frequently?
   → Don't migrate for this. Schedule snapshot expiry, manifest rewrites
     and metadata cleanup first. The tuned column is what that buys.

Choosing because a benchmark said "faster"?
   → Ask which writer, which reader, which storage, and how many commits.
     This one used pyiceberg, DuckDB and a local disk; yours won't.
```

Everything above is one machine and local disk; the object-storage case widens
the metadata gap rather than narrowing it. The full method and every caveat —
including that the small-commit latencies are a single run per variant — are in
the [results file](/benchmarks/results-ducklake-vs-iceberg-2026-12-13.json).
Rerun it against your own versions; that's what it's there for.
