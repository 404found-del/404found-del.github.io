---
title: "The Data Warehouse Lifecycle: Every Phase, and Where Projects Fail"
kicker: "Field Notes"
topic: "Architecture"
description: "The data warehouse lifecycle is a loop: plan, requirements, design, build, test, deploy, operate, grow. Each phase, the Kimball Lifecycle, and where projects fail."
date: 2026-12-31 09:00:00 +0530
last_modified_at: 2026-12-31
image: /assets/og/data-warehouse-lifecycle.png
faq:
  - q: "What is the data warehouse lifecycle?"
    a: "The data warehouse lifecycle is the repeating sequence of phases used to plan, build, release and run a data warehouse: planning, business requirements, design, build, testing, deployment, operation, and growth. The important word is repeating. A well-run warehouse is delivered one business process at a time, so the lifecycle runs once per process, and each turn starts from the same plan of shared dimensions, the bus matrix, so that the pieces fit together."
  - q: "What are the phases of the data warehouse lifecycle?"
    a: "Eight is the usual cut. Plan: scope one business process and name an owner. Requirements: find out what people decide and measure, not what tables they want. Design: the dimensional model and the technical architecture. Build: pipelines and the first reports. Test: reconcile to the source system. Deploy: release, document and train. Operate: monitor freshness, quality and cost. Grow: pick the next business process and go round again."
  - q: "What is the Kimball Lifecycle?"
    a: "The Kimball Lifecycle is the Kimball Group's delivery method for data warehouses, described in The Data Warehouse Lifecycle Toolkit. It starts with program and project planning and business requirements definition, then splits into three parallel tracks: technology (architecture design, then product selection and installation), data (dimensional modeling, then physical design, then ETL design and development), and BI applications (design, then development). The tracks converge at deployment, followed by maintenance and growth back into planning, with project management running throughout."
  - q: "How is the data warehouse lifecycle different from the SDLC?"
    a: "The software development lifecycle builds an application whose requirements come from its users. A warehouse's requirements come from its users too, but its inputs come from systems it does not control, so two phases weigh far more: source analysis inside design, and reconciliation inside testing. The other difference is the unit of iteration. Agile software iterates on features; a warehouse iterates on business processes, and the bus matrix plays the role of the product backlog."
  - q: "Is the data warehouse lifecycle still relevant with cloud warehouses and dbt?"
    a: "Yes, because the cloud removed the slow parts of the technology track, not the reasons projects fail. Product selection and hardware sizing shrank from months to days, and dbt turned ETL development and testing into code with version control. Requirements, conformed design, reconciliation and ownership are unchanged, and they are where most warehouse projects fail. The lifecycle got faster to run, which makes running it in small iterations easier, not optional."
  - q: "Why do data warehouse projects fail?"
    a: "Usually for lifecycle reasons rather than technology reasons. The common ones: scoping the whole enterprise at once so nothing ships for a year; gathering requirements as a list of requested tables instead of decisions; skipping reconciliation so the first numbers disagree with finance and trust never recovers; and treating deployment as the finish line, with no owner for freshness, quality and change afterwards. Each maps to a phase that was skipped or compressed."
  - q: "Where does testing happen in the data warehouse lifecycle?"
    a: "Everywhere, but the decisive test is reconciliation before deployment: the warehouse total for a measure, over a period, must match the source system or the finance figure for the same period, or the difference must be explained. Unit-style data tests on keys, nulls and relationships run during build and in every later change. Monitoring for freshness and volume continues in operation. A warehouse that has never been reconciled to a number the business already trusts has not been tested."
---

The **data warehouse lifecycle** is the sequence of phases a warehouse goes
through from first idea to daily use: **plan, gather requirements, design,
build, test, deploy, operate, and grow**. Most explanations draw it as a line.
It is a loop. A warehouse that works is delivered one
**business process** at a time (orders, then shipments, then returns), and the
lifecycle runs once for each, every turn starting from the same plan of shared
dimensions so the pieces fit. Draw it as a line and you get the project that
spends a year on design and ships nothing; draw it as a loop and you get one
that ships in weeks and keeps shipping. This essay covers each phase, the
[Kimball](/essays/the-kimball-methodology/) Lifecycle it descends from, what
the phases look like with a 2026 toolchain, and the failure each phase exists
to prevent.

## The phases at a glance

Every lifecycle model cuts the work slightly differently. This is the cut that
survives contact with real projects: eight phases, each with one question it
must answer and one deliverable that proves it did.

