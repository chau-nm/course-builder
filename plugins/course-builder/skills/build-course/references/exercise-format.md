# Exercise file format

One file per chapter, `exercises/<id>.txt` (a single `exercises.txt` holding every chapter also works). Plain text:

```
@@ c7
?1 Create the 12 folders <code>2026-01</code> … <code>2026-12</code> with one command.
$ mkdir 2026-{01..12}
?1 Compute (5 + 3) × 7 with arithmetic expansion.
$ echo $(( (5 + 3) * 7 ))    # 56
?2 …question…
…solution…
?2 …
?3 …
```

- `@@ <id>` starts a chapter; the id matches `course.json`.
- `?<level> <question>` starts an exercise. Level `1` = basic, `2` = intermediate, `3` = advanced. Write **5 per
  chapter: 1, 1, 2, 2, 3**. The question is HTML on one line: use `<code>`, `<b>`, and escape `<` `>` `&` as
  `&lt;` `&gt;` `&amp;`.
- Every following line until the next `?` or `@@` line is the **solution**, as plain text (no escaping; it is shown
  verbatim in a code block). Never start a solution line with `?1 `, `?2 `, `?3 ` or `@@ `.
  - A line starting with `$ ` is shown with a highlighted prompt (a command the learner types).
  - A line starting with `#` (except `#!`), `//` or `--` is shown as a comment. Use comments to explain *why*.
  - Text after three spaces and `# ` on a command line is shown as a trailing comment: `$ ls -l   # long format`.
  - Other lines are shown as is (program output, file contents, script code).

## What makes a good set

- **Basic (1):** the chapter's core command or API used once, exactly as taught.
- **Intermediate (2):** combine two ideas, or apply one to a realistic task (read a log, change a config, debug).
- **Advanced (3):** a small real task that needs judgement, or a "why does this fail?" question with the fix.
- Solutions are complete and runnable, and explain the reasoning in comments, not only the answer.
- For docs courses (frameworks, libraries), exercises build on a small project the course starts early (for example a
  REST service that grows chapter by chapter); state at the start of each set which project state it expects.
- Exercises must be safe on a learner's own machine: no destructive commands outside a scratch folder the exercise
  creates.
