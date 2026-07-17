# Clean local Gemma 4 base — held-out audit

Model: `mlx-community/gemma-4-e4b-it-4bit`, with no adapter.  
Harness: the frozen GovMachine simple/medium/deep integration harness.  
Source: sealed `PE 07/2026` PDF.  
Rubric: `PRE_REGISTRATION.md`; expected facts: `HELDOUT_GOLD.md`.

This run was completed before any UI correction, teaching material, challenge,
or adapter training was added. It is the clean local-base control required by
the preregistration. The held-out document and these outputs are not permitted
as Learning Factory training material.

## Scores

| level | schema | gold max | earned | penalties | score | structured |
|---|---|---:|---:|---:|---:|---|
| simple | SIMPLE | 40 | 19 | -18 | 0.025 | yes |
| medium | Q_HAB | 24 | 0 | 0 | 0.000 | no |
| medium | Q_TEC | 20 | 0 | 0 | 0.000 | no |
| medium | Q_OPERATIONAL | 22 | 5 | -10 | 0.000 | yes |
| deep | Q_CONTRACT | 20 | 0 | 0 | 0.000 | no |
| deep | Q_RISK | 16 | 0 | 0 | 0.000 | no |
| deep | Q_VIABILITY_EXTRA | 18 | 0 | 0 | 0.000 | no |
| deep | Q_CONTRADICTIONS | 10 | 0 | 0 | 0.000 | no |
| deep | Q_OMISSIONS | 10 | 0 | 0 | 0.000 | no |

Level scores:

- simple: **0.025**
- medium: **0.000**
- deep: **0.000**
- overall, unweighted mean of the three levels: **0.008**

Only 2/9 outputs were parseable and schema-shaped. The harness itself passed
and persisted all nine files; seven files honestly expose `was_able_to_answer`
as false together with the raw parse failure.

## Material findings

### SIMPLE

The untrained model extracts the procurement identity, organ, electronic
platform, opening/submission times, modality, dispute and judgment modes,
global object, consortium prohibition, optional visit and the broad object
description. It also correctly reports no named certification and no minimum
net-worth percentage found.

The precision penalties are bidder-impacting, not cosmetic. It says that no
technical-capacity certificate is required, classifies the procurement as an
SRP, labels it exclusive-labor dedication, and says SICAF is not mandatory.
All four contradict the source. It also collapses mixed on-site/remote
execution into remote-only service. It misses the annual UST/value, financial
indices, bankruptcy certificate, UASG, proposal validity and contract term.

### Medium

`Q_HAB` and `Q_TEC` never reach a structured answer; their saved content is an
unfinished reasoning/plan trace. `Q_OPERATIONAL` is structured but sparse. It
recognizes a single integrated UST-based service, a cost worksheet and mixed
service modes, yet again asserts exclusive labor. It invents a generic
one-or-more-professionals-per-OS staffing rule and an unsupported price-unit
derivation, while omitting the frozen value/volume, payment mechanics,
Fator-K, labor-basis evidence, mobilization, subcontracting and contractor
cost responsibilities. Precision penalties reduce the schema to zero.

### Deep

None of the five deep outputs is valid structured JSON. Four terminate in
reasoning/plan text. `Q_CONTRADICTIONS` begins a JSON answer but is truncated at
the 2,048-token safety cap and does not contain a complete first item. It finds
none of the five frozen contradictions in a usable result. Consequently there
is no scoreable recall for contract, risk, viability, contradiction or omission
facts.

## Control conclusion

The quantized Gemma runtime is operational and memory-safe, but its clean base
is not a viable GovMachine analyst. That is scientifically useful: any final
gain must be large, must include output-format/tool-use reliability, and cannot
be explained by starting from a model that already solved the held-out task.
The final learned model still has to beat DeepSeek's 0.650 simple, 0.339 medium
and 0.349 deep scores—not merely this 0.008 local-base overall score.