| Phase | The question it answers | Deliverable | Typical failure |
|---|---|---|---|
| **1. Plan** | Which one business process first, and who owns it? | Scope, sponsor, success measure | Scoping the whole enterprise |
| **2. Requirements** | What do people decide, and what do they measure to decide it? | A bus matrix row; key questions | A list of requested tables |
| **3. Design** | What is the grain, which dimensions, and where does it run? | Dimensional model; architecture | Modelling the source, not the process |
| **4. Build** | Can the data be loaded repeatably and shown to users? | Pipelines, tests, first reports | Pipelines that are not idempotent |
| **5. Test** | Do the numbers match what the business already trusts? | A signed reconciliation | Skipping it; first numbers disagree |
| **6. Deploy** | Can people find, understand and use it? | Release, docs, training | Launch with no adoption plan |
| **7. Operate** | Is it fresh, correct and affordable today? | Monitoring, ownership, SLAs | No owner after go-live |
| **8. Grow** | Which process next, reusing which dimensions? | Next bus matrix row | A new silo with private dimensions |

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 670" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl1m-t dwl1m-d">
  <title id="dwl1m-t">The data warehouse lifecycle as a loop</title>
  <desc id="dwl1m-d">Eight phases arranged in a loop: plan, which scopes one business process; requirements, which adds a row to the bus matrix; design of the dimensional model and architecture; build of pipelines and BI; test, which reconciles results to the source; deploy, which releases and trains users; operate, which monitors and assigns an owner; and grow, which picks the next business process and starts the loop again. The centre reads: one business process per turn.</desc>
  <defs><marker id="dwl1m-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl1m-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <rect x="60" y="24" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="48" font-size="10" fill="#a4391f" text-anchor="start">01</text>
  <text x="220" y="49" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Plan</text>
  <text x="220" y="68" font-size="10" fill="#56514a" text-anchor="middle">scope one process</text>
  <line x1="220" y1="83" x2="220" y2="94" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="96" width="320" height="58" rx="6" fill="#c8472b"/>
  <text x="80" y="120" font-size="10" fill="#f6f3ec" text-anchor="start">02</text>
  <text x="220" y="121" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">Requirements</text>
  <text x="220" y="140" font-size="10" fill="#f6f3ec" text-anchor="middle">bus matrix row</text>
  <line x1="220" y1="155" x2="220" y2="166" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="168" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="192" font-size="10" fill="#a4391f" text-anchor="start">03</text>
  <text x="220" y="193" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Design</text>
  <text x="220" y="212" font-size="10" fill="#56514a" text-anchor="middle">model + architecture</text>
  <line x1="220" y1="227" x2="220" y2="238" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="240" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="264" font-size="10" fill="#a4391f" text-anchor="start">04</text>
  <text x="220" y="265" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Build</text>
  <text x="220" y="284" font-size="10" fill="#56514a" text-anchor="middle">pipelines + BI</text>
  <line x1="220" y1="299" x2="220" y2="310" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="312" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="336" font-size="10" fill="#a4391f" text-anchor="start">05</text>
  <text x="220" y="337" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Test</text>
  <text x="220" y="356" font-size="10" fill="#56514a" text-anchor="middle">reconcile to source</text>
  <line x1="220" y1="371" x2="220" y2="382" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="384" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="408" font-size="10" fill="#a4391f" text-anchor="start">06</text>
  <text x="220" y="409" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Deploy</text>
  <text x="220" y="428" font-size="10" fill="#56514a" text-anchor="middle">release + train</text>
  <line x1="220" y1="443" x2="220" y2="454" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="456" width="320" height="58" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="480" font-size="10" fill="#a4391f" text-anchor="start">07</text>
  <text x="220" y="481" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Operate</text>
  <text x="220" y="500" font-size="10" fill="#56514a" text-anchor="middle">monitor + own</text>
  <line x1="220" y1="515" x2="220" y2="526" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1m-ar)"/>
  <rect x="60" y="528" width="320" height="58" rx="6" fill="#1c1a17"/>
  <text x="80" y="552" font-size="10" fill="#f6f3ec" text-anchor="start">08</text>
  <text x="220" y="553" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">Grow</text>
  <text x="220" y="572" font-size="10" fill="#f6f3ec" text-anchor="middle">next process</text>
  <path d="M60,557 L30,557 L30,53 L56,53" fill="none" stroke="#c8472b" stroke-width="2" marker-end="url(#dwl1m-ara)"/>
  <text x="200" y="630" font-size="11" fill="#a4391f" text-anchor="middle">one business process per turn</text>
  <text x="200" y="650" font-size="10" fill="#6b655b" text-anchor="middle">the loop is the method</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 430" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl1-t dwl1-d">
  <title id="dwl1-t">The data warehouse lifecycle as a loop</title>
  <desc id="dwl1-d">Eight phases arranged in a loop: plan, which scopes one business process; requirements, which adds a row to the bus matrix; design of the dimensional model and architecture; build of pipelines and BI; test, which reconciles results to the source; deploy, which releases and trains users; operate, which monitors and assigns an owner; and grow, which picks the next business process and starts the loop again. The centre reads: one business process per turn.</desc>
  <defs><marker id="dwl1-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl1-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <ellipse cx="400" cy="212" rx="300" ry="158" fill="none" stroke="#ddd6c8" stroke-width="1.5" stroke-dasharray="4 5"/>
  <path d="M477.6,59.4 A300,158 0 0 1 550.0,75.2" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M659.8,133.0 A300,158 0 0 1 689.8,171.1" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M689.8,252.9 A300,158 0 0 1 659.8,291.0" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M550.0,348.8 A300,158 0 0 1 477.6,364.6" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M322.4,364.6 A300,158 0 0 1 250.0,348.8" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M140.2,291.0 A300,158 0 0 1 110.2,252.9" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M110.2,171.1 A300,158 0 0 1 140.2,133.0" fill="none" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl1-ar)"/>
  <path d="M250.0,75.2 A300,158 0 0 1 322.4,59.4" fill="none" stroke="#c8472b" stroke-width="2" marker-end="url(#dwl1-ara)"/>
  <rect x="322" y="29" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="334" y="49" font-size="10" fill="#a4391f" text-anchor="start">01</text>
  <text x="410" y="50" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Plan</text>
  <text x="410" y="67" font-size="10" fill="#56514a" text-anchor="middle">scope one process</text>
  <rect x="534" y="75" width="156" height="50" rx="6" fill="#c8472b"/>
  <text x="546" y="95" font-size="10" fill="#f6f3ec" text-anchor="start">02</text>
  <text x="622" y="96" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">Requirements</text>
  <text x="622" y="113" font-size="10" fill="#f6f3ec" text-anchor="middle">bus matrix row</text>
  <rect x="622" y="187" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="634" y="207" font-size="10" fill="#a4391f" text-anchor="start">03</text>
  <text x="710" y="208" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Design</text>
  <text x="710" y="225" font-size="10" fill="#56514a" text-anchor="middle">model + architecture</text>
  <rect x="534" y="299" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="546" y="319" font-size="10" fill="#a4391f" text-anchor="start">04</text>
  <text x="622" y="320" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Build</text>
  <text x="622" y="337" font-size="10" fill="#56514a" text-anchor="middle">pipelines + BI</text>
  <rect x="322" y="345" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="334" y="365" font-size="10" fill="#a4391f" text-anchor="start">05</text>
  <text x="410" y="366" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Test</text>
  <text x="410" y="383" font-size="10" fill="#56514a" text-anchor="middle">reconcile to source</text>
  <rect x="110" y="299" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="122" y="319" font-size="10" fill="#a4391f" text-anchor="start">06</text>
  <text x="198" y="320" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Deploy</text>
  <text x="198" y="337" font-size="10" fill="#56514a" text-anchor="middle">release + train</text>
  <rect x="22" y="187" width="156" height="50" rx="6" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="34" y="207" font-size="10" fill="#a4391f" text-anchor="start">07</text>
  <text x="110" y="208" font-size="13" fill="#1c1a17" text-anchor="middle" font-weight="700">Operate</text>
  <text x="110" y="225" font-size="10" fill="#56514a" text-anchor="middle">monitor + own</text>
  <rect x="110" y="75" width="156" height="50" rx="6" fill="#1c1a17"/>
  <text x="122" y="95" font-size="10" fill="#f6f3ec" text-anchor="start">08</text>
  <text x="198" y="96" font-size="13" fill="#f6f3ec" text-anchor="middle" font-weight="700">Grow</text>
  <text x="198" y="113" font-size="10" fill="#f6f3ec" text-anchor="middle">next process</text>
  <text x="400" y="194" font-size="15" fill="#1c1a17" text-anchor="middle" font-weight="700">the data warehouse lifecycle</text>
  <text x="400" y="216" font-size="12" fill="#a4391f" text-anchor="middle">one business process per turn</text>
  <text x="400" y="236" font-size="10" fill="#6b655b" text-anchor="middle">the loop is the method, not the diagram</text>
  <text x="400" y="422" font-size="11" fill="#6b655b" text-anchor="middle">each turn ships one process end to end to real users; the next turn starts from the bus matrix</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">The lifecycle is a loop: each turn delivers one business process end to end, and the next turn starts from the bus matrix.</figcaption>
