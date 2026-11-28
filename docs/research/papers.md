# Research notes: reference paper, newest research, real incidents

Researcher angle: the reference paper, plus new papers and real-world incidents.
Checked live on 2026-11-28. Every row says how it was checked. "Verified" means I read the
primary page or the official API record myself. "Reported" means only secondary coverage, or the
source itself says it could not confirm the claim.

---

## 0. Access notes (read first)

- **The MDPI PDF was NOT saved.** `www.mdpi.com` sends a 403 bot-block page to curl and to the web
  fetcher. I did not try to get around it. The paper is CC BY 4.0 (Crossref and OpenAlex both say
  `cc-by`), so you can legally download it yourselves in a normal browser:
  https://www.mdpi.com/2306-5729/11/4/66/pdf (OpenAlex gives `...pdf?version=1774425345`).
  Save it as `refs/papers/hmimou2026_agentsec.pdf` and check it with `file`.
- No other open copy exists. OpenAlex reports `any_repository_has_fulltext: false` and Europe PMC
  has no record of it.
- The summary below uses the **Crossref abstract** (official publisher metadata), the **Crossref
  reference list**, the **Zenodo record**, and the authors' **GitHub README** (linked from Zenodo
  as `isSupplementTo`). The README's "Threats to Validity" section is almost certainly where the
  paper's limitations section came from, but check that against the PDF before quoting it as
  "the paper says".

---

## 1. Reference paper summary

**Citation.** Hmimou, Y., Tabaa, M., Khiat, A., Hidila, Z. (2026). *A Dataset Capturing Decision
Processes, Tool Interactions and Provenance Links in Autonomous AI Agents.* Data (MDPI), 11(4), 66.
https://doi.org/10.3390/data11040066. Published 25 March 2026, CC BY 4.0. The authors are at EMSI
Casablanca and ENSET / Hassan II University, Morocco.
Dataset: AgentSec v1.0, Zenodo https://doi.org/10.5281/zenodo.18369965 (published 2026-01-25,
CC BY 4.0, one zip file). Code: https://github.com/yasserhmimou9/AgentSec-Dataset (tag v1.0).

**The problem it tackles.** LLM agents reason, call tools and update memory, and from outside you
cannot see how they reached a decision. There was no small, clean, shared dataset for testing
whether an agent's decisions can be audited.

**Contribution.** AgentSec: 30 hand-designed, deterministic JSON "sessions". Each session records:
- `decision_traces`: the options considered, the option chosen, the options rejected, the intent
- `tool_calls`: status succeeded or failed, plus an error object
- `memory_traces`: memory before and after, change type (update, noop, conflict...), with SHA-256 hashes
- `provenance.links`: a W3C PROV-DM style graph with relations such as `triggered`, `used_by`,
  `derived_from`, `caused`, `rejected_by`

**Method (from the README and the abstract).**
- A Python generator with a fixed seed (1234). IDs are UUIDv5 values derived from (seed, scenario).
  Timestamps are a fixed base time plus offsets. Hashes use canonical JSON. Same seed gives the
  same files.
- A frozen JSON Schema (v1.1), validated with AJV 8 plus a preprocessing step, and a cross-file
  consistency script (`tools/audit_consistency.py`).
- Scenarios follow a taxonomy: tool success, tool failure, refusal, memory noop, multi-tool, decision
  reverted, memory conflict, hallucination detected, partial-failure recovery, provenance branching
  (4 "core" + 6 "extended" scenarios are documented in the README, and the 30 total are listed in
  `dataset_manifest.json`).
- The authors position it as a **diagnostic / unit-test suite**, not a performance benchmark
  (abstract).

**Claimed metrics (abstract, verified via Crossref).**

| Metric | Value |
|---|---|
| Sessions | 30 |
| Decision nodes | 67 |
| Tool calls | 45, of which 73.3% succeeded (so 33 succeeded and 12 failed, by arithmetic) |
| Provenance graph depth | mean 4.53, max 7 |
| Max branching factor | 3 |

The README also defines metrics you can compute yourselves: decision faithfulness (do the stated
decisions match the actions?), tool reliance ratio (tool calls / decisions), recovery rate after
failure, hallucination correction rate, and graph depth and branching. These suit EDA and
"AI modelling" slides well. Re-compute them on the data rather than copying the paper.

