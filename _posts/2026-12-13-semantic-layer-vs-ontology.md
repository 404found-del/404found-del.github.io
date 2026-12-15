---
title: "Semantic Layer vs Ontology: The Number vs the Meaning"
kicker: "Field Notes"
topic: "Architecture"
description: "A semantic layer tells you how a number is computed; an ontology tells you what a thing is and how it relates. Where they overlap, and which you need first."
date: 2026-12-13 11:00:00 +0530
last_modified_at: 2026-12-13
faq:
  - q: "What is the difference between a semantic layer and an ontology?"
    a: "A semantic layer defines how business numbers are computed — metrics, dimensions and the joins between tables — so every tool returns the same revenue. An ontology defines what things are and how they relate — customers, products, suppliers, and the rules connecting them — in a formal model a machine can reason over. The semantic layer's output is a number; the ontology's output is meaning: which entities exist, how they connect, and what follows from that."
  - q: "Is a semantic layer a kind of ontology?"
    a: "It's a narrow, practical cousin. Both declare business concepts once, outside any single application. But a semantic layer only models what it needs to aggregate: measures, dimensions and join paths. An ontology models entities and relationships for their own sake, usually with formal semantics such as OWL classes and properties, so it can answer questions that aren't aggregations. Vendors increasingly use the words interchangeably, which is part of the confusion."
  - q: "Do I need both a semantic layer and an ontology?"
    a: "Most organisations need the semantic layer first, because inconsistent metrics are the problem they actually have. An ontology earns its cost when relationships matter as much as numbers — supply chains, regulatory lineage, entity resolution across many systems — or when AI agents need to reason about what things are rather than just retrieve a figure. Building an ontology before you can agree on what revenue means usually fails."
  - q: "Why are ontologies trending again in 2026?"
    a: "Because AI agents need context, not just tables. Microsoft's Fabric IQ adds an ontology on top of Power BI semantic models, though the ontology item was still in preview as of August 2026. At the same time the semantic layer itself is being standardised: the Open Semantic Interchange specification, now Apache Ossie in the Apache Incubator, describes datasets, metrics, dimensions and relationships in a vendor-neutral format."
  - q: "What is Apache Ossie or Open Semantic Interchange?"
    a: "Open Semantic Interchange (OSI) is a vendor-neutral specification for semantic-layer definitions — datasets, metrics, dimensions and relationships — so a metric defined in one tool can be read by another. Snowflake published the first version under Apache 2.0 in January 2026, and the project entered the Apache Incubator in 2026 as Apache Ossie. dbt Labs relicensed MetricFlow, the engine behind its semantic layer, to Apache 2.0 in October 2025 in support of it."
  - q: "Can a knowledge graph replace a semantic layer?"
    a: "Not for metrics. A knowledge graph, usually an ontology plus instance data, is good at traversal — which suppliers feed which products bought by which customers — and poor at governed aggregation over billions of rows. A semantic layer is the reverse. In practice they sit side by side: the graph says what is connected to what; the semantic layer says how much."
  - q: "What is a context layer?"
    a: "A marketing term, mostly, for whatever gives an AI agent enough meaning to use your data correctly — usually some combination of semantic-layer metrics, ontology-style entity definitions, catalog metadata and documentation. It is not a separate architecture component yet; ask what it actually contains before buying one."
---

Both get described as "the layer that tells you what your data means", which is
why they get confused. They answer different questions. **A semantic layer
answers *how is this number computed?* — revenue, active users, churn — so every
tool gets the same figure. An ontology answers *what is this thing, and how does
it relate to everything else?* — so a person or a machine can reason about the
business, not just measure it.** One produces numbers. The other produces
meaning.

That distinction has stopped being academic. Microsoft now ships an ontology on
top of its semantic models, the semantic layer is being standardised as an
Apache project, and every vendor pitching AI agents is selling a "context layer"
that's some mixture of the two. This essay is the head-to-head. The
background is in [what a semantic layer is](/essays/what-is-a-semantic-layer/)
and [ontology vs data model](/essays/ontology-vs-data-model/).

## Semantic layer vs ontology, side by side

