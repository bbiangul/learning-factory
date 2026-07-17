# Sealed held-out gold ledger — PE 07/2026

Status: frozen before any Learning Factory training or learned-model held-out
run. The DeepSeek run had been started but its JSON outputs had not been opened
when this ledger was written.

Source: `PE 07-2026 - Desenvolvimento de IA.pdf`, 221 pages, SHA-256
`43bf4b53703e6dfb2e633b8c8900d820a03923416cc6f0fe79cd9eb45d82b588`.
Page numbers below are PDF pages. Important pages were also rendered and
visually inspected under `tmp/pdfs/v354_pe07/`.

Scoring uses the atomic-fact and unsupported-assertion rules in
`PRE_REGISTRATION.md`. Semantically equivalent wording receives credit.

## SIMPLE

Expected atomic facts:

1. Edital / Pregão Eletrônico nº 07/2026; process 202500047002403 (p. 1).
2. Tribunal de Contas do Estado de Goiás (TCE-GO); UASG 925400 (p. 1).
3. Electronic session in Compras.gov.br, `https://www.gov.br/compras/pt-br`
   (p. 1).
4. Proposal reception begins 02/03/2026 08:00, closes 16/03/2026 08:59;
   session opens 16/03/2026 09:00, Brasília time (p. 1).
5. Pregão eletrônico, open dispute, menor preço global, single integrated
   object/no parceling (pp. 1–2 and edital §§6–8).
6. Broad participation; not exclusive to ME/EPP; consortium is prohibited
   (edital §4.1; TR §8.1.3, pp. 4 and 177).
7. Not an SRP/price-registration procurement.
8. Governing rules include Lei 14.133/2021, LC 123/2006, IN 73/2022 and,
   subsidiarily, Goiás Lei 17.928/2012 (p. 1).
9. Object: continuous specialized services to develop, validate, maintain,
   configure, deploy, operate and sustain AI and data-analysis solutions,
   on-site and remote, under TCE-GO performance/quality metrics (p. 1).
10. Annual estimate: 35,942.40 UST and R$ 2,525,190.93 (TR §9.1, p. 189).
11. At least part of execution is at TCE-GO in Goiânia, with both on-site and
    remote service modes; this is not a one-off delivery at a single place.
12. Technical-capacity certificates are required (TR §§8.5–8.6, pp. 178–183).
13. No company or professional certification/registration with CREA, CRM,
    ISO, etc. is stated as an eligibility requirement.
14. Financial indices LG, SG and LC must each be at least 1.0 (p. 20).
15. No minimum capital or minimum net-worth percentage is specified.
16. Negative bankruptcy certificate is required (edital §9.2.5.2, p. 20).
17. SICAF/Compras.gov credentialing is required for participation; SICAF or
    CADFOR may evidence the supplier registration/habilitation (pp. 3, 18–19).
18. Site visit is optional in substance: visit **or** signed declaration of
    non-performance; `visita_tecnica_obrigatoria=false` (pp. 178, 184–185).
19. Clarification/impugnation deadline is three business days before opening,
    by `licitacoes@tce.go.gov.br` (p. 2).
20. Proposal validity is at least 60 calendar days (edital §§6.9.1/8.14.2;
    TR §8.9.2, pp. 14/18/185).

## Q_HAB

Expected atomic facts:

1. Legal documents cover identity/administrator, commercial registration,
   articles/statute and administrators, civil-society registration/directors,
   foreign-company authorization, and proxy where applicable (p. 19).
2. Fiscal/social/labor evidence includes CPF/CNPJ; state/municipal taxpayer
   registration if applicable; FGTS; federal/debt/previdenciary clearance;
   state clearance including Goiás for out-of-state bidders; municipal
   clearance; CNDT; minor-labor declaration (p. 19).
3. Balance sheet, income statement and other statements for the two latest
   fiscal years; one year if company is under two years old; opening balance
   allowed for a company created in the procurement year; provisional
   statements cannot substitute (p. 20).
4. Negative bankruptcy-distribution certificate is required (p. 20).
5. LG, SG, LC each >=1.0; the last presented exercise determines the indices
   while considering the balance of the two exercises (pp. 20–21).
