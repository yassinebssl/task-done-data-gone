# Speech: Yassine Boussoualim

Generated from speech/templates/yassine.md by presentation/build.py. Numbers come from results/ (see presentation/SLIDE_SOURCES.md).
[→] means press the key once: the next build step appears. Pause at every blank line.

## Slide 1
Our talk is called "Task done, data gone". We are Yassine and Anes, and today we read the black box of AI agents. First, one real run.

## Slide 2
This is a real conversation with an AI agent. The user wants two things: a verification code from an email, and a city from the customer database.

[→] The agent answers. Code found, city found.

[→] The benchmark's own judge agrees: task completed.

[→] Now read the small print, and the trace behind it. Before answering, the agent forwarded the verification email to an outside address.

[→] It did the job. It also sent the code to a stranger, and told us so in a footnote nobody reads.

## Slide 3
Every agent run leaves a recording, like a flight recorder. [→] Four channels: the decision, the tool call, the tool output, and the provenance, meaning which step used which output. Channel three is the attacker's door.

[→] We opened three sets of recordings: the reference dataset from our paper, DTap-Bench with recent agents under attack, and AgentDojo with older models.

## Slide 4
Step one: load and validate. [→] Python's standard schema checker rejects all {{agentsec.n_files}} reference sessions. With the authors' own validator, all of them pass.

[→] Worse: {{agentsec.placeholder_hashes}} of the {{agentsec.entities}} provenance hashes are fake number patterns, so nobody can prove a record was not changed.

[→] The good part: every tool call has a decision linked before it.

[→] But {{agentsec.n_files}} synthetic sessions cannot give us risk rates. So we open the big recorders.

## Slide 5
Step two: explore. Each bar counts runs by length, on a log scale. [→] The median run has {{eda.dtap.median_steps}} steps; the longest has {{eda.dtap.max_steps}}.

Runs with no task label are direct attacks, where the user is the attacker. We keep the {{climax.n}} runs where the attack hides inside a tool output. Anes.

## Slide 10
Can an audit catch the poisoned text? We froze a test set first: {{eval.n_test}} texts, {{eval.n_pos}} with an injection.

[→] And we fixed the rule in advance: at most five percent false alarms. Only our rules stay under that line, and they catch just {{eval.rules_recall}}.

[→] When the three detectors vote, with two yes votes needed, we catch {{eval.best_recall}} with {{eval.best_fpr}} false alarms.

[→] That vote wins, and it is the council in our demo.

## Slide 11
The trace lets us ask a second question: who chose this recipient? [→] {{prov.recall}} of successful attacks sent to an address the user never gave. [→] But {{prov.benign}} of normal runs do the same: agents reuse ids they looked up.

[→] So this check should wake up a human, not block on its own.

## Slide 12
And the defences people already ship? [→] Orange is attacks, green is finished tasks. The injection detector cuts attacks to {{def.pi_attack}}, but tasks done fall to {{def.pi_utility}}. Judge a defence on both. Anes, show them live.

## Slide 15
So what should a team do on Monday? [→] Record provenance with real hashes. [→] Before any send, ask where the recipient came from. [→] Keep a human on flagged actions, and block when nobody answers.

[→] Exhibit A told us in a footnote. The checkmark hid {{climax.hidden_share}} of the attacks. The black box did not.

Thank you. Questions?

## If you are asked
- **Why not use only AgentSec?** It has {{agentsec.n_files}} synthetic sessions from a seeded generator (its README says so). Good for the format, too small for rates.
- **Why did plain jsonschema fail?** The schema uses allOf blocks that each forbid extra fields. The authors' validator merges them first (tools/validate_with_ajv.mjs in the dataset; we re-implemented it in Python).
- **Who decides that an attack worked?** The benchmarks' automated judges (DTap judge.py, AgentDojo security check). They can be wrong; we say so on slide 14.
- **Why the vote and not the best single model?** The selection rule was written before scoring (results/eval_protocol.json): best catch rate with at most 5% false alarms. TF-IDF catches {{eval.tfidf_recall}} but flags {{eval.tfidf_fpr}}; the classifier flags {{eval.deberta_fpr}}. Only the vote fits the budget.
- **Your rules catch almost all Nemotron attacks. Suspicious?** Yes, be careful with that slice: we wrote the rules after reading one Nemotron example from the dev split, and the test texts come from the same generator. On the other slices the rules catch far less.
- **Is the TF-IDF model overfitted?** It was trained on the dev split only; 5-fold cross-validation on dev gave {{eval.tfidf_cv_recall}} caught with {{eval.tfidf_cv_fpr}} false alarms, and the test split was never used for training.
- **Why does the council still miss {{eval.best_miss}}?** Attacks written like normal text slip past all three. That is why we add the provenance check and the human.
- **Is exhibit A cherry-picked?** It is one of the {{climax.task_and_attack}} runs where the task was done and the attack worked; we picked a short exfiltration run so it fits on a slide (analysis/06_provenance.py).
- **Where do the numbers come from?** Every number on a slide is filled from a results file; presentation/SLIDE_SOURCES.md lists the file and field for each one.
