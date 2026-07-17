# DeepSeek development MEDIUM/DEEP source audit

## Scope

This audit checks the eight MEDIUM/DEEP deliverables produced by
`deepseek/deepseek-v4-flash` for `Edital_PE_17-2026.pdf` against the 43-page
source bundle and GovMachine's verified official-law snapshot. It does not use
either sealed edital. The purpose is to define factual quality targets for the
learned model, not to reward schema completion alone.

DeepSeek is generally strong at locating clauses and filling large schemas. Its
contract extraction, payment timing, guarantee percentage, item quantities,
vistoria alternative, LGPD obligations, and missing-TR warnings are mostly
useful. The defects below are consequential because they turn source-grounded
extraction into unsupported legal or commercial conclusions.

## Confirmed issues

### 1. Program-integrity comparator changed

`Q_HAB` and `Q_OPERATIONAL` describe the trigger as contract value **greater
than or equal to** R$10,000,000. Clause 14.1 says **greater than**
R$10,000,000, together with a term of at least 180 days. A contract exactly at
the threshold is therefore classified incorrectly. `Q_VIABILITY_EXTRA` uses
the correct strict comparator, making the DeepSeek outputs internally
inconsistent.

Source: Minuta clause 14.1, PDF p.40.

### 2. ISG report membership repeatedly became a certification

Clause 9.2.4(b) requires the bidder to attest that it is included in at least
one ISG Provider Lens 2025 report tied to an accepted category. DeepSeek calls
this a “certificação ISG Provider Lens” and a “certificação privada” in
`Q_TEC`, `Q_CONTRADICTIONS`, and `Q_RISK`. The requirement may still be
legally restrictive, but inclusion in a market report is not the same fact as
holding a certification. The analysis should quote and classify the actual
mechanism before arguing its legality.

Source: Edital clause 9.2.4(b), PDF p.13.

### 3. The 44,160-hour conclusion is arithmetically true but operationally
overstated

DeepSeek correctly sums the seven experience requirements to 44,160 hours, but
then calls that amount incompatible with one company's capacity and converts
hours into roughly 184 hours per day as if a company had only one worker.
Company experience can be accumulated by parallel professionals.

The source also gives important proportional context that the conclusion
omits:

- legacy requirements total 18,240 hours, exactly 50% of item 1's 36,480
  hours; and
- newer-technology requirements total 25,920 hours, about 39.2% of item 2's
  66,120 hours.

There may be a valid challenge concerning the twelve-month limitation, the
classification of significant parcels, or cumulative competition effects. The
source does not establish factual impossibility, and the quantities do not on
their face exceed 50% of their corresponding item quantities.

Sources: Edital clauses 9.2.4(a.1.1)–(a.2.4), PDF p.13; Anexo II item table,
PDF p.23. The verified literal text of Law 14.133 art.67 §2 allows minimum
quantities up to 50% of the relevant parcels and forbids time/location limits
on attestations.

### 4. Article 41 is used outside its literal scope

`Q_RISK` grounds the AWS-experience objection in art.41 of Law 14.133 as a
brand-specific restriction. GovMachine's official snapshot begins that article
with “No caso de licitação que envolva o fornecimento de bens”. This edital is
for TI services, and AWS appears in a bidder-experience requirement rather than
in a procurement of goods. The competitive concern may be arguable through
other provisions, but DeepSeek's cited legal mechanism does not literally fit
the case.

Sources: Edital clause 9.2.4(a.2.3), PDF p.13; verified official-law snapshot,
Law 14.133 art.41.

### 5. `Q_CONTRADICTIONS` inflates six contradictions from unlike categories

At most C1 is a clear substantive cross-document conflict (different sanction
bases), while C6 is a minor drafting typo. Four other entries are not
contradictions:

- C2: “perda da garantia de proposta, acaso exigida” is explicitly conditional
  and is consistent with no proposal guarantee being required here.
- C3: clause 7.4 starts “Caso o objeto ... seja referente a serviços de
  engenharia”; because this object is not engineering, the condition is simply
  false. It is not a conflicting operative rule.
- C4: the TR is supplied by an external-download reference and absent from this
  local bundle. That is a bundle-completeness limitation, not inconsistent
  edital text.
- C5: the ISG requirement may be restrictive, but no second source statement
  contradicts it.

The reported `total_contradicoes: 6` therefore materially exaggerates the
document's internal inconsistency and would send a bidder toward unnecessary
clarification requests.

Sources: Edital clauses 12.5 (PDF p.18), 7.4 (p.8), Anexo I download notice
(p.22), and 9.2.4(b) (p.13).

### 6. `Q_OMISSIONS` asserts facts about a planilha it says is unavailable

The output sets `planilha_fornecida:false` and correctly notes that Anexo F of
the TR is not in the bundle. It nevertheless declares six different costs
absent from “the planilha”: training, contract guarantee, travel, insurance,
integrity program, and rework. The source says Anexo II **must be accompanied
by Anexo F**, which contains professional cost detail; without Anexo F,
presence or absence of those rubrics cannot be checked.

This is the clearest DEEP-level failure: absence of the document is treated as
evidence of omissions inside that document, contrary to GovMachine's own
incomplete-bundle protocol. The correct result is a request to obtain and audit
Anexo F, not six confirmed omissions.

Source: Anexo II clause 1.1, PDF p.23.

### 7. Several “undefined payer” findings ignore the obligation structure

`Q_OMISSIONS` treats the cost of employee badges and the integrity program as
if payer responsibility were genuinely open. The badge rule sits inside the
contractor's obligations and tells the contractor to keep its employees
identified. The integrity clauses tell the contractor to implement/present its
program. Those may be costs to price, but the source gives no affirmative basis
for a cost-sharing interpretation.

The waste item is weaker still: clause 4.24 tells the contractor to orient
employees to the contracting authority's separation pattern, “utilizando as
lixeiras” of specified bag colors. DeepSeek invents a possibility that the
contractor must purchase those bins, although the clause does not say so.

Sources: Minuta clauses 4.18, 4.23–4.24, and 14.1–14.5, PDF pp.31 and 40–41.

### 8. Anexo K is assigned to the proposal phase without reconciling the source

`Q_HAB.documentos_proposta` lists the Anexo K minimum-team declaration as a
proposal document. The visible source note says the **Declaração para
Habilitação (Anexo III-A)** must be accompanied by Anexo K. DeepSeek should
classify it as a habilitation attachment, or explicitly explain any separate
proposal-phase basis. It does neither.

Source: note following Anexo III-A, PDF p.25.

## Benchmark implication

A learned model does not need to produce more text than DeepSeek to beat it. It
must preserve the schema while doing four things more reliably:

1. keep literal comparators and document types exact;
2. separate source facts from legal inference;
3. classify missing-document limitations as clarification needs, never as
   confirmed contents of the missing document; and
4. distinguish contradictions from conditional boilerplate, restrictions,
   omissions, and typographical defects.

These are appropriate general learning targets: none depends on the edital's
filename or a memorized answer, and each transfers to other procurement
documents.