</figure>

The loop matters more than the boxes. Phase 8 does not start a new project; it
starts the next turn of the same one, and the thing that carries over between
turns is the set of **[conformed dimensions](/essays/conformed-dimensions/)**:
the date, customer and product tables every process shares. That is what makes
the third process cheaper than the first, and what turns a sequence of
[data marts](/glossary/data-mart/) into a warehouse.

## Where the lifecycle comes from: the Kimball Lifecycle

The best-documented version is the **Kimball Lifecycle**, developed by Ralph
Kimball and colleagues from the 1980s onward and set out in *The Data
Warehouse Lifecycle Toolkit* (first edition 1998, second 2008). Its
distinctive shape is a fork: after requirements, the work splits into three
tracks that run in parallel and only converge at deployment.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 700" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl2m-t dwl2m-d">
  <title id="dwl2m-t">The Kimball Lifecycle roadmap</title>
  <desc id="dwl2m-d">Program and project planning leads to business requirements definition, which splits into three concurrent tracks. The technology track runs from technical architecture design to product selection and installation. The data track runs from dimensional modeling to physical design to ETL design and development. The business intelligence track runs from BI application design to BI application development. The three tracks converge at deployment, followed by maintenance, and a growth arrow returns to planning for the next iteration. Program and project management spans the whole lifecycle.</desc>
  <defs><marker id="dwl2m-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl2m-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <rect x="30" y="30" width="340" height="44" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="56" font-size="11" fill="#1c1a17" text-anchor="middle">Program / project planning</text>
  <line x1="200" y1="75" x2="200" y2="86" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <rect x="30" y="88" width="340" height="44" rx="5" fill="#1c1a17"/>
  <text x="200" y="114" font-size="11" fill="#f6f3ec" text-anchor="middle">Business requirements definition</text>
  <line x1="200" y1="133" x2="200" y2="144" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <text x="30" y="158" font-size="10" fill="#6b655b" text-anchor="start">TECHNOLOGY TRACK</text>
  <rect x="30" y="164" width="340" height="76" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="198" font-size="11" fill="#1c1a17" text-anchor="middle">Technical architecture design</text>
  <text x="200" y="214" font-size="11" fill="#1c1a17" text-anchor="middle">then product selection &amp; installation</text>
  <line x1="200" y1="241" x2="200" y2="252" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <text x="30" y="266" font-size="10" fill="#a4391f" text-anchor="start">DATA TRACK</text>
  <rect x="30" y="272" width="340" height="92" rx="5" fill="#c8472b"/>
  <text x="200" y="306" font-size="11" fill="#f6f3ec" text-anchor="middle">Dimensional modeling</text>
  <text x="200" y="322" font-size="11" fill="#f6f3ec" text-anchor="middle">then physical design</text>
  <text x="200" y="338" font-size="11" fill="#f6f3ec" text-anchor="middle">then ETL design &amp; development</text>
  <line x1="200" y1="365" x2="200" y2="376" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <text x="30" y="390" font-size="10" fill="#6b655b" text-anchor="start">BUSINESS INTELLIGENCE TRACK</text>
  <rect x="30" y="396" width="340" height="76" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="430" font-size="11" fill="#1c1a17" text-anchor="middle">BI application design</text>
  <text x="200" y="446" font-size="11" fill="#1c1a17" text-anchor="middle">then BI application development</text>
  <line x1="200" y1="473" x2="200" y2="484" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <rect x="30" y="486" width="340" height="44" rx="5" fill="#1c1a17"/>
  <text x="200" y="512" font-size="11" fill="#f6f3ec" text-anchor="middle">Deployment</text>
  <line x1="200" y1="531" x2="200" y2="542" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2m-ar)"/>
  <rect x="30" y="544" width="340" height="44" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="200" y="570" font-size="11" fill="#1c1a17" text-anchor="middle">Maintenance</text>
  <path d="M30,566 L14,566 L14,52 L26,52" fill="none" stroke="#c8472b" stroke-width="2" marker-end="url(#dwl2m-ara)"/>
  <rect x="30" y="608" width="340" height="40" rx="5" fill="#efe9dd" stroke="#ddd6c8" stroke-width="1.5"/>
  <text x="200" y="626" font-size="10" fill="#56514a" text-anchor="middle">program / project management</text>
  <text x="200" y="640" font-size="10" fill="#56514a" text-anchor="middle">throughout the lifecycle</text>
  <text x="200" y="670" font-size="10" fill="#6b655b" text-anchor="middle">tracks run in parallel; growth loops</text>
  <text x="200" y="686" font-size="10" fill="#6b655b" text-anchor="middle">back to planning for the next iteration</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 400" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl2-t dwl2-d">
  <title id="dwl2-t">The Kimball Lifecycle roadmap</title>
  <desc id="dwl2-d">Program and project planning leads to business requirements definition, which splits into three concurrent tracks. The technology track runs from technical architecture design to product selection and installation. The data track runs from dimensional modeling to physical design to ETL design and development. The business intelligence track runs from BI application design to BI application development. The three tracks converge at deployment, followed by maintenance, and a growth arrow returns to planning for the next iteration. Program and project management spans the whole lifecycle.</desc>
  <defs><marker id="dwl2-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl2-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <rect x="15" y="150" width="95" height="70" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="62" y="175" font-size="10" fill="#1c1a17" text-anchor="middle">Program /</text>
  <text x="62" y="189" font-size="10" fill="#1c1a17" text-anchor="middle">project</text>
  <text x="62" y="203" font-size="10" fill="#1c1a17" text-anchor="middle">planning</text>
  <rect x="125" y="150" width="100" height="70" rx="5" fill="#1c1a17"/>
  <text x="175" y="175" font-size="10" fill="#f6f3ec" text-anchor="middle">Business</text>
  <text x="175" y="189" font-size="10" fill="#f6f3ec" text-anchor="middle">requirements</text>
  <text x="175" y="203" font-size="10" fill="#f6f3ec" text-anchor="middle">definition</text>
  <line x1="110" y1="185" x2="123" y2="185" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2-ar)"/>
  <text x="250" y="62" font-size="10" fill="#6b655b" text-anchor="start">TECHNOLOGY TRACK</text>
  <path d="M225,185 C238,185 236,95 248,95" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="250" y="70" width="150" height="50" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="325" y="92" font-size="10" fill="#1c1a17" text-anchor="middle">Technical architecture</text>
  <text x="325" y="106" font-size="10" fill="#1c1a17" text-anchor="middle">design</text>
  <line x1="400" y1="95" x2="418" y2="95" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="420" y="70" width="165" height="50" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="502" y="92" font-size="10" fill="#1c1a17" text-anchor="middle">Product selection</text>
  <text x="502" y="106" font-size="10" fill="#1c1a17" text-anchor="middle">&amp; installation</text>
  <path d="M585,95 C595,95 593,185 603,185" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <text x="250" y="162" font-size="10" fill="#a4391f" text-anchor="start">DATA TRACK</text>
  <path d="M225,185 C238,185 236,195 248,195" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="250" y="170" width="100" height="50" rx="5" fill="#c8472b"/>
  <text x="300" y="192" font-size="10" fill="#f6f3ec" text-anchor="middle">Dimensional</text>
  <text x="300" y="206" font-size="10" fill="#f6f3ec" text-anchor="middle">modeling</text>
  <line x1="350" y1="195" x2="358" y2="195" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="360" y="170" width="95" height="50" rx="5" fill="#c8472b"/>
  <text x="408" y="192" font-size="10" fill="#f6f3ec" text-anchor="middle">Physical</text>
  <text x="408" y="206" font-size="10" fill="#f6f3ec" text-anchor="middle">design</text>
  <line x1="455" y1="195" x2="463" y2="195" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="465" y="170" width="120" height="50" rx="5" fill="#c8472b"/>
  <text x="525" y="192" font-size="10" fill="#f6f3ec" text-anchor="middle">ETL design &amp;</text>
  <text x="525" y="206" font-size="10" fill="#f6f3ec" text-anchor="middle">development</text>
  <path d="M585,195 C595,195 593,185 603,185" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <text x="250" y="262" font-size="10" fill="#6b655b" text-anchor="start">BUSINESS INTELLIGENCE TRACK</text>
  <path d="M225,185 C238,185 236,295 248,295" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="250" y="270" width="150" height="50" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="325" y="292" font-size="10" fill="#1c1a17" text-anchor="middle">BI application</text>
  <text x="325" y="306" font-size="10" fill="#1c1a17" text-anchor="middle">design</text>
  <line x1="400" y1="295" x2="418" y2="295" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="420" y="270" width="165" height="50" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="502" y="292" font-size="10" fill="#1c1a17" text-anchor="middle">BI application</text>
  <text x="502" y="306" font-size="10" fill="#1c1a17" text-anchor="middle">development</text>
  <path d="M585,295 C595,295 593,185 603,185" fill="none" stroke="#cabfac" stroke-width="1.6" marker-end="url(#dwl2-ar)"/>
  <rect x="605" y="150" width="88" height="70" rx="5" fill="#1c1a17"/>
  <text x="649" y="189" font-size="11" fill="#f6f3ec" text-anchor="middle">Deployment</text>
  <line x1="693" y1="185" x2="701" y2="185" stroke="#cabfac" stroke-width="2" marker-end="url(#dwl2-ar)"/>
  <rect x="703" y="150" width="88" height="70" rx="5" fill="#f6f3ec" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="747" y="189" font-size="11" fill="#1c1a17" text-anchor="middle">Maintenance</text>
  <path d="M747,150 L747,26 L62,26 L62,146" fill="none" stroke="#c8472b" stroke-width="2" marker-end="url(#dwl2-ara)"/>
  <text x="404" y="20" font-size="10" fill="#a4391f" text-anchor="middle">growth: the next iteration starts at planning</text>
  <rect x="15" y="340" width="776" height="30" rx="5" fill="#efe9dd" stroke="#ddd6c8" stroke-width="1.5"/>
  <text x="403" y="359" font-size="11" fill="#56514a" text-anchor="middle">program / project management — throughout the lifecycle</text>
  <text x="403" y="393" font-size="10" fill="#6b655b" text-anchor="middle">redrawn from the Kimball Group&#x27;s Lifecycle diagram; the data track is where dimensional modeling lives</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">The Kimball Lifecycle, redrawn. Three tracks run in parallel after requirements and converge at deployment.</figcaption>