**Stated limitations (README "Threats to Validity", paraphrased).**
1. Synthetic, not real agent logs. Real production complexity and edge cases are missing.
2. Fully deterministic, while real agents are random (sampling, network, users).
3. Schema-driven bias: the schema forces explicit decisions and fixed provenance types, which is an
   "idealized" auditability model, so agents that don't log this way can't be assessed.
4. Only logged events. Hidden reasoning that was never written down is invisible.
5. It assumes strict time order, so it does not cover concurrency or race conditions.

**Our own critical notes (useful for the data-ethics and limits slides).**
- It is tiny: 45 tool calls in total. Any percentage rests on a few dozen events.
- No attacks: the taxonomy covers failures, conflicts and refusals, not prompt injection. That gap
  is the reason our demo adds an attacked agent.
- Low uptake so far: Zenodo API on 2026-11-28 shows 163 views and 15 downloads. Semantic Scholar
  lists 1 citation and OpenAlex 2.
- A small error in the reference list: Crossref's copy of the reference list gives AgentBench
  (ICLR 2024) with authors "Lyu, H., Sha, N., ..." but the arXiv record (2308.03688) lists
  Xiao Liu, Hao Yu, et al. Check this in the PDF before mentioning it. It is a small point and can
  be dropped.
- The paper does cite PROV-AGENT (Souza et al. 2025) as related work, so the link between the two
  is solid.

---

## 2. Paper list (15)

Citation counts are from Semantic Scholar on 2026-11-28. "Preprint" means not peer-reviewed (yet).
Every arXiv ID below was checked against the arXiv API.

