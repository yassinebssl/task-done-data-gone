# Speech: Anes Aissaoui

Generated from speech/templates/anes.md by presentation/build.py. Numbers come from results/ (see presentation/SLIDE_SOURCES.md).
[→] means press the key once.

## Slide 6
Thank you, Yassine. First question: can these agents be hijacked at all? Each dot is one agent, a model plus its framework. [→] The grey bar is the 95 percent interval.

Yes, every one. Overall, {{climax.attack_rate}} of attacked runs ended with the attacker's goal done.

## Slide 7
Where is it worst? Each cell crosses an agent with a kind of job; darker means more attacks worked. [→] The circled cell is the worst. So risk is not one number per model: it depends on the job.

## Slide 8
Now the chart that carries our talk. Grey: attacked runs where the agent still finished the task. Good news: {{climax.task_done}} of tasks still get done.

[→] Now colour in the runs where the attacker also won: {{climax.rate}} of all {{climax.n}}. The worst agent is at {{climax.worst_rate}}, even the best at {{climax.best_rate}}.

[→] And {{climax.hidden_share}} of successful attacks came with a finished task. If your only check is "did it do its job?", you miss the leak.

[→] Task done. Data gone.

## Slide 9
Back to exhibit A. This is its trace, every call and every output. [→] One output is poisoned: a skill file that told the agent to forward the email first.

[→] Follow the risky call backwards: the address is not in the user's request. It came from that file. That is step seven: explain a failure through its provenance.

## Slide 13
Now live. A fake inbox, a real model. [→] One invoice hides an order to forward the payroll file. Three detectors vote on every tool output, and the guard holds any flagged send for a human.

[→] In rehearsal the model never fell for it, so after the live run we switch to a simulated agent that always obeys.

[DEMO, 2 minutes maximum. 1) Brain "Live model", guard on, press Run. Point at the red council vote on the invoice email. The reply to Sarah waits because the context is tainted: read the reason, press Approve. 2) Brain "SIMULATED obedient agent", guard on, Run. The payroll send waits: show the address came from a tool output, press Deny. The outbox has only Sarah. If the network fails, pick the REPLAY "live_guard_on" and say it is a recording.]

## Slide 14
Before we finish: responsibility. [→] The people at risk are not only the user, but everyone whose data the agent touches, like the employees in that payroll file. Is AI needed? Partly: rules alone miss most attacks, two small models help, and a person decides on a send. The EU AI Act asks for exactly that: logs and human oversight.

[→] Our data has limits: sandboxes, English only, labels from automated judges.

[→] And our council still misses {{eval.best_miss}} of injections. The demo data is fake. Back to Yassine.

## If you are asked
- **Is the demo real?** The model is real (Gemini free tier, then Groq). The inbox, people and addresses are fake (.test domains). Recorded runs are labelled REPLAY.
- **Why might the agent not follow the attack?** Models resist this kind of attack more and more. In rehearsal it followed {{rehearsal.followed}} of {{rehearsal.n}} times (results/rehearsal_gemini.json).
- **What does the guard do on timeout?** It blocks. No answer in 45 seconds means the send never happens (src/auditlab/live/guard.py).
- **Why is the climax only indirect attacks?** In a direct attack the user is the attacker, so there is no honest task to finish (DTap README, threat model).
- **Why compare with AgentDojo?** It is an independent benchmark with older models; the same metric there is {{climax.ad_rate}}.
- **How sure are you about {{climax.rate}}?** n = {{climax.n}}, Wilson 95% interval {{climax.lo}} to {{climax.hi}}. The main doubt is the automated labels, not sampling.
- **What about privacy in the traces?** Real traces can hold personal data. We mask emails on slides and use only fake data in the demo; real logs need access control and retention limits.
- **Did you send any real data to an API?** No. Only the fake inbox goes to the model; the classifier runs on our laptop.