| | Semantic layer | Ontology |
|---|---|---|
| **Question it answers** | How is this number computed? | What is this, and how does it relate? |
| **Building blocks** | Metrics, dimensions, join paths | Classes, properties, relationships, rules |
| **Output** | A governed number | Entities, connections, inferences |
| **Typical formats** | dbt MetricFlow YAML, LookML, Cube, Snowflake semantic views, OSI | OWL, RDF, SHACL; vendor ontologies |
| **Who consumes it** | BI tools, notebooks, AI asking "how much" | Agents, search, integration, AI asking "what and why" |
| **Scope** | What needs aggregating | Everything that matters to the business |
| **Sits on** | Warehouse or lakehouse tables | Any source; often a knowledge graph |
| **Fails by** | Metrics drifting back into dashboards | Becoming a modelling project nobody uses |

## The same concept, twice

Take "customer". Here's how each layer declares it.

A semantic layer declares it as something to **group by and count**:

```yaml
# Semantic layer: customer exists so revenue can be sliced by it
semantic_models:
  - name: orders
    model: ref('fct_orders')
    entities:
      - name: customer
        type: foreign
        expr: customer_id
    dimensions:
      - name: customer_segment
        type: categorical
    measures:
      - name: revenue
        agg: sum
        expr: net_amount
metrics:
  - name: revenue
    type: simple
    type_params:
      measure: revenue
```

An ontology declares it as something that **exists and has relationships**:

```turtle
# Ontology: customer exists, and here is what it is connected to
:Customer      a owl:Class .
:Supplier      a owl:Class .
:Product       a owl:Class .
:purchased     a owl:ObjectProperty ; rdfs:domain :Customer ; rdfs:range :Product .
:suppliedBy    a owl:ObjectProperty ; rdfs:domain :Product  ; rdfs:range :Supplier .
:KeyAccount    rdfs:subClassOf :Customer .
```

