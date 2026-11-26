# Brief for a lesson-writing agent

Copy everything between the two lines below into the agent's prompt and fill in the `{…}` fields. A fork already
knows the conversation, but give it the full brief anyway: it is the contract the build and the validator rely on.

---

You are writing part of a self-study course built from {SOURCE: "the book <title> by <author>" | "the documentation at <url>"}.

- Course language: **{LANGUAGE}**. Write everything (prose, headings, quiz, exercises, comments in solutions) in it.
  Keep commands, code, API names and technical terms in their original form; the first time you translate a term,
  give the English in parentheses.
- Target: **{PLATFORM / VERSION}**. Teach only this. Never mention {LEAVE OUT, e.g. "macOS, Windows"}.
- Learner: **{LEVEL}**.
- Course folder: `{COURSE_DIR}`. Skill folder: `{SKILL_DIR}`.
- Your chapters: {LIST: id — title — source location, e.g. "c7 — Seeing the World as the Shell Sees It — source/book.txt lines 2410–2702"
  or "c4 — Configuration properties — source/pages/012-externalized-config.md, 013-profiles.md"}.

## Before writing

Read the whole source for each chapter first (`sed -n 'A,Bp'` for a book range; the page files for docs). Follow the
source's order, examples and warnings. Explain in your own words; never copy passages (no quotes longer than one short
sentence). If the source is dated, teach what it says and add what is used today. If the source contains an error
(wrong table, buggy sample), point it out in the lesson and give the corrected version.

## The lesson: `{COURSE_DIR}/lessons/<id>.html`

An HTML fragment placed under the chapter title, so do not repeat the title. Target 1500–3000 words of teaching
(dense chapters may go longer). Every paragraph must teach something. Structure, in this order:

1. **Opening** — one or two `<p>`: what this chapter is for, what problem it solves, when the learner will need it.
2. **Numbered sections** — `<h4>1. …</h4>`, `<h4>2. …</h4>` … Start from the big picture (an ASCII diagram in
   `<pre class="diagram"><code>…</code></pre>` when it helps), then one idea per section: what it is, how it works
   underneath, an example, the real output annotated line by line, why it was designed that way. Put key insights in
   `<div class="note">` and anything that can destroy data or break a system in `<div class="warn">`.
   Use a table (`<div class="tbl"><table>…</table></div>`) for reference lists such as options or operators.
3. **`<h4>` mistakes heading** ("Common beginner mistakes", written in the course language) —
   an `<ol>` of 5–7 `<li>`, each: `<b>short name</b>` — what happens, why, how to avoid it, with a concrete example.
4. **`<h4>` quiz heading** ("Check yourself", written in the course language) — `<ol class="quiz">` of 5–7 `<li>`, each a
   question followed by `<details><summary>{"Answer" in the course language}</summary><p>…</p></details>`.

Do not write a practice section inside the lesson; the exercises file below is appended after it.

**Markup allowed:** p, h4, ul, ol, li, b, i, kbd, code, pre, span, table/thead/tbody/tr/th/td (inside
`<div class="tbl">`), `<div class="note">`, `<div class="warn">`, details, summary, a (external links only).
In code blocks, mark a shell prompt as `<span class="p">$ </span>` (root: `<span class="p"># </span>`) and comments as
`<span class="c"># …</span>` (or `// …` for C-like languages). Escape `<`, `>` and `&` everywhere in text and code as
`&lt;` `&gt;` `&amp;`. Close every tag. No `<script>`, no `<style>`, no inline styles.

## The exercises: `{COURSE_DIR}/exercises/<id>.txt`

Follow `{SKILL_DIR}/references/exercise-format.md` exactly: 5 exercises (levels 1, 1, 2, 2, 3), each with a complete,
runnable solution. Exercises practise this chapter's ideas on the learner's own machine or project; they may reuse
files or projects from earlier chapters, and say so.

## When done

Run `python3 -I {SKILL_DIR}/scripts/validate.py {COURSE_DIR} --min-words 1200 {--forbid "…"}`. It checks the whole
course, so ignore problems in chapters that are not yours, and fix every FAIL in yours. Reply with the files you wrote,
their word counts, and anything the coordinator should know (source errors you flagged, dated material, scope you
left out).

---
