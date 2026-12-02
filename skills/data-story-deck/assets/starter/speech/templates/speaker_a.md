# Speech: Speaker A

[→] means press the key once. Pause at every blank line. Numbers in double braces are filled from results/ by build.py.

## Slide 1
Our talk is called "{{title}}". [→] First, one real case.

## Slide 2
{{case.task}} [→] The system answers, and the checker agrees: {{case.outcome}}.

[→] Now read the trace behind it. {{case.twist}}

## Slide 3
Out of {{overall.runs}} runs, {{overall.base_pct}} finished the job. [→] And {{overall.hot_pct}} did the job and the damage too.

## If you are asked
- **Where does the number come from?** results/example.json, n = {{overall.runs}}. State the interval and the method with it.
