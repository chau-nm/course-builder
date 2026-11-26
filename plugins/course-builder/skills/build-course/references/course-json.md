# course.json

```json
{
  "title": "Spring Boot from First App to Production",
  "slug": "spring-boot",
  "language": "English",
  "eyebrow": "Based on the official docs · Spring Boot 3.x · 24 chapters",
  "lede": "One paragraph (HTML allowed): what the course covers, who it is for, how each chapter is built.",
  "footer": "Based on … (source, version, date read). Progress is stored in your browser only.",
  "ui": {
    "toc": "Contents", "done": "Done", "unit": "chapters",
    "exercises": "Exercises", "exercise": "Exercise", "solution": "Show solution",
    "openAll": "Open all answers", "closeAll": "Close all answers",
    "levels": ["Basic", "Intermediate", "Advanced"], "part": "Part"
  },
  "commentPrefixes": ["#", "//", "--"],
  "parts": [
    {
      "title": "Foundations",
      "desc": "One sentence on what this part covers.",
      "chapters": [
        { "id": "c1", "title": "What Spring Boot Is and Which Problems It Solves", "short": "What Spring Boot is",
          "sources": ["https://docs.spring.io/spring-boot/index.html"] }
      ]
    }
  ]
}
```

- `title` is the page name: a short noun phrase, no "title: subtitle". `slug` names the output file and the browser
  storage key; keep it stable across rebuilds.
- `language` is the course language the user chose. Write `title`, `eyebrow`, `lede`, `footer`, part and chapter
  titles, and every `ui` label in that language. Missing labels fall back to English.
- `id`s are `c1`, `c2`, … in course order, unique across parts. Numbering on the page follows course order.
- `short` is the navigation label (optional, defaults to `title`).
- `sources` (optional, not shown on the page) records which book chapter or docs pages each chapter draws on, so a
  writer agent and a later update know what to read.
- `commentPrefixes` controls which solution lines are shown as comments; default `#`, `//`, `--`.
- `eyebrow`, `lede`, `footer` and part `desc` may contain simple HTML (`<i>`, `<b>`, `<code>`).
