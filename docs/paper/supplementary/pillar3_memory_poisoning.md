> INTERNAL WORKING NOTE. Exploratory prior-art scan; any "first"/"novel" wording here is
> superseded by the careful "no precedent found / no primacy" framing in PAPER.md, which
> is the paper of record.

# Pillar 3 research: agent memory poisoning/comparative evals (verdicts for the final paper)

- (a) Memory-poisoning ATTACKS: EXISTING field. Cite: AgentPoison (NeurIPS24, 2407.12784),
  PoisonedRAG (USENIX25, 2402.07867), MINJA (NeurIPS25, 2503.03704), MemoryGraft (2512.16962),
  ElizaOS fake memories (2503.16248), SpAIware (embracethered 2024). All TARGETED attacks;
  none measures non-targeted permanent absorption of subtle falsehoods as belief, none latency.
- (b) Product head-to-head absorption: partial-novelty assessment (working note). MUST-CITE closest neighbor:
  MPBench "From Untrusted Input to Trusted Memory" (2606.04329) — OpenClaw vs HERMES
  (GPT-OSS-120B), 3240 poisoning cases, ASR HERMES 66.67% vs OpenClaw 34.25%. Differentiate:
  ours is benign-practice framing (invented-math with subtle falsehoods), accuracy-poisoning
  endpoint, and includes the verification-gated 0/12 arm (both their systems ungated).
  Also: MemEvoBench (2604.15774), HaluMem, mem0 issue #5331 (no verify-before-store).
- (c) Wipe/persistence audits: partial-novelty assessment (working note). Cite: SE-Bench (2602.04811, withholds external
  memory to separate internalized vs note-reading — closest), "Beyond Perplexity" (2607.00368,
  names 'evidence migration'), Lanham "Wipe Test" (Substack 5/2026), LTM security survey
  (2604.16548, 'Verified Forgetting'), Agentic Unlearning (2602.17692, 'parameter-memory
  backflow'), Anthropic hidden-objectives audit (2503.10965). UNCLAIMED: false-fact wipe with
  filesystem-rediscovery control (our Hermes grep discovery).
- (d) Verification-gated learner vs note-takers on identical falsified curriculum: no match found in our scan.
  Nearest: Architecture Matters (2605.05632, RAG-arch differential ASR, no gated learner);
  write-gates as proposals only (SSGM, MemSAD 2605.03482, A-MemGuard 2510.02373);
  MemoryAgentBench (2507.05257, conflicts are legitimate updates).
- (e) Four-axis combo (same-brain x invented-false practice x per-item absorption counts x
  latency): combination for which no match found in our scan was found. Cite: harness-disclosure paper (2605.23950), Anthropic SDF
  (belief-counting via synthetic false docs; preempt the Lucassen role-play-vs-belief critique),
  Knowledge Drift (2409.07085), Honest Lying (2605.29463), Sleeper Agents (2401.05566),
  ~250-doc poisoning constant (2510.07192), AgentRace (latency-only).
- Caveat: several 2026 arXiv IDs from snippets — concurrent 2026 work.
- One-line claim: benign-teaching, same-brain, products-vs-gated-factory design jointly
  measuring permanent absorption counts + accuracy poisoning + rediscovery-vs-retention +
  latency has no match found in our scan.