</figure>

Three things in that diagram are easy to miss and worth keeping.

**Requirements sit upstream of everything, including technology.** The
technical architecture is designed from what the business needs, not chosen
first and filled later. Product selection comes after architecture design, not
before. In 2026 the order is most often inverted: the platform is bought, then
the warehouse is fitted to it.

**The data track is the longest path.** Dimensional modelling, physical
design and ETL design and development are sequential, and ETL is where the
schedule is lost. Kimball's own breakdown of that one box runs to 34
subsystems across extracting, cleaning and conforming, delivering, and
managing. The BI and technology tracks usually wait on it.

**Program management runs underneath the whole thing.** The lifecycle is a
delivery method, not a technical diagram, and its stated goal is business
acceptance rather than a finished schema.

The Inmon tradition has a lifecycle too, but it front-loads a different
artefact: an enterprise data model and a normalized integration layer, from
which marts are derived. The phases look similar on paper; the difference is
what the first turn must deliver.
[Kimball vs Inmon](/essays/kimball-vs-inmon/) covers that trade-off, and
[the Inmon methodology](/essays/the-inmon-methodology/) covers its method.

## Phase by phase

### 1. Plan: scope one business process

Planning decides **one** business process to deliver first, a sponsor who
needs it, and a success measure that can be checked. Choose the process by
two tests: the business wants it badly, and the source data is good enough to
deliver it. Orders or invoices usually pass both; a cross-functional customer
360 usually fails the second.

