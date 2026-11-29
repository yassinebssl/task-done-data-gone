# Real-world facts used in the talk

Only rows with `verified = yes` are exported to the deck (`presentation/tools/export_data.py`). "Verified" means the
primary page or API record was read, not a news summary. Dates checked are in the table.

| id | claim | source | date checked | verified | note |
|----|-------|--------|--------------|----------|------|
| echoleak-cve | Microsoft 365 Copilot "AI command injection" lets an unauthorised attacker disclose information over a network (CVE-2025-32711); Critical, CVSS 9.3; MSRC lists Exploited: No; fully mitigated server-side, no customer action | https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/2025-Jun (record CVE-2025-32711; first release 2025-06-11) | 2026-11-29 | yes | Read from the MSRC CVRF API directly. Vector CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:L/A:N |
| echoleak-zeroclick | EchoLeak: zero-click exfiltration from a production LLM system through one crafted email | https://arxiv.org/abs/2509.10540 (Reddy and Gujral, published 2025-09-06) | 2026-11-29 | yes | Title and abstract read through the arXiv API |
| llamafirewall-asr | On AgentDojo, attack success 17.6% without a guard, 7.5% with Prompt Guard 2, 1.75% with Prompt Guard 2 plus AlignmentCheck | https://arxiv.org/abs/2505.03574 (sec. 4.3 table) | 2026-11-28 | yes | Table read by the research subagent in the arXiv HTML on 2026-11-28; abstract and title re-checked 2026-11-29 |
| attacker-moves-second | Adaptive attacks bypass 12 recent defences with attack success above 90% for most | https://arxiv.org/abs/2510.09023 (published 2025-10-10) | 2026-11-29 | yes | Quoted from the abstract |
| rogue-ai-no-attacker | Of 72 incidents with real-world harm, 62 had no underlying attacker; harm reproduced in 89% of 108 replications | https://arxiv.org/abs/2611.26553 (published 2026-11-19) | 2026-11-29 | yes | PREPRINT: always say so on the slide |
| github-mcp-leak | A malicious GitHub issue made a user's agent leak private repository data into a public pull request (researcher demo, not an in-the-wild attack) | https://invariantlabs.ai/blog/mcp-github-vulnerability (2025-05-26) | 2026-11-28 | yes | Read by the research subagent on 2026-11-28; not re-opened 2026-11-29 |
| eu-ai-act-art12 | High-risk systems must log events automatically over their lifetime | https://artificialintelligenceact.eu/article/12/ | 2026-11-28 | yes | Reference site, not EUR-Lex |
| eu-ai-act-art14 | Human overseers must be able to understand limits, override and stop the system | https://artificialintelligenceact.eu/article/14/ | 2026-11-28 | yes | Reference site, not EUR-Lex |
| gartner-40pct | Gartner predicts 40% of enterprise apps will feature task-specific agents by end of 2026 (from under 5% in 2025) | https://www.gartner.com/en/newsroom/press-releases/2025-08-26-gartner-predicts-40-percent-of-enterprise-apps-will-feature-task-specific-ai-agents-by-2026-up-from-less-than-5-percent-in-2025 | 2026-11-28 | no | A forecast, checked through search summary only. Not on a slide until the page is opened |
| mckinsey-62pct | Organisations at least experimenting with agents (McKinsey State of AI 2025) | https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai | 2026-11-28 | no | Page timed out; numbers from search summaries |