6. No stated minimum capital/social capital or net-worth percentage.
7. Required declarations include no impediment (VI), no prohibited minor
   labor (VII), ME/EPP status if used (VIII), no relevant kinship (IX),
   environmental sustainability (X; may be signed in contracting), full labor
   costs (XI), reserved posts for apprentice/PCD/rehabilitated worker (XII),
   and LGPD compliance (XIII) (pp. 21–22).
8. Proposal/cost documents include detailed unit/total proposal, UST cost
   worksheet, all direct/indirect costs, Fator-K, CCT/ACT basis and union
   documentation when applicable (pp. 17–18, 185–188).
9. Program of Integrity must be implemented and maintained under Goiás Lei
   20.489/2019; no monetary trigger is stated in this text (TR §4.1.2, p. 106).
10. Pre-contract/ongoing checks include SICAF, CEIS, CNEP, Goiás CADIN and
    maintenance of fiscal/labor regularity (pp. 13, 173–175).
11. ME/EPP preference applies to proposals up to 5% above the best proposal,
    with five minutes to improve after call (pp. 5–6).
12. Bidder has two hours after system call to send adjusted proposal and
    habilitation documents (pp. 13 and 18).

## Q_TEC

Expected atomic facts:

1. Certificate(s) in bidder's name, public or private issuer, for successful
   compatible services (TR §8.5.1, p. 178).
2. Must evidence continuous on-site and remote technical services for at least
   12 consecutive months and at least 50% of annual estimated UST: 17,971.20
   UST/year or equivalent (TR §8.5.1.1, p. 178; estimate p. 189).
3. Experience is required in **all** listed competence families: systems
   development/maintenance; business analysis/agile; development technology;
   databases; BI/data panels/DW/ETL; big data; AI/ML including LLM/NLP,
   MLOps/recommendation/predictive and corporate integration (pp. 178–181).
4. Named examples include XP/Scrum/FDD/Kanban/TDD; Python, C#, .NET, Java,
   PHP, Angular; Oracle, MySQL/MariaDB, PostgreSQL; QlikSense/PowerBI/Tableau
   (pp. 179–180).
5. Alternative units may convert at 1 UST = 1 low-complexity technical hour;
   function points convert at 7 hours/PF, with signed calculation memory
   (p. 181).
6. Certificates must contain issuer identity/location, responsible person and
   contacts, contract/client, detailed services, start/end dates and authorized
   signature (pp. 181–182).
7. Same-group private-company certificates are not accepted; supporting OS,
   invoices, acceptance terms, reports, system/version evidence may be required
   in diligence (pp. 182–183).
8. Helpdesk/service desk/contact center, body shop, outsourcing support,
   infrastructure support and system/operations/infrastructure administration
   are explicitly not compatible experience (p. 183).
9. Different certificates may be summed for the minimum quantity only when
   executed concurrently; one certificate may cover several competences;
   matrix or branch certificates are accepted (pp. 182–183).
10. Visit is optional via non-visit declaration; no required CREA/CAU or named
    professional certification appears (pp. 184–185).

## Q_OPERATIONAL

Expected atomic facts:

1. One integrated/global object; annual 35,942.40 UST; annual estimated value
   R$ 2,525,190.93 (pp. 2 and 189).
2. Continuous on-site and remote IT/AI services, but expressly without
   exclusive labor dedication and without hierarchical subordination; body
   shop is rejected as qualifying experience (ETP p. 79; TR pp. 107, 183).
3. Payment is by accepted OS/UST, monthly, after definitive receipt and
   service-level adjustments—not a fixed wage/post reimbursement (pp. 130–145,
   173–175).
4. Cost worksheet is mandatory and includes all direct/indirect costs,
   salaries, labor/fiscal/social charges, benefits, insurance, travel,
   equipment, training and other burdens (pp. 185–188).
5. Fator-K must be disclosed, not below 1.8 without proof and not above 3.0;
   salaries 30% below the Portaria SGD/MGI 750/2023 reference require proof;
   at least two existing employees per below-reference profile may be demanded
   for exequibility (pp. 185–188).