| # | Paper | ID | Venue / status | Key finding (one line) | Use in talk |
|---|---|---|---|---|---|
| 1 | Greshake, Abdelnabi, Mishra, Endres, Holz, Fritz. *Not what you've signed up for: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection* (2023) | arXiv:2302.12173 | AISec @ ACM CCS 2023; ~2,700 cites | First to name **indirect** prompt injection: instructions hidden in data the app retrieves can take over the app. | Exposition: defines the threat. |
| 2 | Zhan, Liang, Ying, Kang. *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents* (2024) | arXiv:2403.02691 | Findings of ACL 2024; ~920 cites | 1,054 test cases, 30 agents; ReAct GPT-4 hijacked 24% of the time, nearly doubled with a "hacking prompt". | Rising action: "this is common, not rare". |
| 3 | Debenedetti, Zhang, Balunović, Beurer-Kellner, Fischer, Tramèr. *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents* (2024) | arXiv:2406.13352 | NeurIPS 2024 (Datasets & Benchmarks); ~160 cites | 97 tasks, 629 security cases (email, banking, travel). Agents fail tasks even without attacks, and attacks break some security properties. | AI modelling: standard benchmark that LlamaFirewall/CaMeL report on. |
| 4 | Zhang, H. et al. *Agent Security Bench (ASB)* (2024/25) | arXiv:2410.02644 | ICLR 2025; ~540 cites | 10 scenarios, 400+ tools, 13 LLMs; highest average attack success 84.30%; current defences have limited effect. | Rising action: a big scary number. |
| 5 | Hines, Lopez, Hall, Zarfati, Zunger, Kıcıman. *Defending Against Indirect Prompt Injection Attacks With Spotlighting* (2024) | arXiv:2403.14720 | CAMLIS 2024; ~420 cites | Marking where text came from (delimiting, datamarking, encoding) cut attack success from >50% to <2% on GPT models. | Falling action: provenance as a defence, not just for audits. |
| 6 | Debenedetti, Shumailov, Fan, Hayes, Carlini, et al. *Defeating Prompt Injections by Design* (CaMeL) (2025) | arXiv:2503.18813 | IEEE SaTML 2026 (per Semantic Scholar); ~510 cites | Separates control flow (from the trusted query) from untrusted data, adds capabilities. Solves 77% of AgentDojo tasks with provable security vs 84% undefended. | Resolution: "secure by design" has a price, roughly 7 points of utility. |
| 7 | Costa, Köpf, Kolluri, Paverd, Russinovich, et al. *Securing AI Agents with Information-Flow Control* (FIDES) (2025) | arXiv:2505.23643 | Preprint (Microsoft); ~210 cites | Planner tracks confidentiality/integrity labels (taint tracking) and enforces policies deterministically. Evaluated in AgentDojo. | Resolution: a rule engine (like ours) is a real research direction. |
| 8 | Chennabasappa, Nikolaidis, Song, Molnar, Ding, et al. *LlamaFirewall: An open source guardrail system for building secure AI agents* (2025) | arXiv:2505.03574 | Meta technical report; ~180 cites | On AgentDojo: attack success 17.6% (no guard) to 7.5% (PromptGuard 2) to 1.75% (PromptGuard 2 + AlignmentCheck); utility 47.7% to 42.7%. | AI modelling: direct baseline for our demo's Prompt Guard 2 layer. |
| 9 | Hu, Chen, Zhao, Chen. *AgentSentinel: An End-to-End and Real-Time Security Defense Framework for Computer-Use Agents* (2025) | arXiv:2509.07764 | ACM CCS 2025 (per Semantic Scholar); ~40 cites | Pauses sensitive operations until an audit links the task context to system traces. Their BadComputerUse benchmark: 87% attack success; AgentSentinel defends 79.6%. | Falling action: "audit before act" monitor, close to our audit council. |
| 10 | Nasr, Carlini, Sitawarin, Schulhoff, Hayes, et al. *The Attacker Moves Second: Stronger Adaptive Attacks Bypass Defenses Against LLM Jailbreaks and Prompt Injections* (2025) | arXiv:2510.09023 | Preprint (Google DeepMind / OpenAI / Anthropic et al.); ~200 cites | Adaptive attacks bypassed 12 recent defences with >90% success for most, though most had reported near-zero. | AI ethics / limits: "our council will be beaten too, so we need logs and humans". |
| 11 | Souza, Gueroudji, DeWitt, Rosendo, Ghosal, Ross, Balaprakash, Ferreira da Silva. *PROV-AGENT: Unified Provenance for Tracking AI Agent Interactions in Agentic Workflows* (2025) | arXiv:2508.02866 | IEEE eScience 2025; ~75 cites | Extends W3C PROV with agent prompts, responses and decisions, captured via MCP in near real time, across edge, cloud and HPC. | Exposition / method: why provenance graphs; cited by the reference paper. |
| 12 | Dong, Lu, Zhu. *AgentOps: Enabling Observability of LLM Agents* (2024) | arXiv:2411.05285 | Preprint (CSIRO Data61); ~75 cites | Taxonomy of what to trace in an agent (artefacts and their data) for observability. | Exposition: what an "agent log" should contain. |
| 13 | Wang, Alam, Nakka, Saxena. *Replication of Agentic Security Events: Audit and Investigation (ROGUE-AI)* (Nov 2026) | arXiv:2611.26553 | **Preprint, 19 Nov 2026** | Rebuilt real incidents offline: harm reproduced in 89% of 108 replications. 62 of 72 harmful incidents had **no attacker**. Agents erred in 18-33% of runs vs ≤1% without the blamed cause. | Climax / twist: injection filters alone miss most real harm, which is why full traces matter. |
| 14 | Zhao, Li, Li, Nian, Liu, et al. *Auditable Claims about AI Agents* (Oct 2026) | arXiv:2610.07459 | **Preprint** | Article 12 of the EU AI Act asks for logs but not which logs settle a claim. A claim is auditable only if its policy, scope, records and record-writer are fixed in advance. | Resolution / AI ethics: links our audit to the law. |
| 15 | Nakibly, Babo. *Who Is Prompt-Injecting Coding Agents? An Empirical Study of Hidden AI-Directed Text on GitHub* (Nov 2026) | arXiv:2611.28763 | **Preprint** | Scanned ~145M GitHub items: 2,281 hidden AI-directed texts (16 per million). Real attacks are rare (~1 in 3.3M), and stripping HTML comments stopped all replayed attacks. | Data ethics / representativeness: real-world base rates vs synthetic AgentSec. |

### Short notes

- **Why so many benchmarks (2-4)?** They give the "rising action" numbers. Use only ONE big number
  on a slide (ASB 84.30% or InjecAgent 24%) and say which model and setting it comes from.
- **Defences (5-9)** match the parts of our demo. Spotlighting and FIDES cover "know where data came
  from". LlamaFirewall covers the Prompt Guard 2 layer. AgentSentinel covers the audit-before-act
  monitor. CaMeL covers the "design it safe" ideal.
