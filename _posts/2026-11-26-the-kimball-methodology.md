---
title: "The Kimball Methodology: Bus Architecture and Data Marts"
kicker: "Field Notes"
topic: "Architecture"
description: "Kimball builds the warehouse one business process at a time, joined by conformed dimensions. The four-step design, the bus matrix, a worked example, and its marts."
date: 2026-11-26 09:00:00 +0530
last_modified_at: 2026-12-31
faq:
  - q: "What is the Kimball methodology?"
    a: "Ralph Kimball's approach to building a data warehouse bottom-up. Instead of first modelling the whole enterprise, you build a dimensional star schema for one business process at a time, such as orders, then shipments, then returns, and make them work together by sharing conformed dimensions like date, customer and product. The plan that keeps the pieces aligned is the enterprise bus matrix. Integration happens through shared dimensions rather than through a separate normalized warehouse."
  - q: "What is the Kimball bus architecture?"
    a: "The bus architecture is how Kimball's separately built star schemas add up to one warehouse. Each business process gets its own fact table, and all of them plug into a common set of conformed dimensions, the way devices plug into a shared electrical bus. Because orders and shipments both use the same customer and product dimensions, their measures can be compared side by side. The bus matrix is the planning grid for it: business processes as rows, conformed dimensions as columns."
  - q: "What are the four steps of Kimball dimensional design?"
    a: "Select the business process, declare the grain, identify the dimensions, identify the facts, in that order. The grain is the commitment that makes the rest work: it states exactly what one row of the fact table means, such as one row per order line. Dimensions and facts are then whatever is true at that grain. Most broken fact tables are broken at step two."
  - q: "Does the Kimball approach have an enterprise data warehouse?"
    a: "Yes, but not as a separate layer. In Kimball's definition the enterprise data warehouse is the full set of process star schemas, integrated through conformed dimensions and conformed facts. There is a back-room staging area where data is cleaned and conformed, but users are not meant to query it. This is the most common misreading of Kimball: the method is not 'no enterprise warehouse', it is 'the warehouse is the integrated collection of marts'."
  - q: "What is the difference between dependent and independent data marts?"
    a: "A dependent data mart is derived from a central enterprise warehouse, which is the Inmon pattern: integrate first into a normalized core, then build marts from it, so every mart agrees by construction. An independent data mart is built directly from sources with its own private dimensions, which produces departmental silos that disagree. Both Kimball and Inmon reject independent marts. Kimball's marts are built directly from sources like independent ones, but integrated through conformed dimensions like dependent ones."
  - q: "Is the Kimball methodology still relevant?"
    a: "The front-room half of it is the default almost everywhere. The marts layer in a dbt project, the gold layer of a medallion lakehouse, and most semantic layers are dimensional models organised by business process with shared dimensions. What changed is the back room: integration and history are now often handled by a separate raw or data vault layer underneath, so the strict Kimball pipeline is rarer than Kimball-shaped models."
  - q: "What is the difference between Kimball and Inmon?"
    a: "The order of operations. Inmon builds a normalized enterprise warehouse first and derives dependent marts from it. Kimball builds dimensional marts per business process first and integrates them through conformed dimensions as they accumulate. Inmon front-loads integration; Kimball front-loads delivery, and the conformed dimensions do the integration work that Inmon does up front."
---

Ralph Kimball's methodology — **bottom-up**, **dimensional**, organised around
the **enterprise bus** — answers one question before all others: *which business
process do people need to measure, and at what grain?* His answer: build a
[star schema](/patterns/star-schema/) for that one process, ship it, then build
the next, and make every one of them share the same
**[conformed dimensions](/essays/conformed-dimensions/)** so that orders,
shipments and returns can be compared as if they had been designed together.
Deliver first; integrate as you go. Inmon inverts the order, and that inversion
is [the whole debate](/essays/kimball-vs-inmon/) — but to judge it fairly you
have to know what Kimball's method actually builds. Most summaries reduce it to
"star schemas", which is the output, not the method. Here's the method, with an
example. Its counterpart is [the Inmon methodology](/essays/the-inmon-methodology/).