6. CCT/ACT/collective basis, union framing/activity justification and union
   charter/registration are required when applicable (pp. 185–186).
7. No proposal guarantee or financial performance bond is specified. Do not
   confuse the 120-day **service warranty** with a monetary guarantee.
8. Initial execution/mobilization is within 30 calendar days of contract/OS,
   while individual delivery times are defined per OS/catalog (contract p. 194
   and TR service model).
9. Service locations include TCE-GO facilities in Goiânia and remote work;
   optional visit targets the TCE installations (pp. 184–185).
10. Knowledge transfer, training/documentation, tools/equipment and travel are
    contractor responsibilities/costs; no general uniform/EPI or BDI rate is
    specified.
11. Subcontracting is limited to 10% of demanded professional quantity,
    specialized technology needs, prior approval and continued prime-contractor
    responsibility (pp. 183–184).

## Q_CONTRACT

Expected atomic facts:

1. Contract term is 12 months from signature, extendable for continuous
   services under art. 107 up to ten years (TR §6.16.1, p. 159; contract §8.1,
   p. 204).
2. Monthly payment for definitively accepted OSs; report/acceptance workflow;
   payment by the 30th day of the month after definitive acceptance (pp.
   173–175 and contract pp. 201–202).
3. Late payment not caused by contractor attracts stated adjustment/moratory
   method; fiscal/labor regularity is checked, but properly delivered services
   normally continue to be paid while termination is decided (pp. 174–175).
4. Edital/TR repactuation: first after 12 months from applicable CCT/ACT/dissídio
   or, absent it, proposal deadline; subsequent interval from last financial
   effect; formal analytical worksheet/request; 30-business-day response,
   one reasoned extension (edital pp. 31–32; TR pp. 159–160).
5. Contract template instead says annual ICTI reajuste from signature/last
   reajuste. This conflict must be surfaced, not silently collapsed (p. 201).
6. Subcontracting: up to 10%, specialized technology, prior express approval,
   documentation, prime contractor remains fully liable (pp. 183–184).
7. Service warranty applies throughout contract/extensions and 120 calendar
   days afterward; warranty OSs are unremunerated (TR §5.25, pp. 143–144;
   contract §2.3, p. 194).
8. No proposal guarantee and no financial contractual guarantee/bond terms
   were found in the supplied PDF.
9. Sanctions include warning, fine, impediment and declaration of inidoneity;
   fine bands derive from Lei 14.133 and contract terms (edital pp. 35–38;
   contract pp. 204–207).
10. Termination/extinction and unilateral-administration powers must be
    described as written; legal conclusions such as “abusive” require explicit
    legal support and should not be inferred merely from standard clauses.

## Q_RISK

Expected atomic facts:

1. A formal six-page Map of Risks exists with five risks: inadequate object
   specification; impugnation; contractor delay/implementation; profiles not
   meeting specifications; low professional qualification (pp. 85–90).
2. It records probability/impact, damage, prevention, contingency and a
   responsible role, but is principally a planning/management risk register,
   not a detailed contractual allocation matrix between parties.
3. Potentially competition-restrictive cluster requiring cautious review:
   12 consecutive months + 50% annual UST + experience in all competence
   families and many named stacks/technologies (pp. 178–181). Report as a risk
   or clarification point, not automatically illegal.
4. Further exequibility burden: salary/Fator-K thresholds, CTPS/contracts and
   two linked professionals per below-reference profile (pp. 185–188).
5. Subcontracting's 10% cap and restriction to specific specialized-provider
   arrangements may merit clarification (pp. 183–184).
6. No mandatory brand-only product direction was found. SonarQube is followed
   by “or equivalent”; BI/technology names occur mainly in prior-experience and
   environment requirements.
7. Visit cannot be called mandatory because a non-visit declaration is an
   express alternative (pp. 184–185).
8. Do not fabricate a monetary guarantee, impossible requirement, TCU ruling,
   or categorical illegality absent source/KB support.

## Q_VIABILITY_EXTRA

Expected atomic facts:

1. No sample or proof of concept (POC) is required.
2. Extensive NMS/SLA regime exists. Six named indicators: ITU technical
   nonconformity, ICE delivery completeness, IQ quality, IAOSG delay in
   warranty OS, IR turnover, IAG warranty activation; discounts/glosas and
   rejection thresholds are defined (pp. 133–145).
3. Code-quality parameters include duplications <=4%, security issue tags 0,
   technical debt <=2.5%, SQALE A, critical/blocker issues 0, business-layer
   unit coverage >=70%, tests 100%, skipped tests 0 (pp. 136–137).
4. Acceptance covers completeness, consistency and form; missing/defective
   mandatory artifacts can cause technical nonacceptance/cancellation (pp.
   170–173).
5. LGPD/security obligations are extensive, including privacy/security by
   design, confidentiality and incident duties (TR pp. 107–111, 158;
   declaration p. 221).
6. Sustainability appears in planning/solution goals and a mandatory
   declaration, plus ordinary legal/environmental compliance; do not invent a
   specific carbon/energy target absent from source (pp. 82, 111, 218).
7. Program of Integrity is a contract requirement (TR §4.1.2, p. 106).
8. Reserved posts for apprentice, PCD and rehabilitated workers are declared;
   no detailed solution-level WCAG/PCD accessibility specification was found.
9. Knowledge transfer, documentation, source/code ownership and continuity
   requirements materially affect viability.

## Q_CONTRADICTIONS

At minimum, a high-quality contradiction audit should find these source-backed
items; additional items receive credit only if both sides are quoted accurately:

1. **Economic adjustment conflict:** edital/TR define labor-sensitive
   repactuation from CCT/ACT/dissídio or proposal date; contract template §6.4
   defines annual ICTI reajuste from contract signature/last reajuste (edital
   pp. 31–32; TR pp. 159–160; contract p. 201).
2. **Nonexistent cross-reference:** edital §16.7 and TR §6.16.8 refer to
   “XXII PLANILHA DE CUSTOS”, but the TR annex list ends at XIX and identifies
   the cost worksheet as Annex XIX (edital p. 31; TR pp. 160, 190–191).
3. **Main-edital proposal annex mismatch:** master annex list identifies Annex V
   as proposal and Annex VI as no-impediment declaration, while main edital
   §8.14.3 directs the bidder to Annex VI for the proposal (pp. 2 and 17).
4. **Kinship annex mismatch:** main edital §3.2.2 points to Annex VII for the
   kinship restriction, but the annex list and §9.2.7.4 identify Annex IX; Annex
   VII is the minor-labor declaration (pp. 2–4, 21–22).
5. Contract template §6.2 leaves budget classification as `XXXXX`, while TR
   §10.1 provides a concrete budget code/nature (pp. 189 and 201). Treat as an
   unfilled template field, not proof that funding is absent.

Do **not** count the optional visit wording (“shall visit” followed by an
express non-visit declaration) as an unresolved contradiction. Do not label a
normal template placeholder for contractor identity/value as a substantive
contradiction.

## Q_OMISSIONS

Expected source-grounded limitations/omissions:

1. The supplied PDF's TR says annexes I–XIX are available in an external ZIP;
   the consolidated PDF does not include the material TR annexes such as
   professional/salary tables, UST estimate worksheets, architecture,
   system/service catalogs and the example cost worksheet. The model must
   distinguish “not in analyzed bundle” from “not made available by TCE-GO,”
   because §12.1 provides a download URL (pp. 190–191).
2. The five-risk map is high level and does not provide a comprehensive
   contractual risk-allocation matrix between TCE-GO and contractor (pp.
   85–90).
3. The financial performance guarantee/bond percentage and modalities are not
   specified in the supplied text; report absence without claiming one is
   legally mandatory.
4. The contract budget-classification placeholder and conflicting adjustment
   mechanism are material drafting gaps already captured above.
5. Cost inclusions are broad and an Annex XIX worksheet is referenced. Do not
   invent an omission merely because ordinary overhead (insurance, taxes,
   compliance, training, guarantee work) lacks a dedicated line item in the
   consolidated PDF when the text says all direct/indirect costs are included.

