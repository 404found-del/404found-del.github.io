---
last_modified_at: 2026-11-26
title: "Data Mart"
description: "A data mart is a subject- or process-focused slice of a data warehouse. Dependent marts derive from a central warehouse; independent marts stand alone."
essay: the-kimball-methodology
related_terms:
  - data-warehouse
  - star-schema
  - conformed-dimension
---

A **data mart** is a subset of a [data warehouse](/glossary/data-warehouse/)
focused on one subject area or business process — sales, finance, shipments —
and usually modelled as a [star schema](/glossary/star-schema/) so analysts can
query it directly.

What matters is where a mart gets its consistency. A **dependent** data mart is
derived from a central enterprise warehouse, the
[Inmon pattern](/essays/the-inmon-methodology/), so every mart agrees by
construction. An **independent** data mart is built straight from sources with
its own private dimensions, which is how departments end up reporting different
revenue; both Inmon and Kimball reject it. A
[Kimball](/essays/the-kimball-methodology/) process mart is built from sources
but shares [conformed dimensions](/glossary/conformed-dimension/) with every
other mart, so the marts together *are* the warehouse.
