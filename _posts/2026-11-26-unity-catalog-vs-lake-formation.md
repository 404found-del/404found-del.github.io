---
title: "Unity Catalog vs Lake Formation: Not the Same Kind of Thing"
kicker: "Field Notes"
topic: "Governance"
description: "Lake Formation isn't a catalog; it's permissions on top of Glue. Compare Unity Catalog with Glue plus Lake Formation, and see where fine-grained control stops."
date: 2026-11-26 08:00:00 +0530
last_modified_at: 2026-12-24
faq:
  - q: "How do I replace Lake Formation LF-Tags with Unity Catalog governed tags?"
    a: "Map them by hand, because there is no automatic translation. Recreate each LF-Tag key and its allowed values as a governed tag with a tag policy at the Unity Catalog account level, and apply it to the same catalogs, schemas, tables and columns. Replace each LF-Tag grant with Unity Catalog grants for table access, plus an attribute-based access control policy that keys off the governed tag for row filters or column masks. Lake Formation data cell filters become row filters plus column masks. Run both systems side by side and compare what each principal can see before turning Lake Formation permissions off."
  - q: "What is the difference between Unity Catalog and AWS Lake Formation?"
    a: "Lake Formation is a permissions and sharing layer that sits on top of the AWS Glue Data Catalog; it does not hold table metadata itself. Unity Catalog is both the catalog and the governance layer in one. So the fair comparison is Unity Catalog against Glue Data Catalog plus Lake Formation. Both offer tag-based policies, row- and column-level controls, cross-account sharing and audit. Unity Catalog adds automatic lineage and governs files, functions and ML models as well as tables; Lake Formation is free and native to every AWS analytics service."
  - q: "Does Lake Formation enforce row and column security for every engine?"
    a: "No. Fine-grained permissions are enforced by integrated engines: Athena, Redshift Spectrum, EMR, AWS Glue ETL and a set of partners. A third-party engine reaching Glue tables through the Iceberg REST endpoint gets full table access, which requires the principal to hold full permissions on the table and provides no row or column filtering. Unity Catalog has the mirror-image limit: rules are enforced inside Databricks, and for outside engines only through a billed server-side path that currently supports Spark."
  - q: "How much does Lake Formation cost compared with Unity Catalog?"
    a: "Lake Formation permissions, including tag-based and cell-level controls and cross-account sharing, are provided at no charge; you pay for the Glue Data Catalog, S3 and the engines. Unity Catalog comes with Databricks rather than as a separate bill, but cross-engine enforcement of row filters and column masks for external engines runs on serverless compute that Databricks charges for. Neither is the expensive part of the decision. The expensive part is maintaining two policy sets if you end up with both."
  - q: "Can Unity Catalog and Lake Formation be used together?"
    a: "Yes, and on AWS that is common. Unity Catalog can federate a Glue catalog as a foreign catalog, read-only, and AWS Glue can federate Unity Catalog's Iceberg tables, with Lake Formation applying permissions on the AWS side. The risk is two policy authorities over the same data. Unity reads federated Glue tables through its own storage credentials, so Lake Formation's row and column filters on those tables do not carry over; you re-create the policy on whichever side owns the table."
  - q: "How do I migrate from AWS Glue Data Catalog to Unity Catalog?"
    a: "Databricks recommends federating the Glue catalog into Unity Catalog as a foreign catalog first, then upgrading the foreign tables in place, which moves no data and preserves table history and configuration. ALTER TABLE ... SET MANAGED MOVE converts a table to a Unity managed table and disables access through Glue, which will break Athena or Redshift queries against it. SET EXTERNAL keeps the table registered in place. Lake Formation grants and LF-Tags do not translate automatically; plan to rebuild them as Unity grants and governed-tag policies."
  - q: "Do Lake Formation and Unity Catalog both support Apache Iceberg?"
    a: "Yes. AWS Glue serves Iceberg tables through an Iceberg REST endpoint, with Lake Formation deciding access; integrated AWS engines get fine-grained enforcement, and third-party engines get full table access. Unity Catalog serves Iceberg tables through its own Iceberg REST endpoint with credential vending, and the open-source Unity Catalog server gained full Iceberg read and write support in version 0.7. Iceberg support no longer separates them; where policy is enforced does."
  - q: "Should I choose Unity Catalog or Lake Formation?"
    a: "Follow your compute. If Athena, Redshift and EMR do most of the reading, Glue plus Lake Formation is already there, free, and enforced natively. If Databricks does most of the reading and writing, Unity Catalog governs it more deeply and adds lineage. If you run Databricks on AWS with both kinds of consumers, you will run both; make one of them the policy authority for each table and document which."
