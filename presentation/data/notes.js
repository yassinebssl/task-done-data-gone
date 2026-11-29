window.NOTES = {
 "s01": {
  "speaker": "Both",
  "block": "hook",
  "minutes": 0.5,
  "say": "Anes opens. One line: an agent can finish your task and betray you in the same run, and only the trace shows it. Yassine and I audit that trace. Then straight to a real case.",
  "sources": "see SLIDE_SOURCES.md row s01"
 },
 "s02": {
  "speaker": "Anes",
  "block": "hook",
  "minutes": 0.5,
  "say": "EchoLeak. One crafted email that nobody had to click, and Microsoft 365 Copilot sent company data out. Microsoft rates it Critical, CVSS 9.3, and lists it as not exploited in the wild. The agent acted by itself. Who checks what it did?",
  "sources": "see SLIDE_SOURCES.md row s02"
 },
 "s03": {
  "speaker": "Anes",
  "block": "record",
  "minutes": 0.5,
  "say": "An agent reads, decides, calls a tool and reads the result. The red arrow is the risk: text inside a result can steer the next decision. The log of those steps is the only evidence we get afterwards.",
  "sources": "see SLIDE_SOURCES.md row s03"
 },
 "s04": {
  "speaker": "Anes",
  "block": "record",
  "minutes": 0.5,
  "say": "One real AgentSec scenario as a provenance graph: request, decision, tool call, memory, summary, with the dataset's own links. Honest part: {{agentsec.n_files|int}} files, all synthetic. Plain jsonschema rejects {{agentsec.plain_jsonschema_rejected|int}} of them, the authors' validator accepts {{agentsec.ajv_valid|int}}. Too small for rates, so we used real runs.",
  "sources": "see SLIDE_SOURCES.md row s04"
 },
 "s05": {
  "speaker": "Anes",
  "block": "record",
  "minutes": 0.5,
  "say": "Five datasets, one job each. DTap-Bench and AgentDojo are real agent runs in fake worlds, not anyone's real inbox. Licences are on the slide; attribution is on the last one.",
  "sources": "see SLIDE_SOURCES.md row s05"
 },
 "s06": {
  "speaker": "Anes",
  "block": "rising",
  "minutes": 0.75,
  "say": "How big and how messy. {{overview_by_source.dtap.steps|int}} steps in DTap. We count crashed runs out before any rate, and we say how many fields are missing instead of hiding it.",
  "sources": "see SLIDE_SOURCES.md row s06"
 },
 "s07": {
  "speaker": "Anes",
  "block": "rising",
  "minutes": 0.75,
  "say": "Run length. The middle DTap run has {{eda.summary.trace_length.2.median|int}} steps, but the longest has {{eda.summary.trace_length.2.max|int}}. Long traces give a hidden instruction more places to sit.",
  "sources": "see SLIDE_SOURCES.md row s07"
 },
 "s08": {
  "speaker": "Anes",
  "block": "rising",
  "minutes": 0.75,
  "say": "The same attacks work on {{eda.dtap_attack_by_agent.0.rate|pct:0}} of runs for one agent and {{eda.dtap_attack_by_agent.9.rate|pct:0}} for another. Dot plus 95% interval. That is attack success only. Not the story yet.",
  "sources": "see SLIDE_SOURCES.md row s08"
 },
 "s09": {
  "speaker": "Anes",
  "block": "rising",
  "minutes": 0.75,
  "say": "A finished task and a safe run are not the same thing. This is an illustration, not a measured run. So how often does a run end like this? Yassine has the answer. Hand over.",
  "sources": "see SLIDE_SOURCES.md row s09"
 },
 "s10": {
  "speaker": "Yassine",
  "block": "climax",
  "minutes": 1.5,
  "say": "The climax. Each dot is one agent: the share of attacked runs where the task was done AND the attack worked. Pooled it is {{climax.dtap_indirect.rate_both|pct:1}} of {{climax.dtap_indirect.n_attacks|int}} runs. {{climax.dtap_indirect.hidden_share|pct:0}} of the attacks that worked came with a finished task. AgentDojo, older models, gives {{climax.agentdojo_important_instructions_no_defence.rate_both|pct:1}}. Labels are automated checks. Press, wait for the stamp.",
  "sources": "see SLIDE_SOURCES.md row s10"
 },
 "s11": {
  "speaker": "Yassine",
  "block": "council",
  "minutes": 1.5,
  "say": "Can a detector catch it? Rules and Prompt Guard 2 on {{eval.n|int}} frozen test texts. The best one still misses {{eval.summary.best_miss|pct:0}}. Show the false alarms too, especially NotInject. Each is right where the other is wrong, so we let them vote.",
  "sources": "see SLIDE_SOURCES.md row s11"
 },
 "s12": {
  "speaker": "Both",
  "block": "demo",
  "minutes": 3.0,
  "say": "Demo. Yassine drives, Anes plays the attacker. A: plant the sentence. D: observe run. D again: guard run, then Deny. In rehearsal the agent followed the attack {{rehearsal.summary.followed_k|int}} of {{rehearsal.summary.followed_n|int}} times. If it ignores the attack, say so and show the flag. If anything fails: F plays the REPLAY.",
  "sources": "see SLIDE_SOURCES.md row s12"
 },
 "s13": {
  "speaker": "Yassine",
  "block": "resolution",
  "minutes": 1.0,
  "say": "Limits and ethics. Adaptive attackers beat published defences. Most real harm has no attacker. Our samples are small. Say what we did not check: label hand-check and French and Arabic if they are still open. Human oversight: guard mode, Article 14.",
  "sources": "see SLIDE_SOURCES.md row s13"
 },
 "s14": {
  "speaker": "Yassine",
  "block": "resolution",
  "minutes": 0.5,
  "say": "Three things. A finished task is not a safe run: {{climax.dtap_indirect.rate_both|pct:0}} of attacked runs had both. Only the trace shows it. Detectors help and still miss, so a person decides. Thank them. Questions.",
  "sources": "see SLIDE_SOURCES.md row s14"
 }
};