The failure here is ambition. "The enterprise data warehouse" is a program,
not a first project. A first iteration should be sized to reach real users in
weeks, not quarters.

### 2. Requirements: decisions, not tables

Ask people what they **decide** and what they **look at** to decide it. Do not
ask what they want in the warehouse; the answer will be a list of tables from
the system they already know, which is a description of the source, not a
requirement. The Kimball Group's own guidance makes the same point: focus on
what business users do, not on what they think the warehouse should contain.

The deliverable is a row on the **bus matrix**: the business process, its
grain in plain words, and the dimensions it needs, marked against the columns
of dimensions the organisation already has or will share. That one row is the
contract between the business and the design.

### 3. Design: model the process, then the platform

Design has two halves that the Kimball diagram separates into tracks.

The **dimensional model** follows the four steps: select the business process,
declare the [grain](/essays/fact-table-grain/), identify the dimensions,
identify the facts. The grain is the commitment that makes the rest work; most
broken fact tables were broken here. The
[field guide to dimensional modeling](/essays/a-field-guide-to-dimensional-modeling/)
covers the techniques, and
[slowly changing dimensions](/essays/slowly-changing-dimensions-explained/)
covers the history decisions that must be made now, not after launch.

The **technical architecture** decides where data lands, how it moves, and
where it is served: a warehouse, a lakehouse, or a mix (see
[warehouse vs lake vs lakehouse](/essays/data-warehouse-vs-data-lake-vs-lakehouse/)),
and whether transformation happens before or after loading
([ETL vs ELT](/essays/etl-vs-elt/)).