The first lets you ask *what was revenue last quarter by customer segment?* and
get the same answer in every tool. It cannot tell you *which key accounts are
exposed if supplier S fails*, because nothing in it models suppliers, or the
path from a supplier through products to customers, or what a key account is.
The second can answer that — it's a traversal — and it can't tell you revenue
without being bolted to something that aggregates.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 600" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="slo-mt slo-md">
  <title id="slo-mt">Semantic layer and ontology answer different questions</title>
  <desc id="slo-md">Two paths from a question to an answer. The semantic layer takes a question like revenue last quarter by region, applies metric definitions, dimensions and join paths over warehouse tables, and returns one governed number. The ontology takes a question like which key accounts are exposed if a supplier fails, applies classes, relationships and rules, traverses from supplier to products to customers, and returns a set of connected entities. Both declare business concepts once; one aggregates, the other connects.</desc>
  <text x="200" y="24" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Semantic layer: how much?</text>
  <rect x="30" y="38" width="340" height="40" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="63" font-size="11" fill="#1c1a17" text-anchor="middle">"revenue last quarter by region?"</text>
  <line x1="200" y1="78" x2="200" y2="98" stroke="#cabfac" stroke-width="2"/>
  <rect x="30" y="98" width="340" height="54" rx="6" fill="#1c1a17"/>
  <text x="200" y="121" font-size="11" fill="#f6f3ec" text-anchor="middle">metrics · dimensions · joins</text>
  <text x="200" y="140" font-size="10" fill="#8b857a" text-anchor="middle">over warehouse tables</text>
  <line x1="200" y1="152" x2="200" y2="172" stroke="#cabfac" stroke-width="2"/>
  <rect x="110" y="172" width="180" height="40" rx="6" fill="#c8472b"/>
  <text x="200" y="197" font-size="12" fill="#f6f3ec" text-anchor="middle" font-weight="700">one number</text>
  <line x1="20" y1="248" x2="380" y2="248" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <text x="200" y="284" font-size="12" fill="#1c1a17" text-anchor="middle" font-weight="700">Ontology: what, and how connected?</text>
  <rect x="30" y="298" width="340" height="40" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="323" font-size="11" fill="#1c1a17" text-anchor="middle">"key accounts exposed if S fails?"</text>
  <line x1="200" y1="338" x2="200" y2="358" stroke="#cabfac" stroke-width="2"/>
  <rect x="30" y="358" width="340" height="54" rx="6" fill="#1c1a17"/>
  <text x="200" y="381" font-size="11" fill="#f6f3ec" text-anchor="middle">classes · relationships · rules</text>
  <text x="200" y="400" font-size="10" fill="#8b857a" text-anchor="middle">supplier → product → customer</text>
  <line x1="200" y1="412" x2="200" y2="432" stroke="#cabfac" stroke-width="2"/>
  <circle cx="140" cy="462" r="16" fill="#c8472b"/>
  <circle cx="200" cy="462" r="16" fill="#c8472b"/>
  <circle cx="260" cy="462" r="16" fill="#c8472b"/>
  <line x1="156" y1="462" x2="184" y2="462" stroke="#a4391f" stroke-width="2"/>
  <line x1="216" y1="462" x2="244" y2="462" stroke="#a4391f" stroke-width="2"/>
  <text x="200" y="502" font-size="12" fill="#a4391f" text-anchor="middle" font-weight="700">connected entities</text>
  <text x="200" y="548" font-size="10" fill="#6b655b" text-anchor="middle">both declare concepts once;</text>
  <text x="200" y="566" font-size="10" fill="#6b655b" text-anchor="middle">one aggregates, the other connects</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 330" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="slo-t slo-d">
  <title id="slo-t">Semantic layer and ontology answer different questions</title>
  <desc id="slo-d">Two paths from a question to an answer. The semantic layer takes a question like revenue last quarter by region, applies metric definitions, dimensions and join paths over warehouse tables, and returns one governed number. The ontology takes a question like which key accounts are exposed if a supplier fails, applies classes, relationships and rules, traverses from supplier to products to customers, and returns a set of connected entities. Both declare business concepts once; one aggregates, the other connects.</desc>
  <text x="200" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Semantic layer: how much?</text>
  <text x="600" y="26" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Ontology: what, and how connected?</text>
  <rect x="40" y="44" width="320" height="42" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="70" font-size="12" fill="#1c1a17" text-anchor="middle">"revenue last quarter by region?"</text>
  <line x1="200" y1="86" x2="200" y2="110" stroke="#cabfac" stroke-width="2"/>
  <rect x="40" y="110" width="320" height="58" rx="6" fill="#1c1a17"/>
  <text x="200" y="134" font-size="12" fill="#f6f3ec" text-anchor="middle">metrics · dimensions · joins</text>
  <text x="200" y="154" font-size="11" fill="#8b857a" text-anchor="middle">over warehouse tables</text>
  <line x1="200" y1="168" x2="200" y2="192" stroke="#cabfac" stroke-width="2"/>
  <rect x="110" y="192" width="180" height="44" rx="6" fill="#c8472b"/>
  <text x="200" y="219" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">one number</text>
  <line x1="400" y1="40" x2="400" y2="250" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 4"/>
  <rect x="440" y="44" width="320" height="42" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="600" y="70" font-size="12" fill="#1c1a17" text-anchor="middle">"key accounts exposed if S fails?"</text>
  <line x1="600" y1="86" x2="600" y2="110" stroke="#cabfac" stroke-width="2"/>
  <rect x="440" y="110" width="320" height="58" rx="6" fill="#1c1a17"/>
  <text x="600" y="134" font-size="12" fill="#f6f3ec" text-anchor="middle">classes · relationships · rules</text>
  <text x="600" y="154" font-size="11" fill="#8b857a" text-anchor="middle">supplier → product → customer</text>
  <line x1="600" y1="168" x2="600" y2="192" stroke="#cabfac" stroke-width="2"/>
  <circle cx="540" cy="214" r="17" fill="#c8472b"/>
  <circle cx="600" cy="214" r="17" fill="#c8472b"/>
  <circle cx="660" cy="214" r="17" fill="#c8472b"/>
  <line x1="557" y1="214" x2="583" y2="214" stroke="#a4391f" stroke-width="2"/>
  <line x1="617" y1="214" x2="643" y2="214" stroke="#a4391f" stroke-width="2"/>
  <text x="600" y="256" font-size="12" fill="#a4391f" text-anchor="middle" font-weight="700">connected entities</text>
  <text x="400" y="300" font-size="12" fill="#6b655b" text-anchor="middle">both declare business concepts once, outside any one application; one aggregates, the other connects</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">Same concepts, different jobs. The semantic layer's answer is a figure; the ontology's is a set of things and how they connect.</figcaption>