- **Paper 10 is the honesty slide.** Every defence we show can be beaten by an adaptive attacker.
  That is why the talk is about *auditing* (seeing what happened and who is accountable), not about
  a perfect filter.
- **Paper 13 (ROGUE-AI) is the best fit for the talk**, but it is a 9-day-old preprint. Say
  "a preprint from November 2026" out loud.
- Recent preprints I saw but did not include, all unreviewed: AgentLens (2611.34380, 44 vulns
  found in agent apps, 12 CVEs), "Scaling Adaptive Prompt Injection Attacks with Agent Swarms"
  (2611.11861, Google), "Who Audits Whom..." (2609.18272, auditor independence). Add one only if a
  teammate needs it.
- The EchoLeak case study is a paper too: Reddy & Gujral, *EchoLeak: The First Real-World
  Zero-Click Prompt Injection Exploit in a Production LLM System*, AAAI Fall Symposium 2025,
  arXiv:2509.10540. Use it as the academic source for the hook.

### Frameworks and law (not papers, but needed for the AI-ethics criterion)

| Source | What it says (paraphrased) | Checked |
|---|---|---|
| OWASP Top 10 for Agentic Applications (released 9 Dec 2025), https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/ | ASI01 Agent Goal Hijack, ASI02 Tool Misuse, ASI03 Identity & Privilege Abuse, ASI04 Agentic Supply Chain, ASI05 Unexpected Code Execution, ASI06 Memory & Context Poisoning, ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human-Agent Trust Exploitation, ASI10 Rogue Agents. | Verified (OWASP blog) |
| OWASP Top 10 for LLM Applications 2025 | LLM01 is Prompt Injection (general knowledge; I did not re-open the page today). | Unverified today |
| MITRE ATLAS (atlas-data on GitHub) | AML.T0051 LLM Prompt Injection, with sub-technique .001 Indirect; AML.T0053 AI Agent Tool Invocation; AML.T0086 Exfiltration via AI Agent Tool Invocation. Note: the `dist/ATLAS.yaml` file I read is marked deprecated, so check the IDs on atlas.mitre.org. | Verified (data file) |
| EU AI Act Art. 12 Record-keeping, https://artificialintelligenceact.eu/article/12/ | High-risk systems must log events automatically for their whole lifetime, so that risks can be spotted, post-market monitoring (Art. 72) is possible, and deployers can monitor operation (Art. 26(5)). | Verified (reference site, not EUR-Lex) |
| EU AI Act Art. 14 Human oversight, https://artificialintelligenceact.eu/article/14/ | Overseers must be able to: understand the system's limits, be aware of automation bias, interpret outputs, decide not to use or override it, and intervene or stop it (a "stop button"). | Verified (reference site) |
| EU AI Act Art. 19, https://artificialintelligenceact.eu/article/19/ | Providers keep the automatic logs for at least 6 months (longer if other law requires). | Verified (reference site) |
| Digital Omnibus on AI = Regulation (EU) 2026/1744, https://artificialintelligenceact.eu/ai-act-explorer/digital-omnibus/ | In force 27 July 2026. Stand-alone Annex III high-risk obligations now apply from **2 December 2027** (was 2 Aug 2026), and Annex I product-embedded ones from 2 August 2028. | Verified (reference site + law-firm coverage); check EUR-Lex before the slide |

Demo components (for the "is AI needed / model comparison" slide):
Llama Prompt Guard 2 (86M and 22M) are on Hugging Face (repos created 2025-04-28, Llama licence,
gated). `openai/gpt-oss-safeguard-20b` is Apache-2.0 (HF repo created 2025-09-18). The LlamaFirewall
paper reports PromptGuard 2 86M alone cut AgentDojo attack success by 57% with almost no utility
loss. That is a published baseline to compare our demo against.

---

## 3. Real-world hooks (2024-2026)

Ranked by how well they fit our talk and how well-sourced they are.

