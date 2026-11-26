#!/usr/bin/env python3
"""Build a single-page course from a course folder.

Usage:
    python3 -I build.py <course_dir> [--out <file.html>] [--allow-missing]

<course_dir> must contain:
    course.json      title, language, UI strings, parts and chapters (see references/course-json.md)
    lessons/<id>.html  one HTML fragment per chapter (see references/lesson-format.md)
    exercises.txt    exercises for every chapter, or exercises/<id>.txt per chapter (see references/exercise-format.md)

Output defaults to <course_dir>/<slug>.html. Prints a short report; exits 1 on any error.
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "assets", "template.html")

DEFAULT_UI = {
    "toc": "Contents",
    "done": "Done",
    "unit": "chapters",
    "exercises": "Exercises",
    "exercise": "Exercise",
    "solution": "Show solution",
    "openAll": "Open all answers",
    "closeAll": "Close all answers",
    "levels": ["Basic", "Intermediate", "Advanced"],
    "part": "Part",
}


def die(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def slugify(text):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return s or "course"


def parse_exercises(path):
    """Format:
    @@ <chapter id>
    ?<level 1-3> <question HTML>
    <solution lines, plain text; '$ ' prefix = prompt, lines starting with '#' (not '#!') or '//' = comment>
    """
    data, cur, item = {}, None, None
    if not os.path.exists(path):
        return data
    for raw in open(path, encoding="utf-8").read().split("\n"):
        m = re.match(r"^@@ (\S+)\s*$", raw)
        if m:
            cur = data.setdefault(m.group(1), [])
            item = None
            continue
        m = re.match(r"^\?([123]) (.*)$", raw)
        if m and cur is not None:
            item = {"lv": int(m.group(1)), "q": m.group(2), "a": []}
            cur.append(item)
            continue
        if item is not None:
            item["a"].append(raw)
    for items in data.values():
        for it in items:
            while it["a"] and not it["a"][-1].strip():
                it["a"].pop()
    return data


def load_exercises(course_dir):
    """exercises.txt, or every exercises/*.txt (one file per chapter written by parallel agents)."""
    data = parse_exercises(os.path.join(course_dir, "exercises.txt"))
    ex_dir = os.path.join(course_dir, "exercises")
    if os.path.isdir(ex_dir):
        for name in sorted(os.listdir(ex_dir)):
            if name.endswith(".txt"):
                for cid, items in parse_exercises(os.path.join(ex_dir, name)).items():
                    data.setdefault(cid, []).extend(items)
    return data


def render_answer(lines, comment_prefixes):
    out = []
    for line in lines:
        piece = ""
        if line.startswith("$ "):
            piece += '<span class="p">$ </span>'
            line = line[2:]
        stripped = line.lstrip()
        if any(stripped.startswith(p) for p in comment_prefixes) and not stripped.startswith("#!"):
            piece += '<span class="c">' + html.escape(line, quote=False) + "</span>"
        else:
            k = line.find("   # ")
            if k > 0 and "#" in comment_prefixes:
                piece += html.escape(line[:k], quote=False) + '<span class="c">' + html.escape(line[k:], quote=False) + "</span>"
            else:
                piece += html.escape(line, quote=False)
        out.append(piece)
    return "\n".join(out)


def render_exercises(items, ui, comment_prefixes):
    levels = ui["levels"]
    rows = []
    for i, it in enumerate(items, 1):
        lv = max(1, min(3, it["lv"]))
        rows.append(
            "<li><div class=\"q\"><span class=\"num\">{ex} {i}</span><span class=\"txt\">{q}</span>"
            "<span class=\"lv lv{lv}\">{lvname}</span></div>"
            "<details><summary>{sol}</summary><pre><code>{ans}</code></pre></details></li>".format(
                ex=html.escape(ui["exercise"]), i=i, q=it["q"], lv=lv,
                lvname=html.escape(levels[lv - 1]), sol=html.escape(ui["solution"]),
                ans=render_answer(it["a"], comment_prefixes)))
    return ('<div class="ex"><h4>{t} ({n})</h4><ol>\n'.format(t=html.escape(ui["exercises"]), n=len(items))
            + "\n".join(rows) + "\n</ol></div>")


def main():
    args = sys.argv[1:]
    if not args:
        die(__doc__)
    course_dir = args[0]
    out = None
    allow_missing = "--allow-missing" in args
    if "--out" in args:
        out = args[args.index("--out") + 1]

    cfg_path = os.path.join(course_dir, "course.json")
    if not os.path.exists(cfg_path):
        die("missing " + cfg_path)
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    ui = dict(DEFAULT_UI)
    ui.update(cfg.get("ui", {}))
    comment_prefixes = cfg.get("commentPrefixes", ["#", "//", "--"])
    exercises = load_exercises(course_dir)

    nav, main_parts, problems, n = [], [], [], 0
    stats = {"chapters": 0, "lessons": 0, "exercises": 0, "words": 0}
    for pi, part in enumerate(cfg["parts"], 1):
        part_label = "{} {}".format(ui["part"], pi)
        nav.append("<h3>{} · {}</h3>\n<ol>".format(html.escape(part_label), html.escape(part["title"])))
        secs = []
        for ch in part["chapters"]:
            n += 1
            cid = ch["id"]
            stats["chapters"] += 1
            nav.append('<li><a href="#{id}"><span class="n">{n}</span><span class="t">{t}</span></a></li>'.format(
                id=cid, n=n, t=html.escape(ch.get("short", ch["title"]))))
            lp = os.path.join(course_dir, "lessons", cid + ".html")
            if os.path.exists(lp):
                body = open(lp, encoding="utf-8").read().strip()
                stats["lessons"] += 1
                stats["words"] += len(re.sub(r"<[^>]+>", " ", body).split())
            else:
                problems.append("lesson missing: " + cid)
                body = "<p><i>(missing)</i></p>"
            items = exercises.get(cid, [])
            if not items:
                problems.append("exercises missing: " + cid)
            stats["exercises"] += len(items)
            secs.append(
                '<section class="ch" id="{id}">\n<div class="ch-head"><span class="ch-num">{num:02d}</span><h3>{t}</h3>'
                '<label><input type="checkbox" id="done-{id}">{done}</label></div>\n'
                '<div class="body">\n{body}\n</div>\n{ex}\n</section>'.format(
                    id=cid, num=n, t=html.escape(ch["title"]), done=html.escape(ui["done"]), body=body,
                    ex=render_exercises(items, ui, comment_prefixes) if items else ""))
        nav.append("</ol>")
        main_parts.append(
            '<div class="part">\n<div class="part-head"><div class="eyebrow">{pl}</div><h2>{t}</h2>{d}</div>\n{secs}\n</div>'.format(
                pl=html.escape(part_label), t=html.escape(part["title"]),
                d="<p>{}</p>".format(part["desc"]) if part.get("desc") else "", secs="\n\n".join(secs)))

    if problems and not allow_missing:
        die("; ".join(problems) + "  (use --allow-missing to build a draft)")

    tpl = open(TEMPLATE, encoding="utf-8").read()
    rep = {
        "__TITLE__": html.escape(cfg["title"]),
        "__EYEBROW__": cfg.get("eyebrow", ""),
        "__LEDE__": cfg.get("lede", ""),
        "__FOOTER__": cfg.get("footer", ""),
        "__NAV__": "\n".join(nav),
        "__MAIN__": "\n\n".join(main_parts),
        "__STORAGE_KEY__": "course-" + slugify(cfg.get("slug", cfg["title"])) + "-v1",
        "__UI_OPENALL__": html.escape(ui["openAll"]),
        "__UI_CLOSEALL__": html.escape(ui["closeAll"]),
        "__UI_TOC__": html.escape(ui["toc"]),
        "__UI_UNIT__": ui["unit"].replace("\\", "").replace("'", "\\'"),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    lang = cfg.get("language", "")
    if lang:
        tpl = tpl.replace("<style>", '<meta name="language" content="{}">\n<style>'.format(html.escape(lang)), 1)

    out = out or os.path.join(course_dir, slugify(cfg.get("slug", cfg["title"])) + ".html")
    open(out, "w", encoding="utf-8").write(tpl)
    print("built {}  chapters={chapters} lessons={lessons} exercises={exercises} words~{words}".format(out, **stats))
    for p in problems:
        print("WARN: " + p)


if __name__ == "__main__":
    main()