## The architecture: what Kimball actually builds

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 560" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="kim-mt kim-md">
  <title id="kim-mt">The Kimball bus architecture</title>
  <desc id="kim-md">Three source systems, an orders app, a warehouse system and a returns system, feed a back-room staging area where data is cleaned and conformed but never queried by users. From staging, three business-process star schemas are built one at a time: orders, shipments and returns. All three connect to one shared set of conformed dimensions: date, customer, product and store. There is no separate enterprise warehouse layer; the warehouse is the collection of process stars integrated by the bus of conformed dimensions.</desc>
  <rect x="16" y="16" width="116" height="40" rx="6" fill="#1c1a17"/>
  <text x="74" y="41" font-size="11" fill="#f6f3ec" text-anchor="middle">orders app</text>
  <rect x="142" y="16" width="116" height="40" rx="6" fill="#1c1a17"/>
  <text x="200" y="41" font-size="11" fill="#f6f3ec" text-anchor="middle">WMS</text>
  <rect x="268" y="16" width="116" height="40" rx="6" fill="#1c1a17"/>
  <text x="326" y="41" font-size="11" fill="#f6f3ec" text-anchor="middle">returns</text>
  <line x1="74" y1="56" x2="160" y2="86" stroke="#cabfac" stroke-width="2"/>
  <line x1="200" y1="56" x2="200" y2="86" stroke="#cabfac" stroke-width="2"/>
  <line x1="326" y1="56" x2="240" y2="86" stroke="#cabfac" stroke-width="2"/>
  <rect x="60" y="86" width="280" height="60" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="110" font-size="12" fill="#1c1a17" text-anchor="middle">staging: clean + conform</text>
  <text x="200" y="130" font-size="10" fill="#6b655b" text-anchor="middle">back room, never queried</text>
  <line x1="120" y1="146" x2="74" y2="186" stroke="#cabfac" stroke-width="2"/>
  <line x1="200" y1="146" x2="200" y2="186" stroke="#cabfac" stroke-width="2"/>
  <line x1="280" y1="146" x2="326" y2="186" stroke="#cabfac" stroke-width="2"/>
  <rect x="16" y="186" width="116" height="54" rx="6" fill="#c8472b"/>
  <text x="74" y="210" font-size="11" fill="#f6f3ec" text-anchor="middle" font-weight="700">orders ★</text>
  <text x="74" y="228" font-size="10" fill="#f6f3ec" text-anchor="middle">built 1st</text>
  <rect x="142" y="186" width="116" height="54" rx="6" fill="#c8472b"/>
  <text x="200" y="210" font-size="11" fill="#f6f3ec" text-anchor="middle" font-weight="700">shipments ★</text>
  <text x="200" y="228" font-size="10" fill="#f6f3ec" text-anchor="middle">built 2nd</text>
  <rect x="268" y="186" width="116" height="54" rx="6" fill="#c8472b"/>
  <text x="326" y="210" font-size="11" fill="#f6f3ec" text-anchor="middle" font-weight="700">returns ★</text>
  <text x="326" y="228" font-size="10" fill="#f6f3ec" text-anchor="middle">built 3rd</text>
  <line x1="74" y1="240" x2="74" y2="280" stroke="#1c1a17" stroke-width="2"/>
  <line x1="200" y1="240" x2="200" y2="280" stroke="#1c1a17" stroke-width="2"/>
  <line x1="326" y1="240" x2="326" y2="280" stroke="#1c1a17" stroke-width="2"/>
  <rect x="16" y="280" width="368" height="96" rx="6" fill="#1c1a17"/>
  <text x="200" y="306" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">the bus: conformed dimensions</text>
  <text x="200" y="330" font-size="11" fill="#f6f3ec" text-anchor="middle">date · customer</text>
  <text x="200" y="350" font-size="11" fill="#f6f3ec" text-anchor="middle">product · store</text>
  <text x="200" y="368" font-size="10" fill="#8b857a" text-anchor="middle">defined once, shared by every star</text>
  <text x="200" y="420" font-size="10" fill="#6b655b" text-anchor="middle">no separate enterprise warehouse:</text>
  <text x="200" y="438" font-size="10" fill="#6b655b" text-anchor="middle">the warehouse IS the stars on the bus</text>
  <text x="200" y="476" font-size="10" fill="#a4391f" text-anchor="middle">★ = one business process, one grain</text>
  <text x="200" y="494" font-size="10" fill="#a4391f" text-anchor="middle">each delivered before the next is built</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 330" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="kim-t kim-d">
  <title id="kim-t">The Kimball bus architecture</title>
  <desc id="kim-d">Three source systems, an orders app, a warehouse system and a returns system, feed a back-room staging area where data is cleaned and conformed but never queried by users. From staging, three business-process star schemas are built one at a time: orders, shipments and returns. All three connect to one shared set of conformed dimensions: date, customer, product and store. There is no separate enterprise warehouse layer; the warehouse is the collection of process stars integrated by the bus of conformed dimensions.</desc>
  <rect x="30" y="40" width="130" height="44" rx="6" fill="#1c1a17"/>
  <text x="95" y="67" font-size="12" fill="#f6f3ec" text-anchor="middle">orders app</text>
  <rect x="30" y="104" width="130" height="44" rx="6" fill="#1c1a17"/>
  <text x="95" y="131" font-size="12" fill="#f6f3ec" text-anchor="middle">WMS</text>
  <rect x="30" y="168" width="130" height="44" rx="6" fill="#1c1a17"/>
  <text x="95" y="195" font-size="12" fill="#f6f3ec" text-anchor="middle">returns system</text>
  <line x1="160" y1="62" x2="220" y2="115" stroke="#cabfac" stroke-width="2"/>
  <line x1="160" y1="126" x2="220" y2="126" stroke="#cabfac" stroke-width="2"/>
  <line x1="160" y1="190" x2="220" y2="140" stroke="#cabfac" stroke-width="2"/>
  <rect x="220" y="90" width="150" height="72" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="295" y="116" font-size="12" fill="#1c1a17" text-anchor="middle">staging</text>
  <text x="295" y="134" font-size="11" fill="#1c1a17" text-anchor="middle">clean + conform</text>
  <text x="295" y="152" font-size="10" fill="#6b655b" text-anchor="middle">back room, not queried</text>
  <line x1="370" y1="110" x2="420" y2="62" stroke="#cabfac" stroke-width="2"/>
  <line x1="370" y1="126" x2="420" y2="126" stroke="#cabfac" stroke-width="2"/>
  <line x1="370" y1="142" x2="420" y2="190" stroke="#cabfac" stroke-width="2"/>
  <rect x="420" y="40" width="160" height="44" rx="6" fill="#c8472b"/>
  <text x="500" y="60" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">orders ★</text>
  <text x="500" y="76" font-size="10" fill="#f6f3ec" text-anchor="middle">built first</text>
  <rect x="420" y="104" width="160" height="44" rx="6" fill="#c8472b"/>
  <text x="500" y="124" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">shipments ★</text>
  <text x="500" y="140" font-size="10" fill="#f6f3ec" text-anchor="middle">built second</text>
  <rect x="420" y="168" width="160" height="44" rx="6" fill="#c8472b"/>
  <text x="500" y="188" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">returns ★</text>
  <text x="500" y="204" font-size="10" fill="#f6f3ec" text-anchor="middle">built third</text>
  <line x1="580" y1="62" x2="630" y2="62" stroke="#1c1a17" stroke-width="2"/>
  <line x1="580" y1="126" x2="630" y2="126" stroke="#1c1a17" stroke-width="2"/>
  <line x1="580" y1="190" x2="630" y2="190" stroke="#1c1a17" stroke-width="2"/>
  <rect x="630" y="40" width="140" height="172" rx="6" fill="#1c1a17"/>
  <text x="700" y="66" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">the bus</text>
  <text x="700" y="84" font-size="10" fill="#8b857a" text-anchor="middle">conformed dims</text>
  <text x="700" y="114" font-size="11" fill="#f6f3ec" text-anchor="middle">dim_date</text>
  <text x="700" y="136" font-size="11" fill="#f6f3ec" text-anchor="middle">dim_customer</text>
  <text x="700" y="158" font-size="11" fill="#f6f3ec" text-anchor="middle">dim_product</text>
  <text x="700" y="180" font-size="11" fill="#f6f3ec" text-anchor="middle">dim_store</text>
  <text x="400" y="266" font-size="12" fill="#6b655b" text-anchor="middle">one business process at a time, each shipped before the next; the shared dimensions make them one warehouse</text>
  <text x="400" y="290" font-size="12" fill="#6b655b" text-anchor="middle">no separate enterprise layer: the warehouse IS the set of stars on the bus</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">The bus architecture: process stars built one at a time, integrated by dimensions they all share.</figcaption>