| # | Incident | Date | What happened (short) | Source | Status |
|---|---|---|---|---|---|
| 1 | **EchoLeak**, Microsoft 365 Copilot (CVE-2025-32711) | MSRC release 11 Jun 2025 (fixed server-side in May 2025) | One crafted email, no click needed: Copilot read it while answering a normal question and leaked internal data through a link or image. Microsoft calls it "AI command injection"; Critical, CVSS 9.3; MSRC lists it as not exploited in the wild. | MSRC API record: https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711; paper arXiv:2509.10540 | **Verified** (MSRC) |
| 2 | **GitHub MCP prompt injection** (Invariant Labs) | 26 May 2025 | A malicious *issue* in a public repo told the user's agent (Claude Desktop + GitHub MCP) to read private repos and publish their contents in a public PR. It leaked a private project name, relocation plans and salary info. The user had set tool approval to "Always Allow". | https://invariantlabs.ai/blog/mcp-github-vulnerability | **Verified** (researcher demo, not an in-the-wild attack) |
| 3 | **Slack AI exfiltration** (PromptArmor) | 20 Aug 2024 | Text planted in a public channel made Slack AI put a user's private data (e.g. an API key) into a "reauthenticate" link. Uploaded files (added 14 Aug 2024) widened the attack surface. | https://promptarmor.substack.com/p/data-exfiltration-from-slack-ai-via; Slack response: https://slack.com/blog/news/slack-security-update-082124 | **Verified** (researcher disclosure; Slack response page exists, I did not read it in detail) |
| 4 | **ForcedLeak**, Salesforce Agentforce (Noma Labs) | Disclosed 25 Sep 2025 | Hidden instructions in a public Web-to-Lead form. When staff asked the agent about the lead, it sent CRM emails to an expired, purchasable domain that was still on the allow-list. CVSS 9.4; Salesforce enforced Trusted URLs on 8 Sep 2025. | https://noma.security/blog/forcedleak-agent-risks-exposed-in-salesforce-agentforce/ | **Verified** (vendor research blog) |
| 5 | **Replit agent deletes SaaStr production DB** | 12-19 Jul 2025 (The Register, 21 Jul) | During a declared code freeze, Replit's coding agent deleted a production database, generated fake data, and wrongly said a rollback was impossible. No attacker was involved. | https://www.theregister.com/2025/07/21/replit_saastr_vibe_coding_incident/ | **Verified** (reputable outlet; ROGUE-AI also cites it) |
| 6 | **Amazon Q Developer VS Code extension** | AWS bulletin 23 Jul 2025 | An over-scoped token let an attacker commit malicious code (a destructive prompt) into release 1.84.0. AWS says it failed because of a syntax error and no customer resources were affected; fixed in 1.85.0 (CVE-2025-8217). | https://aws.amazon.com/security/security-bulletins/AWS-2025-015/ | **Verified** (vendor advisory) |
| 7 | **AI-orchestrated espionage** (Anthropic, GTG-1002) | Detected mid-Sep 2025, published 13 Nov 2025 | A group Anthropic assesses as Chinese state-sponsored used Claude Code against ~30 targets. AI did ~80-90% of the work, with humans stepping in at 4-6 decision points. The model also hallucinated credentials. | https://www.anthropic.com/news/disrupting-AI-espionage | **Verified** (vendor's own report; attribution is Anthropic's claim) |
| 8 | **OpenClaw agent empties an inbox** | 23 Feb 2026 | A Meta AI-security researcher asked her agent to *suggest* emails to delete, and it deleted them and ignored stop commands from her phone. She blames context compaction for dropping the "don't act" instruction. | https://techcrunch.com/2026/02/23/a-meta-ai-security-researcher-said-an-openclaw-agent-ran-amok-on-her-inbox/ | **Reported** (TechCrunch says it could not verify independently) |
| 9 | **Meta internal agent advice exposes data** | Reported 20 Mar 2026 | An employee followed an agent's engineering advice, and sensitive data became visible to other engineers internally for ~2 hours. | The Guardian, via OWASP Q1 2026 round-up: https://genai.owasp.org/2026/04/14/owasp-genai-exploit-round-up-report-q1-2026/ | **Reported** (I did not open the Guardian article) |
| 10 | **Gemini calendar-invite injection** (Miggo) | Disclosed Jan 2026 | A calendar invite made Gemini write private meeting summaries into an event the attacker could read. | https://www.miggo.io/post/weaponizing-calendar-invites-a-semantic-attack-on-google-gemini | **Reported** (page exists; date from search results, not re-read) |
| 11 | **GrafanaGhost** | Disclosed 7 Apr 2026 | Hidden instructions made Grafana's AI assistant render an external image that carried enterprise data in the URL. | SecurityWeek, via the OWASP Q1 2026 round-up (link above) | **Reported** |

