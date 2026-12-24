---
title: "Lakebase vs Lakehouse vs Warehouse: Three Jobs, Not Rivals"
kicker: "Field Notes"
topic: "Architecture"
description: "A lakebase is a transactional Postgres database on lake storage, not a new kind of warehouse. What it's for, what it replaces, and what it doesn't."
date: 2026-12-13 12:00:00 +0530
last_modified_at: 2026-12-24
faq:
  - q: "Is a lakebase worth it if you don't use a lakehouse?"
    a: "Mostly not. Without the lakehouse, Databricks Lakebase is a managed, autoscaling Postgres with branching and scale-to-zero, which is useful but comparable to other serverless Postgres services, including Neon, which runs the same technology. The reason to choose a lakebase over those is the integration: synced tables, changes landing as Delta tables and shared Unity Catalog governance. If nothing on the analytics side will use that, judge it purely as a Postgres service, on price, latency and operations."
  - q: "Should I use Lakebase or Lakehouse//RT for real-time analytics?"
    a: "Lakehouse//RT. Databricks positions Lakebase for transactional work, meaning single-row reads and writes by key, and Lakehouse//RT, a real-time mode of its lakehouse SQL engine, for analytical queries that need sub-second responses or thousands of concurrent users. A dashboard that aggregates belongs on Lakehouse//RT even when it is called real-time; an application reading one customer's record belongs on Lakebase."
  - q: "What is a lakebase?"
    a: "A lakebase is a transactional (OLTP) database — in practice, managed Postgres — whose storage is separated from compute and integrated with a lakehouse platform, so application data and analytical data share governance and can move between them without a hand-built pipeline. Databricks introduced the term with Lakebase, built on technology from Neon, which it acquired in 2025. It is a database for applications, not a warehouse."
  - q: "What is the difference between a lakebase and a lakehouse?"
    a: "The workload. A lakebase serves transactions: an application inserting an order or reading one customer's record by key, in milliseconds, with row-level consistency. A lakehouse serves analytics: scans, joins and aggregations across millions or billions of rows in open columnar formats like Delta and Iceberg. They store data differently because the workloads need different layouts — rows for the first, columns for the second."
  - q: "Does a lakebase replace a data warehouse?"
    a: "No. A lakebase is row-oriented transactional storage; running quarterly revenue reports against it is the same mistake as running them on your application database. It sits next to the warehouse or lakehouse, not in place of it. What it can replace is the pipeline between them: the CDC job that copies application data into the warehouse, and the reverse-ETL job that copies results back."
  - q: "Is Databricks Lakebase just Postgres?"
    a: "At the interface, yes: it is Postgres, and standard Postgres drivers and tools connect to it. What is different is underneath and around it: storage separated from compute with autoscaling, scale-to-zero and instant branching, plus integration with Unity Catalog — synced tables that push lakehouse data into Postgres for apps, and a preview feature that stores Postgres changes as Delta tables. Your application code is portable; the integration is not."
  - q: "Does a lakebase eliminate CDC pipelines?"
    a: "Within one platform, largely. Databricks syncs Unity Catalog tables into Lakebase for application reads, and can land Postgres changes as Delta tables, so the copy jobs you would otherwise build and run are handled by the platform. They have not disappeared — data still moves between row and column layouts — but you no longer operate them. Across platforms, you still need CDC."
  - q: "What is the difference between Databricks Lakebase and Snowflake Postgres?"
    a: "Both are managed Postgres attached to an analytics platform, and both arrived for the same reason: to keep application data inside the platform's governance. Snowflake Postgres became generally available in February 2026, built on technology from Crunchy Data, and uses the open-source pg_lake extension to work with Iceberg. Databricks Lakebase is built on Neon's architecture, with autoscaling, scale-to-zero and branching, and syncs with Unity Catalog. Choose the one attached to the platform you already run."
  - q: "When should I use a lakebase?"
    a: "When you are already committed to Databricks or Snowflake and you are building an application, agent or feature store that needs transactional reads and writes on data the platform also analyses. If your application already runs happily on RDS or Cloud SQL and your CDC pipeline is reliable, a lakebase is a consolidation decision, not a technical necessity."
---

"Lakebase" sounds like the next step after warehouse and lakehouse — a third kind
of analytical store. It isn't. **A lakebase is a transactional database for
applications — managed Postgres — with its storage separated from compute and
wired into a lakehouse platform.** It does the job your application database
does, not the job your warehouse does. What's new is not the database. It's the
claim that you no longer need a pipeline between the two.

