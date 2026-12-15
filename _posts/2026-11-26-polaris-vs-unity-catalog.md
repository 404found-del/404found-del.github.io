---
title: "Polaris vs Unity Catalog: Which Is Actually More Open?"
kicker: "Field Notes"
topic: "Architecture"
description: "Both speak Iceberg REST. Polaris is open all the way down and deliberately thin; Unity is open at the wire and deep behind it. How to choose in late 2026."
date: 2026-11-26 07:00:00 +0530
last_modified_at: 2026-11-26
faq:
  - q: "What is the difference between Apache Polaris and Unity Catalog?"
    a: "Polaris is a vendor-neutral Iceberg catalog: it implements the Iceberg REST specification, vends scoped storage credentials, and applies role-based privileges at catalog, namespace, table and view level. Unity Catalog is a governance layer for data and AI assets: Delta and Iceberg tables as first-class citizens, plus volumes, functions, models and metric views, with lineage and attribute-based access control in the managed Databricks product. Polaris governs Iceberg tables thinly and neutrally; Unity governs a whole estate deeply, with Databricks gravity."
  - q: "Which is more open, Polaris or Unity Catalog?"
    a: "It depends which layer you mean. At the wire they are equal: both expose the Iceberg REST Catalog API, so any spec-faithful engine can talk to either. At the project level Polaris is more open: it is an Apache top-level project since February 2026 with multi-vendor governance, and the code you self-host is the same code everyone runs. Unity Catalog's core is Apache 2.0 under the LF AI & Data Foundation, but the open-source release trails the managed Databricks service, and attribute-based access control, cross-engine row and column enforcement, and automated lineage live in the managed product."
  - q: "Can Apache Polaris manage Delta Lake tables?"
    a: "Only as a registry. Polaris has generic tables, still in beta, that record a non-Iceberg table's name, format and location so it can be discovered alongside Iceberg tables in the same namespace. It does not coordinate Delta commits. Unity Catalog does: open-source Unity Catalog 0.5 added catalog-managed Delta commits, where the catalog validates each commit before it lands. If a meaningful share of your estate is Delta, that difference decides the question."
  - q: "Is Snowflake Open Catalog still available?"
    a: "Only to existing customers. Snowflake Open Catalog, the managed Polaris service, no longer accepts new customers; Snowflake directs them to Horizon Catalog, which integrates Apache Polaris and exposes an Iceberg REST endpoint that external engines can read and write. If you are comparing Unity Catalog against Snowflake's managed Polaris as a new buyer, the real comparison in late 2026 is Unity Catalog against Horizon Catalog."
  - q: "How much do Polaris and Unity Catalog cost?"
    a: "Both open-source servers are free to run; you pay for the database behind them and the people who operate them. Managed Polaris is priced by whoever runs it, Snowflake through Horizon Catalog or Dremio through Dremio Catalog. Unity Catalog comes with Databricks, but one capability carries its own meter: when an external engine reads a table with row filters or column masks, Databricks enforces them on serverless compute and bills that compute."
  - q: "Can I use Polaris and Unity Catalog together?"
    a: "Yes, and estates running both Databricks and Snowflake often do. Each exposes Iceberg REST, so an engine on one side can read tables governed by the other. The rule that keeps it sane is one authoritative catalog per table: decide which catalog owns writes for each table and treat the other as a reader. Two catalogs both believing they own the current pointer is how a lakehouse silently diverges."
  - q: "Should I choose Polaris or Unity Catalog?"
    a: "Choose Unity Catalog if Databricks is your primary platform, if much of your estate is Delta, or if you need row and column policies enforced even when other engines read the data. Choose Polaris if Iceberg is your format, several engines from different vendors write to the same tables, and you want the catalog to be the one component no vendor controls. If you are not sure, that usually means no single engine dominates, which points to Polaris."
---