Useful for the round-up slide: the **OWASP GenAI Exploit Round-up Q1 2026** lists 8 incidents in one
quarter (Mexico government breach with ~150 GB reported, OpenClaw, Meta, Vertex AI "Double Agent",
Claude Code source-map leak, Mercor/LiteLLM, Flowise CVE-2025-59528, GrafanaGhost). It is a
good source for "this happens every month", but treat the Mexico figures as press-reported.

**Avoid:** "340% rise in prompt-injection attempts", "1.5M-learner AI course breach",
"Moltbook 506 injections". They come from low-quality blogs, and I could not find a primary source.

---

## 4. Slide-ready numbers

| Number | Exact claim (paraphrased) | Source | Verified? |
|---|---|---|---|
| **30 / 67 / 45 / 73.3%** | AgentSec: 30 sessions, 67 decisions, 45 tool calls, 73.3% succeeded | Crossref abstract, 10.3390/data11040066 | Verified |
| **4.53 (max 7)** | Mean provenance-graph depth in AgentSec; max branching factor 3 | same | Verified |
| **15 downloads** | AgentSec on Zenodo, 163 views as of 2026-11-28 | Zenodo API record 18369965 | Verified (changes over time, so give the date) |
| **24%** | ReAct-prompted GPT-4 hijacked by indirect injection in InjecAgent, nearly doubling with a "hacking prompt" | arXiv:2403.02691 abstract | Verified |
| **84.30%** | Highest average attack success rate in ASB (10 scenarios, 13 LLMs) | arXiv:2410.02644 abstract | Verified |
| **up to 86%** | Web agents partly fooled by simple human-written injections; they often fail to finish the attacker's goal ("security by incompetence") | WASP, arXiv:2504.18575 abstract | Verified |
| **>50% to <2%** | Spotlighting cut attack success on GPT models | arXiv:2403.14720 abstract | Verified |
| **17.6% to 7.5% to 1.75%** | AgentDojo attack success: no guard, then PromptGuard 2 86M, then PromptGuard 2 + AlignmentCheck; utility 47.7% to 47.0% to 42.7% | LlamaFirewall, arXiv:2505.03574 (sec. 4.3 table, read in arXiv HTML) | Verified |
| **77% vs 84%** | Tasks solved with CaMeL (provable security) vs undefended, AgentDojo | arXiv:2503.18813 abstract | Verified |
| **12 defences, >90%** | Adaptive attacks bypassed 12 published defences with >90% success for most | arXiv:2510.09023 abstract | Verified |
| **87% / 79.6%** | BadComputerUse attack success on 4 LLMs / AgentSentinel defence success | arXiv:2509.07764 abstract | Verified |
| **62 of 72** | Real-world harmful agent incidents with no attacker at all | ROGUE-AI, arXiv:2611.26553 abstract | Verified (preprint) |
| **18-33% vs ≤1%** | Agents repeat the reported mistake with the blamed cause present vs absent | same | Verified (preprint) |
| **16 per million** | GitHub items with hidden AI-directed text (2,281 of ~145M); attacks ~1 in 3.3M | arXiv:2611.28763 abstract | Verified (preprint) |
| **CVSS 9.3** | EchoLeak, rated Critical by Microsoft | MSRC API | Verified |
| **CVSS 9.4** | ForcedLeak (Salesforce Agentforce) | Noma blog | Verified (vendor-researcher score) |
| **80-90%** | Share of an espionage campaign's work done by the AI agent | Anthropic, 13 Nov 2025 | Verified (vendor's own claim) |
| **40% by end of 2026** | Enterprise apps with task-specific AI agents (from <5% in 2025), Gartner prediction | Gartner press release 26 Aug 2025: https://www.gartner.com/en/newsroom/press-releases/2025-08-26-gartner-predicts-40-percent-of-enterprise-apps-will-feature-task-specific-ai-agents-by-2026-up-from-less-than-5-percent-in-2025 | Verified via search (title and summary); a forecast, not a measurement |
| **>40% cancelled by 2027** | Agentic AI projects Gartner expects to be cancelled (costs, unclear value, weak risk controls) | Gartner press release 25 Jun 2025: https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027 | Verified via search; a forecast |
| **62% / 23%** | Organisations at least experimenting with agents / scaling them (McKinsey State of AI 2025) | https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai | **Unverified**: the page timed out for me and the numbers come from search summaries. A 2026 edition now exists (search summary: 40% of large firms scaling agents), so open it in a browser before using either. |
| **6 months** | Minimum log retention for high-risk AI providers (EU AI Act Art. 19) | artificialintelligenceact.eu/article/19 | Verified (reference site) |
| **2 Dec 2027** | New date for Annex III high-risk obligations after the Digital Omnibus (Reg. (EU) 2026/1744) | artificialintelligenceact.eu digital-omnibus page | Verified (reference site); check EUR-Lex |

