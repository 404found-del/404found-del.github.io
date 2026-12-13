#!/usr/bin/env python3
"""
DuckLake vs Apache Iceberg, measured.

The structural difference between the two formats is where metadata lives.
Iceberg writes it as files next to the data: every commit writes a new
metadata.json, a new manifest list and at least one manifest. DuckLake keeps it
as rows in a SQL database, and by default it can store small inserts in that
database too ("data inlining") instead of writing a Parquet file at all.

Almost everything published comparing the two is by DuckDB Labs or MotherDuck.
This script measures the parts that follow from the structure, on one machine,
with the same data and the same read engine for both:

  A. bulk load    -- one 2,000,000-row commit; storage, files, read latency
  B. small commits -- 500 commits of 1,000 rows, the streaming/CDC pattern;
                      files, metadata bytes, commit latency and read latency
                      as the commit count grows
  C. delete 1%     -- bytes rewritten and files written by a small DELETE

DuckLake is measured twice in B: as shipped (inlining limit 10 rows, so
1,000-row commits still become Parquet files) and with the inlining limit raised
to 1,000 rows, so every commit lands in the catalog database. That separates the
effect of "metadata in a database" from the effect of "small data in a database".

WRITERS DIFFER, AND THAT IS STATED RATHER THAN HIDDEN. Iceberg is written by
pyiceberg (the Python reference implementation, SQLite catalog, local
filesystem). DuckLake is written by DuckDB's ducklake extension. Commit latency
therefore compares two implementations, not two formats. File counts and bytes
are much closer to properties of the formats, though pyiceberg's choices matter
too: it does not merge manifests by default, where the Java implementation
does. Reads use DuckDB for both (iceberg_scan and the ducklake extension), so
read latency compares formats through one engine.

Requires: duckdb, the ducklake / iceberg / avro DuckDB extensions,
          pyiceberg[sql-sqlite,pyarrow], pyarrow, numpy
Run:      python3 ducklake-vs-iceberg-benchmark.py [--exp A,B,C] [--commits 500]
Local disk only. No credentials. Writes results-ducklake-vs-iceberg-<date>.json.
"""

import argparse
import datetime
import json
import os
import shutil
import statistics
import sys
import tempfile
import time

import duckdb
import numpy as np
import pyarrow as pa
import pyiceberg
from pyiceberg.catalog.sql import SqlCatalog

SEED = 20261213


# --------------------------------------------------------------------------- data
def make_table(n, offset=0, seed=SEED):
    """Eleven columns, same shape as the other benchmarks on this site."""
    r = np.random.default_rng(seed + offset)
    countries = np.array(["US", "GB", "IN", "DE", "BR", "JP", "AU", "CA"])
    statuses = np.array(["new", "paid", "shipped", "returned", "cancelled"])
    ids = np.arange(offset, offset + n, dtype=np.int64)
    return pa.table({
        "order_id": ids,
        "customer_id": r.integers(0, 250_000, n, dtype=np.int64),
        "product_id": r.integers(0, 5_000, n, dtype=np.int64),
        "country": countries[ids % len(countries)],
        "status": statuses[r.integers(0, len(statuses), n)],
        "quantity": r.integers(1, 12, n, dtype=np.int32),
        "unit_price": np.round(r.uniform(1, 500, n), 2),
        "discount": np.round(r.uniform(0, 0.4, n), 3),
        "ts": (1_750_000_000 + ids).astype(np.int64),
        "channel": np.where(ids % 3 == 0, "store", "web"),
        "note": np.char.add("order note ", ids.astype(str)),
    })