These two get compared as if they were rivals for the same job, and since both
now expose the [Iceberg REST Catalog API](https://iceberg.apache.org/spec/) the
confusion is understandable. They are not the same kind of thing. **Polaris is an
Iceberg catalog that is open all the way down and deliberately thin. Unity
Catalog is a governance layer for a whole data-and-AI estate that is open at the
wire and deep behind it** — and most of that depth lives in the managed
Databricks product, not the open-source server.

So the question in the search box, *which is more open*, has two honest answers
depending on which layer you mean. Get that distinction right and the choice
mostly makes itself. This is one spoke of the
[Iceberg catalog decision](/essays/how-to-choose-an-iceberg-catalog/); the
neighbouring spokes are [Polaris vs Nessie](/essays/apache-polaris-vs-nessie/)
and [Unity Catalog vs Glue](/essays/unity-catalog-vs-glue-catalog/).

## Polaris vs Unity Catalog, side by side

| | Apache Polaris | Unity Catalog |
|---|---|---|
| **Steward** | Apache top-level project since Feb 2026 | Databricks; open-source core under LF AI & Data |
| **Open-source release, Nov 2026** | 1.9.0 | 0.7.0 |
| **Native table formats** | Iceberg | Delta and Iceberg, both first-class |
| **Delta tables** | Generic tables (beta): registered, not coordinated | Catalog-managed commits since OSS 0.5 |
| **Non-table assets** | Iceberg views | Volumes, functions, ML models, metric views |
| **Access control** | RBAC on catalog, namespace, table, view; optional OPA | Grants; ABAC with row filters and column masks (managed) |
| **Row/column rules for outside engines** | Not enforced by the catalog | Enforced server-side for Spark (managed, billed) |
| **Credential vending** | Yes, with STS session tags for audit | Yes |
| **Federates to** | Iceberg REST, Hive, Hadoop, BigQuery metastore | Glue, Hive Metastore, others |
| **Managed option** | Snowflake Horizon Catalog; Dremio Catalog | Databricks |
| **Gravity** | None, by design | Databricks |
| **Fails by** | Being too thin for your governance needs | Its depth staying in the managed product |

## "Open" means three different things

The word is doing too much work in this comparison, so separate it.

**Open at the wire.** Here they are equal. Both implement the Iceberg REST spec
with credential vending, so Spark, Flink, Trino, DuckDB and anything else
spec-faithful can read and write through either. Unity Catalog's
[0.7.0 release](https://github.com/unitycatalog/unitycatalog/releases/tag/v0.7.0)
in October closed the last gap on the open-source side: any Iceberg REST client
can now create, write, rename and drop Iceberg tables in a self-hosted Unity
server, not just read them.

**Open in governance of the project.** Here Polaris is ahead, and not narrowly.
It [graduated to an Apache top-level project](https://polaris.apache.org/blog/2026/02/19/apache-polaris-graduates-to-top-level-project/)
in February 2026, with contributors from several vendors and a monthly release
train. Unity Catalog is Apache 2.0 code, but it sits with the LF AI & Data
Foundation as a sandbox project, and its direction is set by the company whose
managed product depends on it.

**Open in features.** Here the gap is widest, and it is the one that matters
most when you are actually choosing. With Polaris, the server you self-host *is*
the product; there is no premium edition with the good parts. With Unity
Catalog, the open-source server trails the managed service, and the capabilities
people usually cite when they choose Unity — attribute-based access control,
automated lineage, cross-engine row and column enforcement, automated table
maintenance — are features of Databricks. Treat "Unity Catalog is open source" as
a statement about lock-in risk, which is real and valuable. Don't treat it as a
statement about which features you get without the platform.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 560" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="pvu-mt pvu-md">
  <title id="pvu-mt">Where openness stops in Polaris and in Unity Catalog</title>
  <desc id="pvu-md">Four layers compared for Apache Polaris and Unity Catalog. Project governance: Polaris is an Apache top-level project; Unity Catalog is steered by Databricks with an open-source core. Wire protocol: both speak the Iceberg REST API. Row and column rules: Polaris leaves them to the engine; Unity enforces them for outside engines only in the managed product. What a managed service adds: for Polaris, operations only; for Unity, lineage, attribute-based access control and maintenance. Polaris is open all the way down and thin; Unity is open at the wire and deep behind it.</desc>
  <text x="105" y="26" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Polaris</text>
  <text x="295" y="26" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Unity Catalog</text>
  <text x="200" y="56" font-size="10" fill="#6b655b" text-anchor="middle">WHO GOVERNS THE PROJECT</text>
  <rect x="14" y="66" width="182" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="105" y="89" font-size="11" fill="#1c1a17" text-anchor="middle">Apache TLP</text>
  <text x="105" y="107" font-size="10" fill="#56514a" text-anchor="middle">multi-vendor, Feb 2026</text>
  <rect x="204" y="66" width="182" height="54" rx="6" fill="#c8472b"/>
  <text x="295" y="89" font-size="11" fill="#f6f3ec" text-anchor="middle">Databricks-steered</text>
  <text x="295" y="107" font-size="10" fill="#f6f3ec" text-anchor="middle">Apache 2.0 core, LF sandbox</text>
  <text x="200" y="152" font-size="10" fill="#6b655b" text-anchor="middle">WHAT THE WIRE SPEAKS</text>
  <rect x="14" y="162" width="182" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="105" y="185" font-size="11" fill="#1c1a17" text-anchor="middle">Iceberg REST</text>
  <text x="105" y="203" font-size="10" fill="#56514a" text-anchor="middle">+ credential vending</text>
  <rect x="204" y="162" width="182" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="295" y="185" font-size="11" fill="#1c1a17" text-anchor="middle">Iceberg REST</text>
  <text x="295" y="203" font-size="10" fill="#56514a" text-anchor="middle">+ UC Delta API</text>
  <text x="200" y="248" font-size="10" fill="#6b655b" text-anchor="middle">ROW / COLUMN RULES, OUTSIDE ENGINES</text>
  <rect x="14" y="258" width="182" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="105" y="281" font-size="11" fill="#1c1a17" text-anchor="middle">left to the engine</text>
  <text x="105" y="299" font-size="10" fill="#56514a" text-anchor="middle">RBAC stops at the table</text>
  <rect x="204" y="258" width="182" height="54" rx="6" fill="#c8472b"/>
  <text x="295" y="281" font-size="11" fill="#f6f3ec" text-anchor="middle">enforced server-side</text>
  <text x="295" y="299" font-size="10" fill="#f6f3ec" text-anchor="middle">managed only, billed</text>
  <text x="200" y="344" font-size="10" fill="#6b655b" text-anchor="middle">WHAT A MANAGED SERVICE ADDS</text>
  <rect x="14" y="354" width="182" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="105" y="377" font-size="11" fill="#1c1a17" text-anchor="middle">operations</text>
  <text x="105" y="395" font-size="10" fill="#56514a" text-anchor="middle">same features as OSS</text>
  <rect x="204" y="354" width="182" height="54" rx="6" fill="#c8472b"/>
  <text x="295" y="377" font-size="11" fill="#f6f3ec" text-anchor="middle">lineage, ABAC,</text>
  <text x="295" y="395" font-size="10" fill="#f6f3ec" text-anchor="middle">automated maintenance</text>
  <rect x="14" y="440" width="12" height="12" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="34" y="451" font-size="10" fill="#56514a">open: same for everyone who runs it</text>
  <rect x="14" y="462" width="12" height="12" fill="#c8472b"/>
  <text x="34" y="473" font-size="10" fill="#56514a">held by one vendor's platform</text>
  <text x="200" y="512" font-size="10" fill="#6b655b" text-anchor="middle">Polaris: open all the way down, and thin.</text>
  <text x="200" y="530" font-size="10" fill="#6b655b" text-anchor="middle">Unity: open at the wire, deep behind it.</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 380" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="pvu-t pvu-d">
  <title id="pvu-t">Where openness stops in Polaris and in Unity Catalog</title>
  <desc id="pvu-d">Four layers compared for Apache Polaris and Unity Catalog. Project governance: Polaris is an Apache top-level project; Unity Catalog is steered by Databricks with an open-source core. Wire protocol: both speak the Iceberg REST API. Row and column rules: Polaris leaves them to the engine; Unity enforces them for outside engines only in the managed product. What a managed service adds: for Polaris, operations only; for Unity, lineage, attribute-based access control and maintenance. Polaris is open all the way down and thin; Unity is open at the wire and deep behind it.</desc>
  <text x="345" y="28" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Apache Polaris</text>
  <text x="645" y="28" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Unity Catalog</text>
  <text x="180" y="76" font-size="11" fill="#56514a" text-anchor="end">who governs</text>
  <text x="180" y="92" font-size="11" fill="#56514a" text-anchor="end">the project</text>
  <rect x="205" y="54" width="280" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="345" y="77" font-size="12" fill="#1c1a17" text-anchor="middle">Apache top-level project</text>
  <text x="345" y="96" font-size="11" fill="#56514a" text-anchor="middle">multi-vendor, since Feb 2026</text>
  <rect x="505" y="54" width="280" height="54" rx="6" fill="#c8472b"/>
  <text x="645" y="77" font-size="12" fill="#f6f3ec" text-anchor="middle">Databricks-steered</text>
  <text x="645" y="96" font-size="11" fill="#f6f3ec" text-anchor="middle">Apache 2.0 core, LF AI &amp; Data sandbox</text>
  <text x="180" y="146" font-size="11" fill="#56514a" text-anchor="end">what the wire</text>
  <text x="180" y="162" font-size="11" fill="#56514a" text-anchor="end">speaks</text>
  <rect x="205" y="124" width="280" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="345" y="147" font-size="12" fill="#1c1a17" text-anchor="middle">Iceberg REST</text>
  <text x="345" y="166" font-size="11" fill="#56514a" text-anchor="middle">+ credential vending</text>
  <rect x="505" y="124" width="280" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="645" y="147" font-size="12" fill="#1c1a17" text-anchor="middle">Iceberg REST</text>
  <text x="645" y="166" font-size="11" fill="#56514a" text-anchor="middle">+ UC Delta API, credential vending</text>
  <text x="180" y="216" font-size="11" fill="#56514a" text-anchor="end">row / column rules</text>
  <text x="180" y="232" font-size="11" fill="#56514a" text-anchor="end">for outside engines</text>
  <rect x="205" y="194" width="280" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="345" y="217" font-size="12" fill="#1c1a17" text-anchor="middle">left to the engine</text>
  <text x="345" y="236" font-size="11" fill="#56514a" text-anchor="middle">RBAC stops at the table</text>
  <rect x="505" y="194" width="280" height="54" rx="6" fill="#c8472b"/>
  <text x="645" y="217" font-size="12" fill="#f6f3ec" text-anchor="middle">enforced server-side</text>
  <text x="645" y="236" font-size="11" fill="#f6f3ec" text-anchor="middle">managed Databricks only, billed</text>
  <text x="180" y="286" font-size="11" fill="#56514a" text-anchor="end">what a managed</text>
  <text x="180" y="302" font-size="11" fill="#56514a" text-anchor="end">service adds</text>
  <rect x="205" y="264" width="280" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="345" y="287" font-size="12" fill="#1c1a17" text-anchor="middle">operations</text>
  <text x="345" y="306" font-size="11" fill="#56514a" text-anchor="middle">same feature set as self-hosted</text>
  <rect x="505" y="264" width="280" height="54" rx="6" fill="#c8472b"/>
  <text x="645" y="287" font-size="12" fill="#f6f3ec" text-anchor="middle">lineage, ABAC,</text>
  <text x="645" y="306" font-size="11" fill="#f6f3ec" text-anchor="middle">automated maintenance</text>
  <rect x="205" y="338" width="12" height="12" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="224" y="349" font-size="10" fill="#56514a">open: the same for everyone who runs it</text>
  <rect x="505" y="338" width="12" height="12" fill="#c8472b"/>
  <text x="524" y="349" font-size="10" fill="#56514a">held by one vendor's platform</text>
  <text x="400" y="374" font-size="11" fill="#6b655b" text-anchor="middle">Polaris is open all the way down, and thin. Unity is open at the wire, and deep behind it.</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">Equal at the wire. Polaris wins on who governs the project; Unity wins on depth, and the depth is where its openness stops.</figcaption>
</figure>

## The format question decides more than the openness question

If your estate is all Iceberg, skip this section. Most estates are not.

Unity Catalog treats Delta and Iceberg as first-class. Since open-source 0.5 it
coordinates Delta writes through catalog-managed commits, where the catalog
validates each commit before it lands rather than every engine writing commit
files straight into storage. That is the property that keeps a table consistent
when several writers touch it.

Polaris does not do that for Delta. Its
[generic tables](https://polaris.apache.org/releases/1.9.0/generic-table/), still
in beta, record a non-Iceberg table's name, format and location so it shows up in
the same namespace as your Iceberg tables. That is discovery, not coordination:
Polaris knows the Delta table exists, but the Delta log is still the authority on
what the table contains.

So the first question is not openness at all. **If a meaningful share of your
tables is Delta and you intend to keep it that way, Unity Catalog is the catalog
that actually governs them.** If you have standardised on Iceberg, or are
migrating to it, the format argument disappears and Polaris's neutrality starts
to count for more. The [Iceberg vs Delta](/essays/iceberg-vs-delta-lake/)
decision usually comes first, and this one follows from it.

## The question that actually separates them: who enforces row and column rules

This is the difference most comparisons miss, and in a governed estate it's the
one that bites.

A catalog with credential vending hands an engine short-lived credentials scoped
to a table's files. Once the engine has the files, the catalog can no longer
filter rows or mask columns; the engine reads whatever is in them. That is fine
for table-level access, and it is exactly where **Polaris's access control
stops**: privileges on catalogs, namespaces, tables and views, optionally
delegated to Open Policy Agent, with row- and column-level enforcement left to
whichever engine is reading. Polaris's
[policy framework](https://polaris.apache.org/releases/1.9.0/policy/) is about
table maintenance — compaction, snapshot expiry, orphan-file removal — and
Polaris stores those rules without running them.

Unity Catalog in Databricks goes one step further. For a table with
attribute-based policies, row filters or column masks, it refuses to vend raw
file credentials to an outside engine, and instead
[plans the scan server-side](https://docs.databricks.com/aws/en/external-access/cross-engine-abac),
filters on Databricks serverless compute, and returns only what that principal is
allowed to see. As of November 2026 that path works for Spark, needs managed
tables with catalog commits, and is billed as serverless usage. It is also not in
the open-source server.

The practical reading:

- **Masking rules only ever need to hold inside one platform?** Either catalog
  works; enforcement happens in the engine you already trust.
- **Masked or row-filtered data must stay masked when an engine you don't
  control reads it?** Only managed Unity Catalog does that today, and you'll pay
  per query for it. With Polaris, the honest answer is to publish a filtered copy
  or view and grant access to that instead.

## The 2026 change most guidance hasn't caught up with

A lot of comparison content still lists Snowflake Open Catalog as the managed
way to run Polaris. For new buyers that is no longer true.
[Snowflake's documentation](https://docs.snowflake.com/en/user-guide/opencatalog/overview)
now says customers who have never had an Open Catalog account can't create one,
and directs them to **Horizon Catalog**, which integrates Apache Polaris and
exposes an Iceberg REST endpoint that external engines can read and write.
Existing Open Catalog customers keep it.

Two consequences. First, if you were weighing "Unity Catalog vs Snowflake Open
Catalog", the comparison you can actually act on is Unity Catalog against Horizon
Catalog, which is a Snowflake-centred governance surface rather than a neutral
one. Second, if neutrality was the reason you wanted Polaris, the managed route
now runs through a warehouse vendor's catalog. The alternatives are
self-hosting the Apache project or a third party such as Dremio, whose catalog is
built on Polaris.

## Running both

Estates that run Databricks *and* Snowflake end up with both catalogs more often
than not, and that's workable because each speaks Iceberg REST. The configuration
is close to identical either way:

```properties
# Two catalogs, one Spark session. Tokens come from a secret manager at submit time.
spark.sql.extensions = org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions

spark.sql.catalog.polaris = org.apache.iceberg.spark.SparkCatalog
spark.sql.catalog.polaris.type = rest
spark.sql.catalog.polaris.uri = https://<polaris-host>/api/catalog
spark.sql.catalog.polaris.warehouse = analytics
spark.sql.catalog.polaris.credential = ${POLARIS_CLIENT_ID}:${POLARIS_CLIENT_SECRET}

spark.sql.catalog.unity = org.apache.iceberg.spark.SparkCatalog
spark.sql.catalog.unity.type = rest
spark.sql.catalog.unity.uri = https://<unity-host>/api/2.1/unity-catalog/iceberg
spark.sql.catalog.unity.warehouse = main
spark.sql.catalog.unity.token = ${UNITY_TOKEN}
```

The rule that keeps this sane: **one authoritative catalog per table.** Decide
which catalog owns writes for each table and treat the other side as a reader.
Two catalogs that both believe they hold a table's current metadata pointer will
diverge silently, and you'll find out from a reconciliation report rather than an
error.

## The decision rule

```text
Databricks is the primary platform, or much of the estate is Delta?
   → Unity Catalog. It governs Delta writes; Polaris only lists them.

Row and column rules must hold when an engine you don't control reads the data?
   → Managed Unity Catalog, and budget for the serverless enforcement.
     Nothing open-source does this today.

Iceberg everywhere, several engines from different vendors writing,
and the catalog must be the component no vendor owns?
   → Polaris, self-hosted or via a Polaris-based service.

Snowflake is the system of record and others need governed access?
   → Neither, strictly: that is Horizon Catalog, which has Polaris inside.

Not sure?
   → Usually means no single engine dominates. That points to Polaris.
```

The caution that applies to [every catalog choice](/essays/how-to-choose-an-iceberg-catalog/)
applies here with extra force. The data files never move, so switching catalogs
feels cheap. It isn't: every engine's configuration, every grant and policy, and
all the accumulated audit history live in the catalog. And with Unity Catalog in
particular, check which of the features in your evaluation belong to the
open-source server and which belong to the platform, before the platform is the
only place you can run them.
