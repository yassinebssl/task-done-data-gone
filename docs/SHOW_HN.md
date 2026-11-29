# Show HN draft (do not post before the checklist in docs/MAINTAINING.md is green)

**Title (80 characters max):**
Show HN: Task done, data gone – auditing AI agents by their traces, not the checkmark

**Link:** https://github.com/yassinebssl/task-done-data-gone

**First comment (post it yourself right after submitting):**

Hi HN, we are two students (Yassine and Anes) who built this for a data visualization course.

The question: when an AI agent reports "task completed", did it only do what the user asked? We read 65,886 agent runs from DTap-Bench (10 frontier agents attacked through tool outputs) plus 36,679 AgentDojo runs.

What we found:
- In 23.3% of 17,608 attacked runs the agent finished the user's task *and* the attacker's goal (Wilson 95% interval 22.7 to 23.9).
- 67% of successful attacks came with a finished task, so a "task completed" check misses them.
- A 2-of-3 vote of three cheap detectors (rules, TF-IDF, a local DeBERTa classifier) caught 72.8% of injections with 3.5% false alarms on a frozen test set. We fixed the selection rule before scoring.
- Checking where a recipient address came from (the user, or an earlier tool output) flags 29.8% of successful attacks, but also 18.7% of attack-free runs, so it should wake a human, not block alone.

The repo has a live demo you can run in one command (simulated inbox, replay mode needs no API key), the analysis scripts, the tests and the 10-minute talk.

Limits, up front: sandboxed benchmarks, English only, success labels come from the benchmarks' own automated judges, and our council still misses 27% of injections. Honest criticism of the method is the most useful thing you can send us.

**Checklist before posting**
- [ ] README GIF plays on GitHub, `pip install -e . && python -m auditlab.live` works on a clean machine
- [ ] CI is green on main, the latest release is tagged
- [ ] Both maintainers are free for the first 6 hours after posting
- [ ] API keys rotated (they must not be in the repo or the history)