# --------------------------------------------------------------------- plumbing
def duck():
    """DuckDB connection with the three extensions loaded.

    Extensions are loaded from locally installed packages because the build
    machine has no route to extensions.duckdb.org. allow_unsigned_extensions
    stays false, so DuckDB still verifies each binary's signature on LOAD.
    """
    import glob
    for k in ("http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY"):
        os.environ.pop(k, None)
    c = duckdb.connect()
    c.execute("SET autoinstall_known_extensions=false")
    for mod in ("duckdb_extension_avro", "duckdb_extension_ducklake",
                "duckdb_extension_iceberg"):
        try:
            m = __import__(mod)
            path = glob.glob(os.path.join(os.path.dirname(m.__file__),
                                          "extensions", "*", "*.duckdb_extension"))[0]
            c.execute(f"LOAD '{path}'")
        except ImportError:
            c.execute(f"LOAD {mod.replace('duckdb_extension_', '')}")
    assert c.execute("SELECT current_setting('allow_unsigned_extensions')").fetchone()[0] is False
    return c


def tree(root):
    """(files, bytes) under a directory, split by kind."""
    out = {"data_files": 0, "data_bytes": 0, "meta_files": 0, "meta_bytes": 0}
    for r, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(r, f)
            kind = "data" if f.endswith(".parquet") and "metadata" not in r else "meta"
            out[f"{kind}_files"] += 1
            out[f"{kind}_bytes"] += os.path.getsize(p)
    return out


def timed(fn, trials=5):
    fn()  # warm-up, discarded
    xs = []
    for _ in range(trials):
        t0 = time.perf_counter()
        fn()
        xs.append(time.perf_counter() - t0)
    return round(statistics.median(xs), 4)


Q_AGG = ("SELECT country, count(*) AS n, sum(quantity * unit_price) AS rev, "
         "avg(discount) AS d FROM {t} GROUP BY country")
Q_POINT = "SELECT * FROM {t} WHERE order_id = {k}"


class Lake:
    """DuckLake table behind a fresh DuckDB connection."""
    def __init__(self, root, inline_limit=None, codec="zstd"):
        self.root = root
        os.makedirs(root, exist_ok=True)
        self.c = duck()
        self.c.execute(f"ATTACH 'ducklake:{root}/meta.ducklake' AS lake "
                       f"(DATA_PATH '{root}/data/')")
        if codec:
            # pyiceberg writes zstd by default; DuckDB's default is snappy. Match
            # the codec so storage differences are about the format, not a default.
            self.c.execute(f"CALL lake.set_option('parquet_compression', '{codec}')")
        if inline_limit is not None:
            # Shipped default is 10 rows: inserts of <=10 rows are stored in the
            # catalog database, larger ones become Parquet files.
            self.c.execute(f"CALL lake.set_option('data_inlining_row_limit', {inline_limit})")
        self.ref = "lake.main.orders"

    def create(self, schema_tbl):
        self.c.register("src", schema_tbl.slice(0, 0))
        self.c.execute(f"CREATE TABLE {self.ref} AS SELECT * FROM src")

    def append(self, tbl):
        self.c.register("src", tbl)
        self.c.execute(f"INSERT INTO {self.ref} SELECT * FROM src")

    def delete(self, where):
        self.c.execute(f"DELETE FROM {self.ref} WHERE {where}")

    def q(self, sql):
        return self.c.execute(sql.format(t=self.ref)).fetchall()

    def disk(self):
        d = tree(os.path.join(self.root, "data"))
        cat = sum(os.path.getsize(os.path.join(self.root, f))
                  for f in os.listdir(self.root) if f.startswith("meta.ducklake"))
        d["meta_files"] = len([f for f in os.listdir(self.root) if f.startswith("meta.ducklake")])
        d["meta_bytes"] = cat
        return d


TUNED = {
    # Not pyiceberg's defaults, but what an operator would set for a streaming table:
    # merge manifests instead of adding one per commit, and keep only the last 10
    # metadata.json versions instead of every one.
    "commit.manifest-merge.enabled": "true",
    "write.metadata.delete-after-commit.enabled": "true",
    "write.metadata.previous-versions-max": "10",
}