</figure>

Three things define it. **The back room** — staging, where source data is
extracted, cleaned, deduplicated and conformed — is real and often substantial,
but it isn't a layer anyone queries. **The front room** is a set of
[fact tables](/essays/fact-table-vs-dimension-table/), one per business process,
each at a declared grain. And **the bus** is the set of conformed dimensions
every fact table plugs into, defined once and reused, which is what lets separate
stars behave as one warehouse.

That third point is where most summaries go wrong. Kimball is often described as
"no enterprise data warehouse, just marts". His own definition is different: the
enterprise data warehouse *is* the full collection of process stars, integrated
through conformed dimensions. There's no separate normalized core because the
bus does that job.

## The four-step design process

Every star in a Kimball warehouse is designed with the same four decisions, in
this order:

1. **Select the business process.** An operational activity that generates
   measurements: taking an order, shipping a parcel, receiving a return. Not a
   department, and not a report. "Sales" is a department; "order placement" is a
   process.
2. **Declare the grain.** State exactly what one row means — *one row per order
   line*, *one row per shipment per parcel*. This is the commitment everything
   else follows from, and it's the step most broken fact tables got wrong.
   [Grain gets its own essay](/essays/fact-table-grain/) for that reason.
3. **Identify the dimensions.** Whatever describes the measurement at that grain:
   date, customer, product, store, promotion. Reuse a conformed dimension
   wherever one exists; inventing a private one is how silos start.