So the useful comparison isn't which of the three wins. It's which job each one
does, and what actually changes when the transactional one moves inside the
analytics platform.

## Three jobs, side by side

| | Warehouse | Lakehouse | Lakebase |
|---|---|---|---|
| **Job** | Analytics on managed storage | Analytics on open table formats | Transactions for applications |
| **Workload** | Scan, join, aggregate | Scan, join, aggregate | Insert, update, read one row by key |
| **Storage layout** | Columnar, proprietary | Columnar, open (Delta, Iceberg) | Row-oriented Postgres pages |
| **Typical query** | Revenue by region last quarter | Same, plus ETL and ML | This customer's cart, this order |
| **Latency target** | Seconds | Seconds; less with real-time modes | Single-digit milliseconds |
| **Examples** | Snowflake, BigQuery, Redshift | Databricks, Iceberg on any engine | Databricks Lakebase, Snowflake Postgres |
| **Fails by** | Being used as an app database | Being used as an app database | Being used as a warehouse |

The first two columns are the comparison this site has covered
[before](/essays/data-warehouse-vs-data-lake-vs-lakehouse/): they do the same job
with different storage models. The third column does a different job entirely —
the one on the left of the [OLTP vs OLAP](/essays/oltp-vs-olap/) divide. Its
storage is row-oriented because writing and reading single records fast needs
all of a record's columns together, and that's exactly the layout analytics
doesn't want.

## What a lakebase actually is