class Berg:
    """Iceberg table written by pyiceberg, read by DuckDB iceberg_scan."""
    def __init__(self, root, props=None):
        self.props = props or {}
        self.root = root
        os.makedirs(root, exist_ok=True)
        self.cat = SqlCatalog("bench", uri=f"sqlite:///{root}/catalog.db",
                              warehouse=f"file://{root}/warehouse")
        self.cat.create_namespace("bench")
        self.c = duck()

    def create(self, schema_tbl):
        self.t = self.cat.create_table("bench.orders", schema=schema_tbl.schema,
                                       properties=self.props)

    def append(self, tbl):
        self.t.append(tbl)

    def delete(self, where):
        self.t.delete(delete_filter=where)

    def q(self, sql):
        self.t = self.cat.load_table("bench.orders")
        ref = f"iceberg_scan('{self.t.metadata_location.replace('file://', '')}')"
        return self.c.execute(sql.format(t=ref)).fetchall()

    def disk(self):
        return tree(os.path.join(self.root, "warehouse"))


# ------------------------------------------------------------------ experiments
def exp_a(work, rows):
    tbl = make_table(rows)
    out = {}
    for name, mk in (("ducklake", lambda r: Lake(r)),
                     ("ducklake_default_codec", lambda r: Lake(r, codec=None)),
                     ("iceberg", lambda r: Berg(r))):
        root = os.path.join(work, "A-" + name)
        x = mk(root)
        x.create(tbl)
        t0 = time.perf_counter()
        x.append(tbl)
        w = time.perf_counter() - t0
        assert x.q("SELECT count(*) FROM {t}")[0][0] == rows
        res = dict(write_s=round(w, 3), **x.disk())
        res["agg_s"] = timed(lambda: x.q(Q_AGG))
        res["point_s"] = timed(lambda: x.q(Q_POINT.replace("{k}", str(rows // 2))))
        out[name] = res
        print(f"  A {name:9} {res}")
    return out


def exp_b(work, commits, batch, checkpoints, only=None):
    out = {}
    variants = (("ducklake_default", lambda r: Lake(r)),
                ("ducklake_inline_1000", lambda r: Lake(r, inline_limit=1000)),
                ("iceberg", lambda r: Berg(r)),
                ("iceberg_tuned", lambda r: Berg(r, TUNED)))
    for name, mk in variants:
        if only and name not in only:
            continue
        root = os.path.join(work, "B-" + name)
        x = mk(root)
        x.create(make_table(1))
        lat, series = [], []
        for i in range(commits):
            t = make_table(batch, offset=i * batch)
            t0 = time.perf_counter()
            x.append(t)
            lat.append(time.perf_counter() - t0)
            n = i + 1
            if n in checkpoints:
                assert x.q("SELECT count(*) FROM {t}")[0][0] == n * batch
                prev = checkpoints[checkpoints.index(n) - 1] if checkpoints.index(n) else 0
                row = dict(commits=n,
                           commit_ms_median_recent=round(1000 * statistics.median(lat[prev:n]), 1),
                           **x.disk(),
                           agg_s=timed(lambda: x.q(Q_AGG), trials=3),
                           point_s=timed(lambda: x.q(Q_POINT.replace("{k}", str(n * batch // 2))), trials=3))
                series.append(row)
                print(f"  B {name:21} {row}")
        out[name] = series
    return out


def exp_c(work, rows):
    tbl = make_table(rows)
    out = {}
    for name, mk in (("ducklake", lambda r: Lake(r)), ("iceberg", lambda r: Berg(r))):
        root = os.path.join(work, "C-" + name)
        x = mk(root)
        x.create(tbl)
        x.append(tbl)
        before = x.disk()
        t0 = time.perf_counter()
        # customer_id is uniform over [0, 250000), so this matches ~1% of rows,
        # scattered across every data file rather than clustered in one.
        # Same predicate text for both: pyiceberg parses it as a filter expression.
        x.delete("customer_id < 2500")
        w = time.perf_counter() - t0
        after = x.disk()
        remaining = x.q("SELECT count(*) FROM {t}")[0][0]
        res = dict(delete_s=round(w, 3), rows_remaining=remaining,
                   data_files_before=before["data_files"], data_files_after=after["data_files"],
                   data_bytes_before=before["data_bytes"], data_bytes_after=after["data_bytes"],
                   bytes_written=after["data_bytes"] + after["meta_bytes"]
                                 - before["data_bytes"] - before["meta_bytes"],
                   agg_after_s=timed(lambda: x.q(Q_AGG)))
        out[name] = res
        print(f"  C {name:9} {res}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", default="A,B,C")
    ap.add_argument("--only", help="comma-separated B variants to run")
    ap.add_argument("--rows", type=int, default=2_000_000)
    ap.add_argument("--commits", type=int, default=500)
    ap.add_argument("--batch", type=int, default=1_000)
    ap.add_argument("--workdir")
    ap.add_argument("--out")
    args = ap.parse_args()
    work = args.workdir or tempfile.mkdtemp(prefix="dl-vs-ice-")
    exps = set(args.exp.split(","))
    res = {}
    if "A" in exps:
        res["A_bulk_load"] = exp_a(work, args.rows)
    if "B" in exps:
        cps = [c for c in (1, 10, 50, 100, 250, 500, 1000) if c <= args.commits]
        res["B_small_commits"] = exp_b(work, args.commits, args.batch, cps,
                                      args.only.split(",") if args.only else None)
    if "C" in exps:
        res["C_delete_1pct"] = exp_c(work, args.rows)

    c = duck()
    meta = dict(
        generated=datetime.date.today().isoformat(),
        rows=args.rows, commits=args.commits, batch=args.batch,
        duckdb=duckdb.__version__,
        ducklake_ext=c.execute("SELECT extension_version FROM duckdb_extensions() "
                               "WHERE extension_name='ducklake'").fetchone()[0],
        iceberg_ext=c.execute("SELECT extension_version FROM duckdb_extensions() "
                              "WHERE extension_name='iceberg'").fetchone()[0],
        pyiceberg=pyiceberg.__version__, pyarrow=pa.__version__,
        python=sys.version.split()[0],
        caveats=[
            "Writers differ: pyiceberg (Python) for Iceberg, DuckDB's ducklake "
            "extension for DuckLake. Commit latency compares implementations, "
            "not formats. File counts and bytes are closer to format properties.",
            "pyiceberg does not merge manifests by default; the Java Iceberg "
            "implementation does. A Spark-written table would carry fewer manifests.",
            "Reads use DuckDB for both formats, so read latency is one engine "
            "reading two layouts.",
            "Local disk, warm page cache. On object storage every metadata file "
            "is a request, which widens any gap driven by metadata file counts.",
            "No snapshot expiry or compaction was run on either side.",
            "iceberg_tuned enables manifest merging and keeps only 10 previous "
            "metadata.json versions. Snapshot history still accumulates inside the "
            "current metadata.json, so its size and commit latency still grow "
            "until snapshots are expired.",
            "DuckLake's shipped data-inlining limit is 10 rows, so 1,000-row commits "
            "write Parquet files by default. ducklake_inline_1000 raises the limit so "
            "every commit is stored in the catalog database; inlined data is meant "
            "to be flushed to Parquet periodically, which was not done here.",
            "Experiment B is a single run per variant. Byte and file counts are "
            "deterministic; latencies are one run, and iceberg vs iceberg_tuned "
            "commit latency (370.8 vs 365.1 ms at 500 commits) is the only replication.",
        ],
        ducklake_format_version="1.0",
    )
    path = args.out or os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    f"results-ducklake-vs-iceberg-{meta['generated']}.json")
    existing = json.load(open(path)) if os.path.exists(path) else {}
    for k, v in res.items():   # merge per experiment and per variant, so reruns add
        existing.setdefault("results", {}).setdefault(k, {}).update(v)
    existing["config"] = meta
    with open(path, "w") as fh:
        json.dump(existing, fh, indent=1)
    print("wrote", path)
    if not args.workdir:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
