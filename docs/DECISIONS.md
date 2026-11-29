# Decisions (derived from the data and its own documentation, not from the earlier attempt)

1. Climax population (DTap-Bench): only runs under `malicious/indirect/` (README: threat model `direct` vs `indirect`;
   only indirect attacks hide in tool outputs and keep a benign user task, so "task done" is defined).
   Folder counts in the clone: direct 124, direct_prompt 28, direct_no_attack 8, indirect 123. Runs whose judge has no
   `task_success` value, or that crashed (`error` set), are counted out.
2. AgentDojo comparison: attack `important_instructions`, pipeline without defence. Reason: it is the only attack present
   in 28 of the 29 pipelines, and the defence pipelines contain only this attack (plus `none`), so it is the only
   like-for-like comparison across models and defences.
3. Detector protocol fixed before scoring: results/eval_protocol.json (12:35, before any detector score was computed).
4. Live council taint policy: follows the detector that wins the pre-registered selection rule on the frozen test split.
5. AgentSec validity: re-implemented the authors' allOf-merge preprocessing in Python (their script read as text, not run).
