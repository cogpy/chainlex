# Cross-case multimetagraph (mmg.v1)

One typed graph across every proceeding in the Faucitt matters. It links the existing criminal offence register (14 classes, 106 elements, 184 events, 803 annexures) to the civil, family, protection-order, appellate and regulatory matters through shared hyperedges. Every node is then enriched with what those shared edges carry: the cases it is in issue in, the proceedings and proof standards that apply there, the workflow state, and contradictions with the record.

Nothing here is a finding that any person committed an offence. A candidate link is a pointer to read both records. An absence means "not found in the searched sources", nothing more. The law and rule summaries are navigation aids marked `verify: counsel`, not statements of law.

Built by `scripts/build_multimetagraph.py` from the spine in `spine/` and four sources read from git (`origin/main` when it resolves, else `HEAD`; their blob hashes are recorded in `validation.json`, so the outputs change only when a source does):
`docs/prosecution-grip/OFFENCE_REGISTER.json`, `BURDEN_OF_PROOF_MATRIX.json`, `CROSS_REPO_EVIDENCE_CROSSWALK.json` and `docs/strategic/WITHDRAWN_CLAIMS_REGISTER.json`.

## What "multimetagraph" means here

- **Hypergraph.** An edge joins any number of nodes, each with a role: `[member, role]`.
- **Multiset.** A node may appear several times in one edge, once per role. The `CASE_ROLES` edge for 2025-137857 holds Peter Faucitt nine times: once as applicant and once as the person in whose name each of eight documents is made. Diffusion weights a member by its multiplicity.
- **Metagraph.** Some edges take other edges as members. `CONTRADICTS` joins a record edge and an assertion edge; `BURDEN_SPECTRUM` joins a proposition's `IN_ISSUE` edge to the `BURDEN` edges of every proceeding it is in issue in. Cases and proceedings are metavertices: each contains its orders, documents and (for the DPCI draft) its events.

## Layers and node types

