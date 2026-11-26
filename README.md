# course-builder

A Claude Code plugin that turns **a book** (PDF, EPUB, text) or **an online documentation site** (for example the
Spring Boot docs) into a complete self-study course, delivered as a single web page:

- Every chapter is a detailed lesson: what the chapter is for, how things work underneath, how to read real output,
  the mistakes beginners make, and a quiz with answers.
- Every chapter has 5 exercises (2 basic, 2 intermediate, 1 advanced) with worked solutions.
- Written in the language you choose; the skill always asks for the language before it starts.
- Table of contents, "done" checkboxes, a progress bar, light and dark themes, and a phone-friendly layout.

Example output: `plugins/course-builder/skills/build-course/examples/linux-command-line-en/` — three sample chapters
built from *The Linux Command Line* by William Shotts. Open `linux-command-line.html` in that folder in a browser.

## Install

In Claude Code:

```
/plugin marketplace add ~/Projects/course-builder
/plugin install course-builder@course-builder
```

Or from a terminal:

```bash
claude plugin marketplace add ~/Projects/course-builder
```

```bash
claude plugin install course-builder@course-builder
```

After changing the plugin, refresh the installed copy with `/plugin marketplace update course-builder`.

## Use

Just ask Claude, for example:

- "Read this book and build a course from it: ~/Downloads/book.pdf"
- "Build a course from https://docs.spring.io/spring-boot/index.html"
- Or call the skill directly: `/course-builder:build-course <file or URL>`

Claude asks for the course language (and, when the request does not say, the target platform/version and the
learner's level). It then reads the source, shows you the chapter outline, splits the chapters across a few agents
that write in parallel, builds the page, checks it, and gives you a link or the HTML file.

## Reading documentation websites

Claude uses the first tool available in the session: WebFetch or the `web-fetch` agent, then the app's built-in
browser, then Tencent's `browser-skill` (`bsk` CLI), then `curl` for static pages. See
`skills/build-course/references/reading-sources.md`.

## Layout

```
.claude-plugin/marketplace.json
plugins/course-builder/
  .claude-plugin/plugin.json
  skills/build-course/
    SKILL.md                       the step-by-step workflow and the lessons learned
    references/
      reading-sources.md           how to read books and docs sites
      course-json.md               course configuration (title, language, UI labels, chapters)
      lesson-brief.md              the brief given to each lesson-writing agent
      exercise-format.md           exercise and solution format
    assets/template.html           the page design
    scripts/build.py               builds the page from course.json + lessons/ + exercises/
    scripts/validate.py            checks a course before delivery
    examples/linux-command-line-en a finished sample
```

Build and check by hand:

```bash
python3 -I plugins/course-builder/skills/build-course/scripts/build.py <course-folder>
```

```bash
python3 -I plugins/course-builder/skills/build-course/scripts/validate.py <course-folder> --page <built.html>
```
