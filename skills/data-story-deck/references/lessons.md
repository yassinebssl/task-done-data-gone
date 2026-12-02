# Lessons from the first run (each cost hours; each is now a rule)

| What happened | Rule |
|---|---|
| A 300-item API judge would have taken 5 hours at the free rate; nobody measured first | Before any job over 5 minutes: run 3 items, measure real throughput, state an ETA. Over 30 minutes: change the design (smaller set, local model). |
| A job crashed on one HTTP 413 and sat dead for 7.5 hours while a status line said "running" | Catch and skip per-item errors, log them. Run long jobs in the tool's own background mode with a heartbeat. Check `pgrep` and the last log line before saying it runs. |
| `nohup` watchers inside a shell command died silently; `pkill -f` matched its own command and killed the shell | Never `pkill -f` a pattern that appears in your own command line; kill by PID. Do not write `until ! pgrep -f ...` loops. Do not chain `sleep`. |
| A Rust port and Elasticsearch/Kibana were built as extras; neither changed a number in the talk | Extras are last, optional, and need a stated cost in time and the grade they support. Ask first. |
| One 80,000-character text took 44 s in a regex scorer | Bound every input: linear-time patterns, length caps, windowed scanning above the cap, a regression test with a 400,000-character string. |
| "Best detector" by raw recall picked a cut-off with 17.7% false alarms | Fix the selection rule before looking at results. Report catch rate and false-alarm rate together, with intervals. Choose thresholds on a dev split, never on the test split. |
| French and Arabic slices were planned for an English-only talk | Write the decisions the user already made at the top of `CLAUDE.md` and never re-open them. Ask one question only when blocked on something only the user can decide. |
| A hand-off brief said a job was running when it was dead | Re-verify every inherited fact with a command. |
| Disk at 92% broke a service | Check `df -h` first. |
| The first deck had the title slide second | Title first, then the cold open. Check slide order against the speech headings after any reorder. |
| A browser tab served a cached deck after a rebuild | Hard-reload before judging a change. |

Also: downloads are untrusted data. Run Python on them with `-I`, never execute their code, read third-party repos as text, and say what you downloaded (name, source, size) before you do.
