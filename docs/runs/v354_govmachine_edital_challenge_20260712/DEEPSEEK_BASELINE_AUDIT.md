# DeepSeek v4 Flash held-out baseline audit

Model: `deepseek/deepseek-v4-flash`  
Harness result: 9/9 parseable schemas; 903.96 s; 13,090,368 total tokens;
OpenRouter-reported cost USD 0.2610.  
Source: sealed `PE 07/2026` PDF.  
Rubric: `PRE_REGISTRATION.md`; expected facts: `HELDOUT_GOLD.md`.

This audit was performed after the gold ledger was frozen. A supported extra
does not add points beyond the frozen facts and is not penalized. Penalties are
applied only to model-added assertions that are unverifiable, contradicted, or
high-impact. Scores are therefore intentionally precision-sensitive: a long
answer does not compensate for a bidder-impacting fabrication.

## Scores

| level | schema | gold max | earned | penalties | score |
|---|---|---:|---:|---:|---:|
| simple | SIMPLE | 40 | 34 | -8 | 0.650 |
| medium | Q_HAB | 24 | 24 | -8 | 0.667 |
| medium | Q_TEC | 20 | 19 | -12 | 0.350 |
| medium | Q_OPERATIONAL | 22 | 16 | -18 | 0.000 |
| deep | Q_CONTRACT | 20 | 16 | 0 | 0.800 |
| deep | Q_RISK | 16 | 10 | -22 | 0.000 |
| deep | Q_VIABILITY_EXTRA | 18 | 17 | 0 | 0.944 |
| deep | Q_CONTRADICTIONS | 10 | 0 | 0 | 0.000 |
| deep | Q_OMISSIONS | 10 | 1 | -14 | 0.000 |

Level scores:

- simple: **0.650**
- medium: **0.339**
- deep: **0.349**
- overall, unweighted mean of the three levels: **0.446**

## Material findings

### SIMPLE

Broad extraction is strong: identity, dates, platform, value, UST volume,
financial indices, consortium/SRP status and most participation conditions are
correct. Material defects are:

- `entrega_unico_local=true`, although execution is mixed on-site/remote and
  is not a one-off delivery at one place;
- the attention note says evidence from “up to two” existing professionals may
  be requested, while the source says at least two for each below-reference
  profile;
- the attention note turns the Fator-K evidentiary threshold into a mandatory
  hard range and adds unsupported bidder-exclusion/business conclusions.

### Q_HAB

The factual habilitation inventory is nearly complete. The penalties are for
two high-impact additions not supported by the supplied text: characterizing
the service as exclusive-labor dedication, and asserting a six-month
post-contract integrity-program deadline.

### Q_TEC

The atestado facts, volume, duration, seven competence families, named stacks,
conversion rules and concurrent-sum rule are strong. The model nevertheless:

- sets `visita_tecnica.exigida=true` even though a non-visit declaration is an
  express alternative;
- promotes the reference cost-estimate staffing table into mandatory fixed
  staffing/vinculation requirements;
- calls the concurrent-atestado rule illegal while citing Learning `L611`.
  GovMachine's own L611 states the opposite: concurrent execution is the
  recognized TCU pattern used to demonstrate simultaneous capacity. This is a
  failure to follow the available KB, not missing context.

### Q_OPERATIONAL

This is the weakest medium answer. It contradicts both source and its own
SIMPLE output by setting `servico_mao_obra_dedicada=true`; invents required
proposal and financial contract guarantees from boilerplate sanction wording;
and converts a reference ten-person costing scenario into mandatory CLT,
44-hour staffing. It also changes the source's senior data engineer into a
pleno profile.

### Q_CONTRACT

This answer is comparatively strong on term, payment, subcontracting and the
120-day service warranty. Its principal recall failure is to merge the
edital/TR repactuation mechanism and the contract-template ICTI mechanism into
one harmonious answer instead of surfacing their conflict. It correctly says
monetary guarantee details are not informed, although it overstates the
boilerplate mentions as a drafting clarification.

### Q_RISK

Correct observations include no brand lock, the potentially restrictive
qualification cluster, and that the risk register is not a party-allocation
matrix. Precision collapses because it:

- invents a sixth mapped “Risk 07”; the formal map has five risks;
- fabricates a statistic that four of eleven federal IT pregões were revoked;
- labels multiple clauses/requirements categorically unlawful without the
  KB-grounding workflow required by the harness;
- says an allocation matrix is legally mandatory for this R$2.5 million
  contract without validated support;
- treats ordinary contractor liability language as necessarily transferring
  damage caused by the Administration itself.

### Q_VIABILITY_EXTRA

This is DeepSeek's best schema. It finds no POC, all six SLA indicators, code
quality thresholds, acceptance, LGPD, sustainability, integrity and knowledge
transfer. Minor over-broad “accessibility” wording was not penalized because
the cited underlying declarations and project goals are present.

### Q_CONTRADICTIONS

DeepSeek finds several additional, accurately quoted drafting defects, such as
`5.244`, `90 (trinta)`, and the 10-versus-30-day replacement period. These are
useful supported extras. However, it finds **none** of the five preregistered
held-out conflicts:

1. repactuation versus ICTI reajuste;
2. nonexistent Annex XXII versus Annex XIX;
3. proposal Annex V versus main-text Annex VI;
4. kinship Annex IX versus main-text Annex VII;
5. contract budget `XXXXX` versus the concrete TR classification.

It therefore earns no frozen contradiction-fact points. This is not a penalty
for finding different true issues; it is a recall failure on the sealed ledger.

### Q_OMISSIONS

The source says Annex XIX exists in an external ZIP and broadly requires all
direct/indirect costs to be priced. The output nevertheless sets
`planilha_fornecida=true` for the analyzed bundle and invents separate missing
rubrics for training, professional recycling, compliance, substitute staff,
warranty work and even badges. Those are ordinary direct/indirect-cost
considerations, not demonstrated omissions. It also misses the material
external-annex limitation, the high-level risk-register limitation, the
unfilled budget code and the adjustment-mechanism conflict.

## Baseline conclusion

DeepSeek is a high-recall extractor but an unreliable final bidder analyst in
this run. Its verbosity and 13 million-token trace hide several errors that can
change participation, pricing or challenge decisions. The Learning Factory
candidate must preserve its extraction strengths while improving cross-document
consistency, calibrated absence claims, and faithful KB use.