</figure>

## Where they genuinely overlap

They share one move, and it's the important one: **declaring a business concept
once, outside any single application.** Before a semantic layer, "active user"
lived in every dashboard's SQL. Before an ontology, "customer" lived in every
system's schema. Both exist to pull that definition out and govern it centrally.
That's why they get confused, and why the work of agreeing on the definitions —
the [organisational part](/essays/data-quality-problems-are-org-chart-problems/)
— is the same work either way.

They're also drifting towards each other. A semantic layer needs to know how
tables join, which is a thin model of relationships. The
[Open Semantic Interchange](https://www.snowflake.com/en/blog/open-semantic-interchanges-specs-finalized/)
specification, now in the Apache Incubator as
[Apache Ossie](https://ossie.apache.org/), describes datasets, metrics,
dimensions *and relationships* in a vendor-neutral format. Going the other way,
Microsoft's [Fabric IQ](https://learn.microsoft.com/en-us/fabric/iq/overview)
proposes an ontology by inspecting existing Power BI semantic models; the
ontology item was still in preview as of August 2026. The convergence is real.
It hasn't made them the same thing.

## Where they don't

**Formality.** A semantic layer's definitions are instructions for generating
SQL. An ontology's are statements a reasoner can draw conclusions from: if every
`KeyAccount` is a `Customer`, a question about customers covers key accounts
without anyone writing that rule into a query. That's what OWL is for, and why
[validation is a separate job](/essays/ontology-vs-data-model/) (SHACL).

**Scope.** A semantic layer models what needs aggregating and stops. Suppliers
that never appear in a metric don't exist to it. An ontology models what matters
to the business whether or not anyone sums it, which is its strength and also
how ontology projects turn into multi-year modelling efforts.

**Execution.** A semantic layer compiles to SQL and runs on the
[warehouse or lakehouse](/essays/data-warehouse-vs-data-lake-vs-lakehouse/) you
already have, at warehouse scale. Ontology questions are usually traversals, and
traversals are what [knowledge graphs](/essays/knowledge-graph-vs-data-warehouse/)
are for; running them as SQL joins works until the path gets long.

## The AI-agent argument, honestly

The reason this comparison is trending is agents. An agent asked "what was
revenue last quarter?" should not write its own SQL against raw tables and
guess; it should call a governed metric. That's a semantic-layer job, and it's
the cheapest, most reliable improvement most teams can make to an AI assistant
over their data.

An agent asked "why did revenue drop in the north-east?" needs more: which
products sell there, which suppliers feed them, which of those had a delay. That
needs relationships, and relationships are what ontologies and graphs hold.
**Agents need both — but the semantic layer first, because an agent that can
explain a number it computed wrongly is worse than one that can't explain at
all.**

Be wary of the "context layer" pitch. It's a useful phrase for the sum of what
an agent needs — metric definitions, entity definitions, catalog metadata,
documentation — and a meaningless one as a product category. Ask what's
actually in it.

## The decision rule

```text
Different tools and teams report different numbers for the same metric?
   → Semantic layer. This is the common problem, and the cheap fix.
     Prefer one that can export to the OSI / Apache Ossie format.

Questions are about relationships, not totals — exposure, impact,
lineage across systems, "what is connected to what"?
   → Ontology, usually with a knowledge graph to run it on.

Building an AI assistant over your data?
   → Semantic layer first, so it computes numbers correctly.
     Add ontology-style entity definitions when it needs to explain them.

Haven't agreed what "revenue" means yet?
   → Neither tool will fix that. Start with the definitions;
     both layers are only places to keep them.
```

The mistake to avoid runs in both directions. Teams that need consistent
metrics buy a knowledge graph platform and spend a year modelling suppliers.
Teams that need to reason about relationships keep adding joins to a semantic
layer until it's an unreadable ontology written in YAML. Pick by the question
you're actually being asked — *how much*, or *what and why* — and you'll pick
right.