Databricks introduced the term with
[Lakebase](https://docs.databricks.com/aws/oltp), built on technology from Neon,
which it acquired in 2025. Strip the branding and it's Postgres: standard
drivers, standard SQL, standard extensions. Two things make it more than a
hosted Postgres.

**The storage architecture.** Compute is separated from storage, so the database
can autoscale, scale to zero when idle, and create instant copy-on-write branches
of a whole database for development and testing — capabilities from Neon's
design rather than from Postgres itself.

**The integration.** It's governed by Unity Catalog alongside lakehouse tables.
*Synced tables* push Unity Catalog tables into Postgres so an application can
read lakehouse results at low latency. Postgres changes can be stored as Delta
tables for downstream pipelines, currently in public preview. And Databricks'
newest pitch, which it calls LTAP, has its real-time analytics engine read
Lakebase storage directly.

Snowflake arrived at the same idea from the other side.
[Snowflake Postgres](https://docs.snowflake.com/release-notes/2026/other/2026-02-24-snowflake-postgres-ga)
became generally available in February 2026, built on technology from Crunchy
Data, and uses the open-source `pg_lake` extension to read and write Iceberg.
Two of the three largest analytics platforms now ship a transactional Postgres.
That's the trend Google Trends is picking up, and it's worth understanding why.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 600" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="lb-mt lb-md">
  <title id="lb-mt">What a lakebase changes: the pipeline, not the workloads</title>
  <desc id="lb-md">Before: an application database and an analytics platform are separate systems, connected by a CDC pipeline copying application data into the warehouse and a reverse-ETL job copying results back, each with its own governance. After: the transactional database is inside the analytics platform. The lakebase still serves row-level transactions and the lakehouse still serves analytics, but synced tables and change feeds replace the hand-built pipelines, under one governance layer. The workloads stay separate; the plumbing between them moves into the platform.</desc>
  <text x="200" y="24" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Before: two systems, two pipelines</text>
  <rect x="20" y="40" width="150" height="60" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="95" y="66" font-size="11" fill="#1c1a17" text-anchor="middle">app database</text>
  <text x="95" y="84" font-size="10" fill="#56514a" text-anchor="middle">rows · OLTP</text>
  <rect x="230" y="40" width="150" height="60" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="305" y="66" font-size="11" fill="#1c1a17" text-anchor="middle">warehouse</text>
  <text x="305" y="84" font-size="10" fill="#56514a" text-anchor="middle">columns · OLAP</text>
  <line x1="170" y1="58" x2="230" y2="58" stroke="#c8472b" stroke-width="2"/>
  <line x1="230" y1="84" x2="170" y2="84" stroke="#c8472b" stroke-width="2"/>
  <text x="200" y="128" font-size="10" fill="#a4391f" text-anchor="middle">CDC out · reverse ETL back</text>
  <text x="200" y="146" font-size="10" fill="#a4391f" text-anchor="middle">you build and run both</text>
  <line x1="20" y1="180" x2="380" y2="180" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="200" y="214" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">After: one platform</text>
  <rect x="10" y="228" width="380" height="250" rx="8" fill="none" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="250" font-size="10" fill="#6b655b" text-anchor="middle">one governance layer</text>
  <rect x="30" y="266" width="150" height="70" rx="6" fill="#c8472b"/>
  <text x="105" y="294" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">lakebase</text>
  <text x="105" y="314" font-size="10" fill="#f6f3ec" text-anchor="middle">Postgres · rows</text>
  <rect x="220" y="266" width="150" height="70" rx="6" fill="#1c1a17"/>
  <text x="295" y="294" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">lakehouse</text>
  <text x="295" y="314" font-size="10" fill="#f6f3ec" text-anchor="middle">Delta / Iceberg</text>
  <line x1="180" y1="288" x2="220" y2="288" stroke="#a4391f" stroke-width="2"/>
  <line x1="220" y1="316" x2="180" y2="316" stroke="#a4391f" stroke-width="2"/>
  <text x="200" y="368" font-size="10" fill="#a4391f" text-anchor="middle">synced tables · change feeds</text>
  <text x="200" y="386" font-size="10" fill="#a4391f" text-anchor="middle">the platform runs the plumbing</text>
  <rect x="30" y="406" width="340" height="44" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5"/>
  <text x="200" y="426" font-size="10" fill="#56514a" text-anchor="middle">object storage underneath both</text>
  <text x="200" y="442" font-size="10" fill="#6b655b" text-anchor="middle">compute separated from storage</text>
  <text x="200" y="524" font-size="10" fill="#6b655b" text-anchor="middle">the workloads stay separate:</text>
  <text x="200" y="542" font-size="10" fill="#6b655b" text-anchor="middle">rows for apps, columns for analytics</text>
  <text x="200" y="566" font-size="10" fill="#6b655b" text-anchor="middle">what moves is who operates the copy</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 350" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="lb-t lb-d">
  <title id="lb-t">What a lakebase changes: the pipeline, not the workloads</title>
  <desc id="lb-d">Before: an application database and an analytics platform are separate systems, connected by a CDC pipeline copying application data into the warehouse and a reverse-ETL job copying results back, each with its own governance. After: the transactional database is inside the analytics platform. The lakebase still serves row-level transactions and the lakehouse still serves analytics, but synced tables and change feeds replace the hand-built pipelines, under one governance layer. The workloads stay separate; the plumbing between them moves into the platform.</desc>
  <text x="190" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Before: two systems, two pipelines</text>
  <rect x="30" y="56" width="130" height="70" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="95" y="86" font-size="12" fill="#1c1a17" text-anchor="middle">app database</text>
  <text x="95" y="106" font-size="11" fill="#56514a" text-anchor="middle">rows · OLTP</text>
  <rect x="220" y="56" width="130" height="70" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="285" y="86" font-size="12" fill="#1c1a17" text-anchor="middle">warehouse</text>
  <text x="285" y="106" font-size="11" fill="#56514a" text-anchor="middle">columns · OLAP</text>
  <line x1="160" y1="78" x2="220" y2="78" stroke="#c8472b" stroke-width="2"/>
  <line x1="220" y1="106" x2="160" y2="106" stroke="#c8472b" stroke-width="2"/>
  <text x="190" y="160" font-size="11" fill="#a4391f" text-anchor="middle">CDC out · reverse ETL back</text>
  <text x="190" y="180" font-size="11" fill="#a4391f" text-anchor="middle">two governance models</text>
  <text x="190" y="200" font-size="11" fill="#a4391f" text-anchor="middle">you build and run both pipelines</text>
  <line x1="400" y1="40" x2="400" y2="300" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="610" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">After: one platform</text>
  <rect x="430" y="40" width="360" height="250" rx="8" fill="none" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="610" y="62" font-size="11" fill="#6b655b" text-anchor="middle">one governance layer</text>
  <rect x="450" y="78" width="140" height="74" rx="6" fill="#c8472b"/>
  <text x="520" y="108" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">lakebase</text>
  <text x="520" y="130" font-size="11" fill="#f6f3ec" text-anchor="middle">Postgres · rows</text>
  <rect x="630" y="78" width="140" height="74" rx="6" fill="#1c1a17"/>
  <text x="700" y="108" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">lakehouse</text>
  <text x="700" y="130" font-size="11" fill="#f6f3ec" text-anchor="middle">Delta / Iceberg</text>
  <line x1="590" y1="100" x2="630" y2="100" stroke="#a4391f" stroke-width="2"/>
  <line x1="630" y1="130" x2="590" y2="130" stroke="#a4391f" stroke-width="2"/>
  <text x="610" y="180" font-size="11" fill="#a4391f" text-anchor="middle">synced tables · change feeds</text>
  <text x="610" y="198" font-size="11" fill="#a4391f" text-anchor="middle">the platform runs the plumbing</text>
  <rect x="450" y="222" width="320" height="50" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5"/>
  <text x="610" y="244" font-size="11" fill="#56514a" text-anchor="middle">object storage underneath both</text>
  <text x="610" y="262" font-size="10" fill="#6b655b" text-anchor="middle">compute separated from storage</text>
  <text x="400" y="332" font-size="12" fill="#6b655b" text-anchor="middle">the workloads stay separate; what moves inside the platform is the copy between them</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">A lakebase doesn't merge transactions and analytics into one engine. It moves the pipeline between them into the platform.</figcaption>
</figure>

## What actually changes

Every application-plus-analytics estate has the same plumbing problem. Orders are
written to an application database; analysts need them in the warehouse, so a
[change data capture](/essays/what-is-change-data-capture/) pipeline copies
them across. Then someone wants a model's output back in the application, so a
[reverse ETL](/essays/what-is-reverse-etl/) job copies it the other way. Two
pipelines, two governance models, two places where a schema change at 2 a.m.
quietly breaks something.

A lakebase doesn't make that data movement disappear — rows and columns are still
different layouts, and something still converts between them. **What changes is
who operates it.** Synced tables are reverse ETL that the platform runs for you.
Postgres changes landing as Delta is CDC that the platform runs for you. And the
access rules for both sides live in one catalog instead of two.

That's a real improvement, and it's an operational one, not a technical
breakthrough. The honest question is whether those two pipelines are a problem
for you. If your CDC runs reliably and your application database is well
operated, consolidating them is a cost and governance decision. If they break
weekly and nobody owns them, it's a much easier call.

## What it doesn't change

**It isn't a warehouse.** A lakebase is row-oriented Postgres. Pointing a BI tool
at it for a two-year revenue trend is the same mistake as pointing it at your
production application database, and it fails the same way. Databricks makes the
same point in its own
[guidance on choosing between them](https://databricks.com/blog/rows-and-columns-one-lake-choosing-between-lakebase-postgres-and-lakehouse):
"serving data fast" means a point lookup for an app and an aggregation for a
dashboard, and only the first belongs in Postgres.

**The headline benchmarks are the vendor's.** Databricks reports its real-time
engine running TPC-H queries on Lakebase data more than 18 times faster than
Postgres, and a lower total cost than an equivalent pipeline. That's plausible —
a columnar engine beating a row store at analytics is the expected result — and
it's unverified by anyone independent. Treat it as a claim about architecture,
not a measurement of your workload.

**The lock-in moves, it doesn't vanish.** Your application talks standard
Postgres, so the code is portable. The synced tables, change feeds and shared
governance are what you're buying, and they're exactly what doesn't come with
you to plain Postgres somewhere else. That's a reasonable trade — the same one
as choosing a [catalog](/essays/how-to-choose-an-iceberg-catalog/) — but make it
knowingly.

## The decision rule

```text
Analytics: scans, joins, aggregations over many rows?
   → Warehouse or lakehouse. Never the lakebase.

Application: inserts, updates, single-row reads by key, in milliseconds?
   → A transactional database. Which one is the next question.

Already committed to Databricks or Snowflake, and the app's data
must also be analysed or enriched by the platform?
   → Its lakebase (Lakebase, Snowflake Postgres). You're buying
     the pipelines and the shared governance, not a faster Postgres.

App runs well on RDS / Cloud SQL / your own Postgres, CDC is reliable?
   → Keep it. Consolidation is optional, not overdue.

Building an AI agent that needs state, memory or a feature store?
   → Transactional database again. This is the use case these
     products are aimed at, and a reasonable one.
```

The one-line version: **warehouses and lakehouses compete with each other;
a lakebase competes with your application database.** Choose it the way you'd
choose any operational database — on reliability, latency and who operates it —
and treat the integration with your analytics platform as the reason to prefer
it, not the reason it exists.