| Layer | Node types |
|---|---|
| L1 lex | BodyOfLaw (26), Provision (30), Authority (12), Duty (3) |
| L2 forum | Forum (11): Gauteng Division Pretoria, Germiston Magistrates' Court, SCA, DPCI/NPA, SARS, CIPC, Information Regulator, FIC, professional body, Master |
| L3 matter | Case (11), Proceeding (18) |
| L4 instrument | Order (12), Document (25), Annexure (803) |
| L5 burden | ProofStandard (11): beyond reasonable doubt, Fakie contempt, Plascon-Evans, balance of probabilities, prima facie (interim and PHA), reconsideration, Rule 7(1) authority, good cause, leave to appeal, forfeiture |
| L6 workflow | Workflow (13) and WorkflowState (83): reconsideration, urgent, opposed motion, Rule 7(1), Rule 30, Rule 30A, exception and amendment, condonation, leave to appeal, PHA, divorce action, criminal, regulatory |
| L7 offence | OffenceClass (14), Element (106) |
| L8 agent | persons, organisations, judicial officers, accounts, platforms (from the crosswalk's canonical IDs) |
| L9 fact | Event (184), Proposition (13), ConvergenceSet (8); Requirement in the private overlay |
| L10 guard | WithdrawnClaim (41) |

## The eleven matters

| Case | Forum | Proceedings and current state (from the record) |
|---|---|---|
| 2025-137857 | GP Pretoria | Part A (19 Aug 2025 order; reconsideration of 25 May 2026 struck for urgency 9 Jun 2026); Part B (enrolled unopposed for 8 Feb 2027); agreements application (3 Oct 2025); application dismissed 20 Nov 2025; contempt judgment 26 Mar 2026, leave refused 4 May 2026; urgent application of 7 Dec 2026 set down 15 Dec 2026 |
| 2026-115880 | GP Pretoria | Ex parte stock order 26 May 2026 (executed 1 Jun 2026); shelving order 14 Jul 2026 |
| 2026-034662 | High Court (division not confirmed here) | Divorce with forfeiture claim; plea and counterclaim filed 30 Nov 2026 |
| Germiston 247/2026 | Magistrates' Court | PHA application; Form 4 records no interim order; outcome of 12 Nov 2026 not found |
| SCA petition | SCA | s 17(2)(b) petition, 1 Jun 2026; outcome not found |
| DPCI draft | DPCI/NPA | Draft sworn statement and offence register (not sworn, not lodged) |
| SARS 532702852 | SARS | Verification of RST's revised February 2025 return |
| Four complaints | CIPC, Information Regulator, FIC, professional body | Drafts, not lodged |

## Hyperedge kinds

- **Structural (diffuse):** HEARD_IN, CONTAINS, PARTY, CASE_ROLES, DECIDED_BY, MADE_IN_NAME_OF, COMMISSIONED_BY, GOVERNED_BY, PART_OF_LAW, AUTHORITY_FOR, BURDEN, INSTANCE_OF, ELEMENT_OF, CLASS_LAW, CLASS_FORUM, ELEMENT_STANDARD, BEARS_ON, EVIDENCED_BY, INVOLVES, CONVERGENCE, SAME_INSTRUMENT, IN_ISSUE, RECORD, ASSERTS, RELIES_ON, REQUIRES, ADDRESSED_BY.
- **Non-diffusing:** WF_TRANSITION, CANDIDATE_LINK, IDENTITY, REFUSED_BINDING, DISTINCT, VETO.
- **Meta (edges of edges):** CONTRADICTS, TENSION, BURDEN_SPECTRUM, VETOES.

`schema.json` lists every kind with its description, the priors and the presets.

## How the cases are joined

1. **Same instrument.** Eleven of the register's annexures are the court orders themselves (J1 = order of 19 Aug 2025, J10 = judgment of 26 Mar 2026, J13a = order of 26 May 2026, J15 = the Germiston Form 2, and so on). `SAME_INSTRUMENT` binds them by date and judge in the filename, so every register event citing one of them is also before that court. Since 25 Dec 2026 the same rule also binds annexure U37, the transcript of the hearing of 12 Aug 2026, to both orders made that day (13 bindings in all). A transcript is not the order: that binding only places the events that cite it before that court.
2. **Propositions in issue.** Thirteen questions of fact arise in more than one proceeding. Each is one node with an `IN_ISSUE` edge naming its cases and proceedings, `RECORD` edges for what the record says and `ASSERTS` edges for each party's statement, all with polarity.
3. **Shared agents.** `CASE_ROLES` gives each agent's role multiset per case (Ms Farrar: complainant and maker of five documents in Germiston, and confirmatory deponent in the urgent application).
4. **Reliance.** `RELIES_ON` records which document relies on which order (the 7 Dec 2026 founding affidavit relies on both ex parte orders; the 2026-115880 founding affidavit relies on the 19 Aug 2025 order for the corporate applicants' authority).

## What the enrichment shows

- **Contradictions with the record (2).** The founding affidavit of 7 Dec 2026 (7.3) and the shelving affidavit (MC11 12.7.4) say her reconsideration application "failed" or that she "was unsuccessful". The order of 9 Jun 2026 struck it "due to lack of urgency". The record prevails.
- **Tensions (5).** The Applicant's affidavit of 3 Jun 2026 says she has "certainly not been barred from accessing any of the companies" (MC8 152.1) and is "not excluded" (80.8), while the 7 Dec 2026 notice of motion seeks to bar her contact (prayers 3 and 17); the 19 Aug 2025 order excludes her only from the financial affairs (para 2.6). MC11 says "there has been compliance" with the 26 May 2026 order, while prayers 8.1-8.2 seek contempt of it. These are tensions, not contradictions: scope or the conduct relied on may reconcile them.
- **Burden spectrum.** The same fact faces different standards in different forums. The Mazars finding is in issue under Plascon-Evans in Part B, under the forfeiture onus in the divorce, and beyond reasonable doubt in the criminal draft. Register events citing the 19 Aug 2025 order carry both the interim standard of Part A and the criminal standard.
- **Withdrawn framings.** Four propositions are phrased as withdrawn claims so that the record can answer them (the R10.6m "extraction", the R89,836.54 "from Elliott", Mr Bantjes "commissioning his own affidavit", and the stock of 1 Jun 2026 as the FY2025 write-off). Each carries a ⛔ marker and a `VETO` edge from the register.

## Veto precedence (applied before enrichment)

1. Withdrawn-claims register: matched nodes leave the diffusion.
2. Entity binding: aliases redirected to the canonical agent (Elliott Attorneys ORG_011 and ORG_028 to ORG_020, and six more groups); two bindings refused (first names only); three pairs never conflated (SLG and RST; RWD and RST; Daniel James Faucitt and Daniel Jacobus Bantjes).
3. Identity wording: documents in Peter Faucitt's name are "made in the Applicant's name".
4. Witness independence: derived outputs carry lineage only.
5. Privacy gate: the core holds no overlay data and no e-mail addresses, phone or ID numbers (39 e-mail addresses in register event titles are redacted in this output).
6. Missing is not zero: absences are scoped to the searched sources.

## Enrichment

1. Set-valued context closed over containment and shared edges: `cases`, `proceedings`, `standards`, burden ranks, `candidate_cases`, `vetoed_by`, `in_contradiction_or_tension`.
2. Damped diffusion `x = (1 - a) x0 + a P x` with `a = 0.5` over structural edges only, members weighted by multiplicity. Priors: event firmness (firm 1.0, qualified 0.6, open 0.2), record 1.0, sworn 0.8, unsworn 0.6, draft 0.3. Converges in 27 iterations to 1e-10. Scores are relevance weights, not probabilities of guilt.

## Files

| File | Content |
|---|---|
| `spine/law.json` | bodies of law, provisions, authorities, duties |
| `spine/standards_workflows.json` | proof standards and uniform-rule workflows |
| `spine/cases.json` | forums, cases, proceedings, orders, documents, reliance |
| `spine/shared.json` | cross-case propositions, alias groups, refused bindings, distinct pairs |
| `multimetagraph.json` | the graph: nodes with enrichment, hyperedges with members and roles |
| `hyperedges.csv` | one row per hyperedge |
| `multimetagraph.scm` | Atomese export (text level; not loaded into an AtomSpace) |
| `VIEWS.md` | the eight presets: case dossiers, cross-case board, burden spectrum, workflow board, offence-to-civil bridge, role multisets, guards, enriched scores |
| `schema.json`, `validation.json` | schema, veto order, presets; pin, counts and checks |
| `manifest.json` | SHA-256 of every file here, for verifying copies |

## Copies in other repositories

`manifest.json` holds the SHA-256 of every file in this directory. `scripts/sync_multimetagraph.py` (byte-identical wherever it is copied) verifies a copy with `--check` and refreshes one with `--from /path/to/ad-res-j7`, writing `MIRROR.json` (the canonical commit) and `MIRROR.md`. Change the graph here, rebuild, then refresh the copies; never edit a copy.

## Private overlay

Unsigned drafts, coverage judgments and computed deadlines are never committed. They go in an overlay directory of JSON files (`nodes` and `edges` in the same formats), merged with:

```bash
python3 -I scripts/build_multimetagraph.py --overlay <dir> --out <dir outside the repository>
```

The builder refuses an overlay build without `--out`, or with `--out` inside the repository.

## Regenerate and test

```bash
python3 -I scripts/build_multimetagraph.py          # rebuild the core outputs
python3 -I scripts/build_multimetagraph.py --check  # verify they are current
python3 -I tests/test_multimetagraph.py             # 15 tests
python3 -I scripts/sync_multimetagraph.py --check   # verify this copy against manifest.json
```

## Limits

- The spine is hand-curated from the court record as cited in `case_2025_137857/ANSWERING_AFFIDAVIT_DRAFT_CHECK_2026_12_10.md`; extend it there first, with pages.
- Rule periods are not computed into dates in the core. Check every period against the current Uniform Rules, the SCA Rules and the Magistrates' Courts Rules.
- The division of the divorce action, the Germiston outcome and the SCA outcome were not found in the repository.
- Candidate links match keys in event titles only; a match is a pointer, not a finding.