The failure is modelling the source system: copying its tables into the
warehouse and calling that a design. The design should look like the business
process, not like the application that records it.

### 4. Build: pipelines and the first reports, together

Build the pipelines and the first BI application in the same iteration. A
warehouse with no report in front of a user has not been built, only loaded.

Pipelines must be **repeatable**: re-running a load for the same day must give
the same result, not double the revenue. That property has a name and a set of
techniques ([idempotent pipelines](/essays/how-to-make-a-data-pipeline-idempotent/)),
and it is far cheaper to build in than to retrofit. Data tests on keys,
nulls, accepted values and relationships are written here, alongside the
models they test.

### 5. Test: reconcile to a number the business already trusts

Unit-style data tests prove the pipeline does what it was written to do. They
do not prove the numbers are right. The decisive test is **reconciliation**:
the warehouse total for a measure over a period matches the source system, or
the figure finance already reports, or the difference is explained in
writing.

Skip this and the first meeting where the warehouse is shown will be spent on
why its revenue figure differs from the finance pack. Trust lost in that
meeting is slow to win back, and most warehouses that are built but unused
were lost in exactly that way.

### 6. Deploy: release, document, train

Deployment is a release of data, definitions and reports together, with
access controls, documentation of what each measure means, and training for
the people who will use it. Definitions belong somewhere shared and queryable;
in 2026 that is often a [semantic layer](/essays/what-is-a-semantic-layer/),
so that "net revenue" means one thing in every tool.

The failure is treating launch as the finish line. Adoption is a deliverable
of this phase, not a hope for the next one.

### 7. Operate: freshness, quality, cost, and an owner

Once people depend on it, the warehouse is a production system. Operation
means monitoring that data arrived on time and in the expected volume
([observability vs quality](/essays/data-observability-vs-data-quality/)
separates the two jobs), handling upstream schema changes, controlling compute
cost, and having a named owner who is accountable for all of it. Upstream
change is the main threat, and the durable fix is agreement with source
owners, not more monitoring; see
[data contracts are a cultural problem](/essays/data-contracts-are-a-cultural-problem/).