4. **Identify the facts.** The numbers true at that grain: quantity, extended
   amount, discount. If a number isn't true at the declared grain, it belongs in
   a different fact table.

Notice what's missing: there's no step that models the enterprise. The enterprise
shows up through step three, one reused dimension at a time.

## The bus matrix: the plan that holds it together

Bottom-up doesn't mean unplanned. Before the first star, Kimball's method draws
an **enterprise bus matrix**: business processes as rows, conformed dimensions as
columns, a mark where a process uses a dimension. For a retailer:

| Business process | Date | Customer | Product | Store | Warehouse | Promotion |
|---|:-:|:-:|:-:|:-:|:-:|:-:|
| Orders | ✓ | ✓ | ✓ | ✓ | | ✓ |
| Shipments | ✓ | ✓ | ✓ | | ✓ | |
| Returns | ✓ | ✓ | ✓ | ✓ | ✓ | |
| Inventory snapshot | ✓ | | ✓ | | ✓ | |
| Support tickets | ✓ | ✓ | ✓ | | | |

Read it in both directions. **Each row is a project**: build orders, ship it,
then build shipments. **Each column is a commitment**: the customer dimension has
to mean the same thing in four separate fact tables, so it gets designed once,
with input from all four, before the first of them ships. The matrix is the whole
enterprise model Kimball asks for, and it fits on one page — which is the point.
It's also the best single document for explaining a warehouse to someone new,
which is a good test of whether yours still matches reality. How each row
gets delivered, from requirements to go-live and round again, is the
[data warehouse lifecycle](/essays/data-warehouse-lifecycle/).

## A worked example

Take the first two rows. Orders ships first: grain, one row per order line.

```sql
-- Conformed dimensions: designed once, for every row of the matrix that uses them
CREATE TABLE dim_customer (
  customer_key   BIGINT PRIMARY KEY,   -- surrogate key, not any source system's ID
  customer_id    TEXT,                 -- natural key, kept for lineage
  customer_name  TEXT,
  segment        TEXT,
  region         TEXT
);
CREATE TABLE dim_product (
  product_key    BIGINT PRIMARY KEY,
  sku            TEXT,
  category       TEXT,
  brand          TEXT
);

-- Row 1 of the bus matrix. Grain: one row per order line.
CREATE TABLE fact_order_line (
  date_key       INT    REFERENCES dim_date,
  customer_key   BIGINT REFERENCES dim_customer,
  product_key    BIGINT REFERENCES dim_product,
  store_key      INT    REFERENCES dim_store,
  promotion_key  INT    REFERENCES dim_promotion,
  order_number   TEXT,                 -- degenerate dimension
  quantity       INT,
  extended_amount DECIMAL(12,2),
  discount_amount DECIMAL(12,2)
);
```

The keys are [surrogate keys](/essays/surrogate-keys-vs-natural-keys/), and the
date key points at a [date dimension](/essays/date-dimension-table/) — both
standard Kimball moves. Analysts can use this the week it lands.