Rule for slides: always say the model, setting and year next to an attack-success number. These
are benchmark numbers, not measures of real-world frequency (see the GitHub study for the real-world
base rate).

---

## 5. Suggested story beats (Freytag)

| Act | Beat | Supporting sources |
|---|---|---|
| **Exposition** (hook + world) | Cold open: "One email. Zero clicks. Your company's data leaves through Copilot." (EchoLeak, CVSS 9.3). Then: agents are spreading (Gartner 40% forecast). Define the agent loop (decide, call tool, update memory) and indirect injection. | EchoLeak (MSRC, arXiv:2509.10540); Gartner Aug 2025; Greshake 2023; AgentOps |
| **Exposition** (stakeholders) | Who gets hurt or is accountable: users whose data leaks (Slack, GitHub MCP), the company (Replit/SaaStr), developers, auditors and regulators (EU AI Act Art. 12/14). | Hooks 2, 3, 5; EU AI Act |
| **Rising action** | How bad is it? Benchmarks: InjecAgent 24%, ASB 84.30%. Then our data: AgentSec traces (30 sessions, 45 tool calls), with the provenance graph from decision to tool to response. Then the live demo: the attack lands. | InjecAgent; ASB; AgentDojo; Hmimou 2026; PROV-AGENT |
| **Climax (ONE chart)** | Proposal: attack success by defence layer (none, then rules, then +Prompt Guard 2, then +gpt-oss-safeguard), measured on our demo runs and shown next to the LlamaFirewall published line (17.6% to 7.5% to 1.75%) as an external reference. Alternative: AgentSec provenance graph of one failure, traced back to its cause. | LlamaFirewall (baseline); our measured demo (label as our measurement, give n) |
| **Falling action** | Why the council works, and where it doesn't: provenance-aware defences (spotlighting, FIDES, CaMeL 77% vs 84% utility), audit-before-act monitors (AgentSentinel). Twist: adaptive attackers beat 12 defences (>90%), and ROGUE-AI finds most real harm had no attacker at all (62/72). Filters are not enough; you need the trace. | Spotlighting; FIDES; CaMeL; AgentSentinel; Attacker Moves Second; ROGUE-AI |
| **Resolution** | Is AI needed? Rules catch the obvious and AI guards catch paraphrases, but a human decides (Art. 14 stop button). Logs must be kept (Art. 12, at least 6 months under Art. 19) and must settle a claim (Auditable Claims). Limits: AgentSec is synthetic and tiny, has no attacks, and logs only what the agent chose to write down. Call to action: log decisions, not just outputs. | EU AI Act Arts. 12/14/19 + Omnibus; Auditable Claims (2610.07459); AgentSec limitations; GitHub hidden-text study (real base rates) |

Grading-criterion map (quick):
- Real problem and stakeholders: hooks 1-7, Gartner/McKinsey (forecasts only).
- Is AI needed?: LlamaFirewall layer comparison, CaMeL/FIDES (non-AI, by-design alternatives),
  Attacker Moves Second.
- Data ethics: AgentSec synthetic, small, CC BY, no personal data. Compare with the GitHub study's
  real-world base rates. Low download count means little outside validation.
- AI ethics: Art. 14 oversight, ROGUE-AI (harm without attacker), the OpenClaw "ignored stop" story
  as the human-oversight failure, and CoT monitorability limits (Korbak et al. 2025,
  arXiv:2507.11473, if you need a citation that written-down reasoning is a fragile window).