### 8. Grow: the next process, on the same dimensions

Growth picks the next row on the bus matrix and goes round again. The test of
whether the previous turns were done well is how much the next one reuses:
the date, customer and product dimensions should already exist, conformed, and
the new fact table should plug into them. If the second process needs its own
private customer table, the lifecycle has produced a silo, and the warehouse
has started turning into a set of disagreeing marts.

## The lifecycle with a 2026 toolchain

The phases have not changed. What each one is made of has. The technology
track in particular collapsed: product selection and capacity planning, once
months of a first iteration, are now days of configuration on a cloud
warehouse or lakehouse.

| Phase | Classic artefact | Typical 2026 artefact |
|---|---|---|
| Requirements | Interview notes, bus matrix | Bus matrix, plus [data contracts](/glossary/data-contract/) with source owners |
| Design | Dimensional model in a modelling tool | Dimensional model as code (dbt models and YAML) |
| Technology track | Hardware sizing, vendor selection | Cloud warehouse or lakehouse configuration, [open table formats](/glossary/open-table-format/) |
| Build | ETL tool jobs | ELT: managed ingestion, SQL transformations, orchestration |
| Test | Manual QA scripts | Data tests in CI on every change, plus reconciliation |
| Deploy | Release weekend | Pull request, CI/CD, semantic layer definitions |
| Operate | Batch monitoring, DBA | [Data observability](/glossary/data-observability/), cost monitoring, named owners |

Two consequences follow. First, iterations can be much shorter, because the
slowest track got fast; there is less excuse than ever for a big-bang first
release. Second, the phases that did not get faster (requirements, conformed
design, reconciliation, ownership) are now a larger share of the work, and
they are the ones teams are most tempted to skip because the tooling makes
everything else feel instant.

## Why the loop beats the line

The reason to run the lifecycle in iterations is not methodology fashion. It
is the shape of the value curve.

<figure style="margin:2rem auto;text-align:center;">
<svg class="dia-mob" viewBox="0 0 400 430" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl3m-t dwl3m-d">
  <title id="dwl3m-t">Big-bang delivery versus iterative delivery</title>
  <desc id="dwl3m-d">An illustrative chart, not measured data, of business value delivered over eighteen months. The iterative line steps up every two months as each business process ships. The big-bang line stays at zero for twelve months, then rises once, after the requirements it was built against have had a year to change.</desc>
  <defs><marker id="dwl3m-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl3m-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <line x1="46" y1="330" x2="384" y2="330" stroke="#1c1a17" stroke-width="1.5"/>
  <line x1="46" y1="330" x2="46" y2="50" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="46" y="348" font-size="10" fill="#6b655b" text-anchor="middle">0</text>
  <text x="102" y="348" font-size="10" fill="#6b655b" text-anchor="middle">3</text>
  <text x="159" y="348" font-size="10" fill="#6b655b" text-anchor="middle">6</text>
  <text x="215" y="348" font-size="10" fill="#6b655b" text-anchor="middle">9</text>
  <text x="271" y="348" font-size="10" fill="#6b655b" text-anchor="middle">12</text>
  <text x="328" y="348" font-size="10" fill="#6b655b" text-anchor="middle">15</text>
  <text x="384" y="348" font-size="10" fill="#6b655b" text-anchor="middle">18</text>
  <text x="215" y="368" font-size="10" fill="#6b655b" text-anchor="middle">months</text>
  <text x="50" y="38" font-size="10" fill="#6b655b" text-anchor="start">business value delivered</text>
  <path d="M46,330 L83.6,330.0 L83.6,301.9 L121.1,301.9 L121.1,273.8 L158.7,273.8 L158.7,245.6 L196.2,245.6 L196.2,217.5 L233.8,217.5 L233.8,189.4 L271.3,189.4 L271.3,161.2 L308.9,161.2 L308.9,133.1 L346.4,133.1 L346.4,105.0 L384.0,105.0 L384.0,76.9 L384,76.9" fill="none" stroke="#c8472b" stroke-width="3"/>
  <path d="M46,328.5 L271.3,328.5 L271.3,216.6 L384,216.6" fill="none" stroke="#1c1a17" stroke-width="3" stroke-dasharray="7 5"/>
  <text x="56" y="54" font-size="10" fill="#a4391f" text-anchor="start">iterative (red): a process every ~2 months</text>
  <text x="279" y="235" font-size="10" fill="#1c1a17" text-anchor="start">big bang (dashed):</text>
  <text x="279" y="249" font-size="10" fill="#6b655b" text-anchor="start">value at month 12</text>
  <text x="200" y="404" font-size="10" fill="#6b655b" text-anchor="middle">illustrative shape, not measured data</text>