Months later, shipments arrives as row two, at its own grain (one row per
shipped line), **reusing** `dim_customer`, `dim_product` and `dim_date` rather
than defining its own. That reuse is what makes the payoff query possible —
comparing two processes that were built separately:

```sql
-- Drill-across: aggregate each fact to the shared grain FIRST, then join.
WITH ordered AS (
  SELECT d.month, p.category, SUM(f.quantity) AS units_ordered
  FROM fact_order_line f
  JOIN dim_date d    ON d.date_key = f.date_key
  JOIN dim_product p ON p.product_key = f.product_key
  GROUP BY 1, 2
), shipped AS (
  SELECT d.month, p.category, SUM(f.quantity) AS units_shipped
  FROM fact_shipment_line f
  JOIN dim_date d    ON d.date_key = f.ship_date_key
  JOIN dim_product p ON p.product_key = f.product_key
  GROUP BY 1, 2
)
SELECT o.month, o.category, units_ordered, units_shipped,
       units_ordered - units_shipped AS backlog
FROM ordered o
JOIN shipped s USING (month, category);
```

Two fact tables, never joined to each other directly, compared truthfully
because `category` and `month` mean the same thing in both. Join the two fact
tables directly and you get fan-out — the classic
[drill-across mistake](/essays/conformed-dimensions/). Had shipments invented its
own product dimension with a slightly different category list, the query would
still run and still return numbers. They'd just be wrong, quietly.

## Data marts: dependent, independent, and Kimball's

"Data mart" means different things in the two camps, and most confusion about
Inmon-style vs Kimball-style marts comes from that.

- **Dependent data marts** are Inmon's: derived from the central enterprise
  warehouse, so every mart agrees by construction. The integration happened
  upstream, once.
- **Independent data marts** are built straight from source systems, each with
  its own private dimensions. Each one is quick to build, and together they
  produce the departmental silos where finance and sales report different
  revenue. **Both Kimball and Inmon reject them.**
- **Kimball's process marts** sit between the two. They're built from the sources
  (through the back room) like independent marts, so they deliver quickly. They
  agree with each other like dependent marts, because they share conformed
  dimensions. Remove the conformed dimensions and a Kimball warehouse degrades
  into a set of independent marts — which is why critics who've only seen that
  failure think it's what Kimball recommended.

Kimball's later writing mostly dropped "data mart" for exactly this reason,
preferring "business process dimensional model", since the term had come to
suggest the stovepipe he was arguing against.

## Trade-offs, honestly

**What the method buys:** value in weeks rather than quarters, models analysts
and BI tools understand without training, an incremental plan where each row of
the matrix pays for itself, and integration that grows with the warehouse rather
than ahead of it.

**What it costs:** integration is a discipline rather than a structure. Nothing
in the architecture stops a team from shipping a star with a private customer
dimension under deadline pressure, and once two or three have done it the bus is
gone. Conformed dimensions need an owner with the authority to say no — the
[org-chart problem](/essays/data-quality-problems-are-org-chart-problems/) in a
different form. And because the stars are shaped for questions, a large change
in source systems or business definitions can ripple through several fact tables
at once, where an Inmon core would absorb it in one place.

## Where it stands today

Kimball's front room won. Open almost any modern analytics stack and the layer
people query is a set of dimensional models organised by business process with
shared dimensions: the marts layer in a dbt project, the gold layer of a
[medallion lakehouse](/essays/the-medallion-architecture-reconsidered/), the
tables behind a [semantic layer](/essays/what-is-a-semantic-layer/). Even the
[one-big-table](/essays/one-big-table-vs-star-schema/) pattern is usually a
star flattened at the last step, with the dimensions still conformed underneath.

The back room is where practice moved on. Integration and history now often live
in a separate raw or [data vault](/essays/data-vault-vs-dimensional-modeling/)
layer underneath the stars, which is closer to Inmon's instinct than Kimball's.
So the typical 2026 platform is Kimball where people query and something more
Inmon-shaped where data lands. The methods that once looked like rivals turned
out to be answers for different layers.

The original sources remain the best reading: *The Data Warehouse Toolkit*,
first published in 1996 and in its third edition since 2013, and the Kimball
Group's
[dimensional modeling techniques](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/),
still online and free more than a decade after the group retired. Start with the bus
matrix and the four-step process; most of the rest follows from them.