---

The search *Unity Catalog vs Lake Formation* compares two things that aren't the
same shape. **AWS Lake Formation is not a catalog. It's a permissions and sharing
layer that sits on top of the
[AWS Glue Data Catalog](/essays/unity-catalog-vs-glue-catalog/), which holds the
actual metadata. Unity Catalog is the catalog and the governance layer in one
product.** So the comparison that tells you anything is Unity Catalog against
*Glue plus Lake Formation* — and once you frame it that way, the two turn out to
be closer than their marketing suggests, with one shared limit that matters more
than any of their differences.

That limit: **fine-grained control doesn't travel.** Both enforce row and column
rules inside the engines they trust. Beyond that boundary, both mostly fall back
to all-or-nothing table access. Which side of the boundary your readers sit on
should drive the choice.

## Unity Catalog vs Glue + Lake Formation, side by side

| | Glue Data Catalog + Lake Formation | Unity Catalog |
|---|---|---|
| **What it is** | Metastore (Glue) + permission layer (Lake Formation) | Catalog and governance in one |
| **Governs** | Databases and tables | Tables, views, volumes, functions, ML models |
| **Grants** | Name-based, on database, table, column | SQL grants on catalog, schema, table, view |
| **Tag-based policy** | LF-Tags (LF-TBAC) | Governed tags + ABAC, GA April 2026 |
| **Row / column / cell** | Data filters: row, column, cell | Row filters, column masks |
| **Enforced by** | Athena, Redshift Spectrum, EMR, Glue ETL, some partners | Databricks compute; Spark from outside via server-side planning |
| **Third-party engines get** | Full table access only | Table access; masked tables only via the billed path |
| **Lineage** | Not provided | Automatic, column-level |
| **Audit** | CloudTrail | System tables |
| **Cross-account / external sharing** | Cross-account, cross-Region, Data Exchange | Delta Sharing |
| **Price** | Permissions [at no charge](https://aws.amazon.com/lake-formation/pricing/) | Included with Databricks; cross-engine enforcement billed |
| **Gravity** | AWS | Databricks |

## What they actually agree on

Strip the naming and the governance models line up closely. Both let you grant
on objects by name. Both let you attach tags to data and write one policy that
applies to everything carrying a tag, which is the only way permission
management survives an estate of thousands of tables: Lake Formation calls these
[LF-Tags](https://aws.amazon.com/lake-formation/features/); Unity Catalog calls
them governed tags and enforces them through
[attribute-based access control](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac),
which went generally available in April 2026. Both can hide rows and columns,
and Lake Formation goes one level finer, to individual cells. Both record access
for audit.

The real differences are fewer than the side-by-side suggests:

- **Scope.** Lake Formation governs tables. Unity Catalog governs tables plus
  unstructured files in volumes, SQL and Python functions, and ML models. If
  [AI assets](/essays/your-ai-is-only-as-good-as-your-data-architecture/) are
  part of what you have to govern, that difference is material.
- **Lineage.** Unity Catalog captures it automatically, down to columns, for
  work that runs in Databricks. Lake Formation doesn't do lineage at all; on AWS
  that's a separate tool.
- **Cost model.** Lake Formation permissions are free. Unity Catalog has no
  separate line item, but you are on Databricks to have it, and one capability
  described below carries its own meter.

## Where fine-grained control stops

This is the part worth reading twice.

A catalog that vends storage credentials hands an engine short-lived access to a
table's files. Once the engine has the files, the catalog can't filter rows or
mask columns; the engine sees what's in them. So row- and column-level security
only works where **the engine itself** applies the policy, and both products
draw the line at engines they trust.

**Lake Formation** enforces fine-grained permissions in the AWS analytics
services it integrates with — Athena, Redshift Spectrum, EMR, Glue ETL — and
in partner engines such as Starburst and Dremio. A third-party engine connecting
through the Glue Iceberg REST endpoint gets
[full table access](https://docs.aws.amazon.com/glue/latest/dg/security-access-control-fta.html):
it receives credentials only if its role has full permissions on the table, and
it applies no row or column filters, because nothing asks it to.

**Unity Catalog** enforces its policies inside Databricks. For a table with row
filters, column masks or ABAC policies, it won't hand raw file credentials to an
outside engine at all. Instead, as of November 2026, it can
[plan the scan server-side](https://docs.databricks.com/aws/en/external-access/cross-engine-abac),
filter on Databricks serverless compute and return only what that principal may
see. That path supports Spark today, needs managed tables with catalog commits,
and is billed as serverless usage.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 620" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="ucvlf-mt ucvlf-md">
  <title id="ucvlf-mt">Where fine-grained access control stops in Lake Formation and Unity Catalog</title>
  <desc id="ucvlf-md">Two stacks. On AWS, Lake Formation sits on top of the Glue Data Catalog. Integrated engines, Athena, Redshift Spectrum, EMR and Glue ETL, enforce row, column and cell filters. A third-party engine using the Glue Iceberg REST endpoint gets full table access only, with no filtering. In Unity Catalog, Databricks compute enforces row filters, column masks and attribute-based policies. An external Spark engine can have those enforced through server-side planning on billed serverless compute. Other external engines get table-level access, and tables carrying masks are not handed to them. Both products enforce fine-grained rules only inside engines they trust.</desc>
  <rect x="20" y="16" width="360" height="40" rx="6" fill="#1c1a17"/>
  <text x="200" y="41" font-size="12" fill="#f6f3ec" text-anchor="middle">Lake Formation (permissions)</text>
  <rect x="20" y="62" width="360" height="30" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="82" font-size="11" fill="#1c1a17" text-anchor="middle">on top of Glue Data Catalog (metadata)</text>
  <rect x="20" y="108" width="360" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="130" font-size="11" fill="#1c1a17" text-anchor="middle">Athena · Redshift · EMR · Glue ETL</text>
  <text x="200" y="149" font-size="10" fill="#a4391f" text-anchor="middle">rows, columns, cells enforced</text>
  <rect x="20" y="172" width="360" height="54" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="200" y="194" font-size="11" fill="#56514a" text-anchor="middle">third-party via Iceberg REST</text>
  <text x="200" y="213" font-size="10" fill="#6b655b" text-anchor="middle">full table access only, no filtering</text>
  <line x1="20" y1="262" x2="380" y2="262" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <rect x="20" y="290" width="360" height="40" rx="6" fill="#c8472b"/>
  <text x="200" y="315" font-size="12" fill="#f6f3ec" text-anchor="middle">Unity Catalog (catalog + governance)</text>
  <rect x="20" y="346" width="360" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="368" font-size="11" fill="#1c1a17" text-anchor="middle">Databricks compute</text>
  <text x="200" y="387" font-size="10" fill="#a4391f" text-anchor="middle">row filters, column masks, ABAC enforced</text>
  <rect x="20" y="410" width="360" height="54" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="432" font-size="11" fill="#1c1a17" text-anchor="middle">external Spark, server-side planning</text>
  <text x="200" y="451" font-size="10" fill="#a4391f" text-anchor="middle">enforced on serverless, billed</text>
  <rect x="20" y="474" width="360" height="54" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="200" y="496" font-size="11" fill="#56514a" text-anchor="middle">other external engines</text>
  <text x="200" y="515" font-size="10" fill="#6b655b" text-anchor="middle">table access; masked tables not vended</text>
  <text x="200" y="566" font-size="10" fill="#6b655b" text-anchor="middle">solid: fine-grained rules hold</text>
  <text x="200" y="584" font-size="10" fill="#6b655b" text-anchor="middle">dashed: the table is the smallest unit</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 360" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="ucvlf-t ucvlf-d">
  <title id="ucvlf-t">Where fine-grained access control stops in Lake Formation and Unity Catalog</title>
  <desc id="ucvlf-d">Two stacks. On AWS, Lake Formation sits on top of the Glue Data Catalog. Integrated engines, Athena, Redshift Spectrum, EMR and Glue ETL, enforce row, column and cell filters. A third-party engine using the Glue Iceberg REST endpoint gets full table access only, with no filtering. In Unity Catalog, Databricks compute enforces row filters, column masks and attribute-based policies. An external Spark engine can have those enforced through server-side planning on billed serverless compute. Other external engines get table-level access, and tables carrying masks are not handed to them. Both products enforce fine-grained rules only inside engines they trust.</desc>
  <text x="200" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">AWS</text>
  <text x="600" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Databricks</text>
  <rect x="30" y="42" width="340" height="44" rx="6" fill="#1c1a17"/>
  <text x="200" y="69" font-size="12" fill="#f6f3ec" text-anchor="middle">Lake Formation: permissions</text>
  <rect x="30" y="92" width="340" height="34" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="114" font-size="11" fill="#1c1a17" text-anchor="middle">on top of Glue Data Catalog: metadata</text>
  <rect x="430" y="42" width="340" height="84" rx="6" fill="#c8472b"/>
  <text x="600" y="78" font-size="12" fill="#f6f3ec" text-anchor="middle">Unity Catalog</text>
  <text x="600" y="98" font-size="11" fill="#f6f3ec" text-anchor="middle">catalog and governance in one</text>
  <rect x="30" y="150" width="340" height="56" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="173" font-size="12" fill="#1c1a17" text-anchor="middle">Athena · Redshift · EMR · Glue ETL</text>
  <text x="200" y="193" font-size="11" fill="#a4391f" text-anchor="middle">rows, columns, cells enforced</text>
  <rect x="30" y="216" width="340" height="56" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="200" y="239" font-size="12" fill="#56514a" text-anchor="middle">third-party via Iceberg REST</text>
  <text x="200" y="259" font-size="11" fill="#6b655b" text-anchor="middle">full table access only, no filtering</text>
  <rect x="430" y="150" width="340" height="56" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="600" y="173" font-size="12" fill="#1c1a17" text-anchor="middle">Databricks compute</text>
  <text x="600" y="193" font-size="11" fill="#a4391f" text-anchor="middle">row filters, column masks, ABAC</text>
  <rect x="430" y="216" width="340" height="56" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="600" y="239" font-size="12" fill="#1c1a17" text-anchor="middle">external Spark, server-side planning</text>
  <text x="600" y="259" font-size="11" fill="#a4391f" text-anchor="middle">enforced on serverless, billed</text>
  <rect x="430" y="282" width="340" height="44" rx="6" fill="#f6f3ec" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="5 4"/>
  <text x="600" y="303" font-size="12" fill="#56514a" text-anchor="middle">other external engines</text>
  <text x="600" y="319" font-size="10" fill="#6b655b" text-anchor="middle">table access; masked tables not vended</text>
  <line x1="400" y1="40" x2="400" y2="330" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="200" y="304" font-size="10" fill="#6b655b" text-anchor="middle">solid: fine-grained rules hold</text>
  <text x="200" y="320" font-size="10" fill="#6b655b" text-anchor="middle">dashed: the table is the smallest unit</text>
  <text x="400" y="352" font-size="11" fill="#6b655b" text-anchor="middle">both enforce rows and columns only inside engines they trust</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">Same limit on both sides. Unity has pushed it one engine further, and charges for the push.</figcaption>
</figure>

The practical reading: if every engine that reads sensitive tables is on the
trusted list, either product protects rows and columns properly. If an engine
outside that list needs governed access, Unity Catalog can now cover external
Spark at a metered cost, and Lake Formation can't cover it at all. The
technique that works on both platforms is old and boring: publish a filtered
table or view for the outside consumer and grant access to that.

## Databricks on AWS: you'll run both

Most teams typing this comparison are running Databricks on AWS, with Athena or
Redshift users on the same S3 data. They don't choose; they end up with both, and
federation runs in both directions.

**Unity Catalog can mount the Glue catalog** as a foreign catalog through
[Hive metastore federation](https://docs.databricks.com/aws/en/query-federation/hms-federation-glue).
That access is read-only, and Unity reaches the files through its own external
locations — so Lake Formation's row and column filters on those tables don't come
along. Whatever policy a Databricks user sees on a federated Glue table is
whatever you granted in Unity.

**AWS Glue can federate Unity Catalog** in the other direction: Glue reads
Iceberg tables managed in Unity Catalog through Unity's Iceberg REST endpoint,
and [Lake Formation applies permissions](https://aws.amazon.com/blogs/big-data/access-databricks-unity-catalog-data-using-catalog-federation-in-the-aws-glue-data-catalog/)
for Athena and Redshift readers on the AWS side.

Both work. The failure mode is quiet: two policy authorities over the same data,
each enforcing its own copy of "who can see salary", drifting apart one ticket at
a time. The rule that prevents it:

```text
For each table, the catalog that owns writes also owns the policy.
The other side reads through federation and inherits nothing it wasn't given.
Write down which side is which. The drift starts the day nobody remembers.
```

## Migrating from Glue to Unity Catalog

The migration question shows up alongside this comparison often enough to answer
here. Databricks'
[recommended path](https://docs.databricks.com/aws/en/data-governance/unity-catalog/upgrade)
is two steps, and the second step has a sharp edge.

**Step 1: federate.** Mount the Glue catalog in Unity Catalog as a foreign
catalog. Nothing moves; Databricks users start querying the existing tables
through Unity names, and Athena keeps working against Glue as before.

**Step 2: upgrade in place**, table by table, choosing the command deliberately:

```sql
-- Option A: register it as a Unity external table. Files stay where they are.
ALTER TABLE glue_fed.sales.orders SET EXTERNAL;

-- Option B: convert it to a Unity managed table, which unlocks predictive
-- optimization (automatic compaction and clustering).
-- This DISABLES access to the table through Glue. Any Athena query,
-- Redshift Spectrum view or EMR job still pointed at Glue stops working.
ALTER TABLE glue_fed.sales.orders SET MANAGED MOVE;
```

That comment is the whole migration risk in one line. `SET MANAGED MOVE` is the
better end state for a table only Databricks uses, and an outage for a table
anything on AWS still reads. Inventory the readers before you run it, not after.

Two more things don't move on their own:

- **Lake Formation permissions.** Grants, LF-Tags and data filters live in Lake
  Formation, not in the table. I'm not aware of a supported tool that translates
  LF-Tags into Unity governed tags; plan to rebuild them as Unity grants and ABAC
  policies, and treat the rebuild as the moment to retire permissions nobody can
  explain.
- **Jobs and engine configs.** Every job still addressing `glue_catalog.db.table`
  needs repointing. UCX, a Databricks Labs project, helps at scale, but it's a
  community repository, not a supported product.

And remember why this is slow: the data files never move, but
[switching catalogs is still the painful migration](/essays/how-to-choose-an-iceberg-catalog/)
in a lakehouse, because the policies, configs and audit history all do.

## The decision rule

```text
Athena, Redshift, EMR do most of the reading?
   → Glue + Lake Formation. Free, native, already enforced where your users are.

Databricks does most of the reading and writing, and you need lineage
or governance over files and models as well as tables?
   → Unity Catalog.

Databricks on AWS, with Athena or Redshift users on the same data?
   → Both. One policy authority per table, written down.

Sensitive tables must stay masked for an engine outside both trusted lists?
   → Neither enforces that natively. Publish a filtered copy and grant that.
     (External Spark against managed Unity tables is the one billed exception.)
```

The trap is the same one that runs through
[every governance decision](/essays/data-quality-problems-are-org-chart-problems/):
buying fine-grained control that nobody has the capacity to operate. Tag-based
policy at either vendor is only worth its setup if someone owns the tags, reviews
the policies and removes the stale ones. Without that owner, Lake Formation is a
free permission system nobody maintains, and Unity Catalog is an expensive one.