</svg>
<svg class="dia-desk" viewBox="0 0 800 360" xmlns="http://www.w3.org/2000/svg" style="max-width:100%;height:auto;font-family:'IBM Plex Mono',ui-monospace,monospace;" role="img" aria-labelledby="dwl3-t dwl3-d">
  <title id="dwl3-t">Big-bang delivery versus iterative delivery</title>
  <desc id="dwl3-d">An illustrative chart, not measured data, of business value delivered over eighteen months. The iterative line steps up every two months as each business process ships. The big-bang line stays at zero for twelve months, then rises once, after the requirements it was built against have had a year to change.</desc>
  <defs><marker id="dwl3-ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#cabfac"/></marker><marker id="dwl3-ara" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#c8472b"/></marker></defs>
  <line x1="80" y1="290" x2="760" y2="290" stroke="#1c1a17" stroke-width="1.5"/>
  <line x1="80" y1="290" x2="80" y2="40" stroke="#1c1a17" stroke-width="1.5"/>
  <text x="80" y="308" font-size="11" fill="#6b655b" text-anchor="middle">0</text>
  <text x="193" y="308" font-size="11" fill="#6b655b" text-anchor="middle">3</text>
  <text x="307" y="308" font-size="11" fill="#6b655b" text-anchor="middle">6</text>
  <text x="420" y="308" font-size="11" fill="#6b655b" text-anchor="middle">9</text>
  <text x="533" y="308" font-size="11" fill="#6b655b" text-anchor="middle">12</text>
  <text x="647" y="308" font-size="11" fill="#6b655b" text-anchor="middle">15</text>
  <text x="760" y="308" font-size="11" fill="#6b655b" text-anchor="middle">18</text>
  <text x="420" y="328" font-size="11" fill="#6b655b" text-anchor="middle">months</text>
  <text x="26" y="170" font-size="11" fill="#6b655b" text-anchor="middle" transform="rotate(-90 26 170)">business value delivered</text>
  <path d="M80,290 L155.6,290.0 L155.6,265.0 L231.1,265.0 L231.1,240.0 L306.7,240.0 L306.7,215.0 L382.2,215.0 L382.2,190.0 L457.8,190.0 L457.8,165.0 L533.3,165.0 L533.3,140.0 L608.9,140.0 L608.9,115.0 L684.4,115.0 L684.4,90.0 L760.0,90.0 L760.0,65.0 L760,65.0" fill="none" stroke="#c8472b" stroke-width="3"/>
  <path d="M80,288.5 L533.3,288.5 L533.3,189.2 L760,189.2" fill="none" stroke="#1c1a17" stroke-width="3" stroke-dasharray="7 5"/>
  <text x="96" y="60" font-size="11" fill="#a4391f" text-anchor="start">iterative: one business process every ~2 months</text>
  <text x="543" y="177" font-size="11" fill="#1c1a17" text-anchor="start">big bang: first value at month 12</text>
  <text x="543" y="209" font-size="11" fill="#6b655b" text-anchor="start">against year-old requirements</text>
  <text x="400" y="352" font-size="11" fill="#6b655b" text-anchor="middle">illustrative shape, not measured data: the area between the lines is value the business waited for</text>
</svg>
<figcaption style="font-family:'IBM Plex Mono',monospace;font-size:0.75rem;color:#6b655b;margin-top:0.6rem;">Why the loop matters more than the phases. Illustrative, not measured.</figcaption>
</figure>

A big-bang warehouse delivers nothing until everything is done, and when it
lands it answers questions the business was asking a year earlier. An
iterative one delivers the first process in weeks, and each turn is informed
by how people used the last one. The area between the two lines is value the
business waited for, and the risk that the big-bang project is cancelled
before it ever reaches the step is not drawn at all.

This is also how the data warehouse lifecycle relates to agile and the SDLC.
It is not a competing process; it is a domain-specific one. The unit of
iteration is a business process rather than a feature, and the
**bus matrix is the backlog**: rows are candidate iterations, columns are the
shared dimensions that make later rows cheaper. Sprint ceremonies can run on
top of it unchanged.

## A checklist for each turn of the loop

Before a turn is called done, each of these should be true:

1. **One business process**, with a sponsor and a success measure written
   down before design started.
2. **A bus matrix row** that names the grain in plain words and the
   dimensions, marked as shared or new.
3. **Conformed dimensions reused** wherever they exist; any new private
   dimension is a decision someone signed, not an accident.
4. **Idempotent loads**: re-running any day gives the same result.
5. **A reconciliation** to a number the business already trusts, with
   differences explained.
6. **Definitions published** where every tool reads them, and the first users
   trained.
7. **A named owner** for freshness, quality, cost and change.
8. **The next row chosen**, so the loop continues rather than stopping at
   go-live.

The lifecycle is not the diagram. It is the discipline of shipping one
process at a time on shared dimensions and going round again, and a team
that does that will end up with a warehouse whichever phase names it uses.
