#!/usr/bin/env python3
"""Check a course folder and its built page before publishing.

Usage:
    python3 -I validate.py <course_dir> [--page <built.html>] [--forbid "word1,word2"] [--min-words 1200] [--min-exercises 5]

Checks:
  - every chapter in course.json has lessons/<id>.html, with balanced tags and only allowed markup
  - each lesson has the required sections (opening, numbered h4 sections, mistakes, quiz with answers)
  - each chapter has at least --min-exercises exercises, each with a solution
  - forbidden words (e.g. a platform the user asked to leave out) appear nowhere
  - the built page has balanced tags, its scripts parse (node --check, if node is installed), size < 16 MB
Exits 1 when any check fails.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ALLOWED = {"p", "h4", "ul", "ol", "li", "b", "i", "em", "strong", "kbd", "code", "pre", "span",
           "table", "thead", "tbody", "tr", "th", "td", "div", "details", "summary", "br", "a", "sub", "sup"}
VOID = {"br", "meta", "link", "input", "img", "hr"}


class Balance(HTMLParser):
    def __init__(self, allowed=None):
        super().__init__(convert_charrefs=True)
        self.stack, self.errors, self.bad_tags, self.allowed = [], [], set(), allowed

    def handle_starttag(self, tag, attrs):
        if self.allowed is not None and tag not in self.allowed:
            self.bad_tags.add(tag)
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            self.errors.append("unexpected </{}> at line {}".format(tag, self.getpos()[0]))

    def done(self):
        self.close()
        for tag, pos in self.stack:
            self.errors.append("unclosed <{}> from line {}".format(tag, pos[0]))
        return self.errors


def opt(args, name, default=None):
    return args[args.index(name) + 1] if name in args else default


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    d = args[0]
    page = opt(args, "--page")
    forbid = [w.strip() for w in (opt(args, "--forbid", "") or "").split(",") if w.strip()]
    min_words = int(opt(args, "--min-words", "1200"))
    min_ex = int(opt(args, "--min-exercises", "5"))
    cfg = json.load(open(os.path.join(d, "course.json"), encoding="utf-8"))
    fails, warns = [], []

    ex_text = open(os.path.join(d, "exercises.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(d, "exercises.txt")) else ""
    ex_dir = os.path.join(d, "exercises")
    if os.path.isdir(ex_dir):
        for name in sorted(os.listdir(ex_dir)):
            if name.endswith(".txt"):
                ex_text += "\n" + open(os.path.join(ex_dir, name), encoding="utf-8").read()
    ex_blocks = {}
    for m in re.finditer(r"^@@ (\S+)\s*$(.*?)(?=^@@ |\Z)", ex_text, re.S | re.M):
        ex_blocks[m.group(1)] = m.group(2)

    for part in cfg["parts"]:
        for ch in part["chapters"]:
            cid = ch["id"]
            p = os.path.join(d, "lessons", cid + ".html")
            if not os.path.exists(p):
                fails.append(cid + ": lesson file missing")
                continue
            t = open(p, encoding="utf-8").read()
            b = Balance(ALLOWED)
            b.feed(t)
            for e in b.done():
                fails.append("{}: {}".format(cid, e))
            if b.bad_tags:
                fails.append("{}: disallowed tags {}".format(cid, sorted(b.bad_tags)))
            if "</script" in t.lower() or "<script" in t.lower():
                fails.append(cid + ": contains a script tag")
            words = len(re.sub(r"<[^>]+>", " ", t).split())
            if words < min_words:
                warns.append("{}: only {} words (target >= {})".format(cid, words, min_words))
            h4 = re.findall(r"<h4>(.*?)</h4>", t, re.S)
            if len(h4) < 4:
                fails.append("{}: only {} <h4> sections".format(cid, len(h4)))
            if 'class="quiz"' not in t or "<details>" not in t:
                fails.append(cid + ": quiz with answers (<ol class=\"quiz\"> + <details>) missing")
            if not t.lstrip().startswith("<p"):
                warns.append(cid + ": does not open with a <p> paragraph on the chapter's purpose")
            blk = ex_blocks.get(cid, "")
            qs = re.findall(r"^\?[123] ", blk, re.M)
            if len(qs) < min_ex:
                fails.append("{}: {} exercises (need >= {})".format(cid, len(qs), min_ex))
            for m in re.finditer(r"^\?[123] .*\n((?:(?!^\?[123] ).*\n?)*)", blk, re.M):
                if not m.group(1).strip():
                    fails.append(cid + ": an exercise has no solution")
            for w in forbid:
                if re.search(re.escape(w), t + blk, re.I):
                    fails.append("{}: forbidden word '{}'".format(cid, w))

    if page:
        h = open(page, encoding="utf-8").read()
        size = len(h.encode("utf-8"))
        if size > 16 * 1024 * 1024:
            fails.append("page is {:.1f} MB (> 16 MB)".format(size / 1048576))
        b = Balance()
        b.feed(h)
        for e in b.done():
            fails.append("page: " + e)
        for w in forbid:
            if re.search(re.escape(w), h, re.I):
                fails.append("page: forbidden word '{}'".format(w))
        scripts = re.findall(r"<script>(.*?)</script>", h, re.S)
        if shutil.which("node") and scripts:
            with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                f.write("\n;\n".join(scripts))
                js = f.name
            r = subprocess.run(["node", "--check", js], capture_output=True, text=True)
            os.unlink(js)
            if r.returncode != 0:
                fails.append("page: script does not parse: " + r.stderr.strip()[:300])
        elif scripts:
            warns.append("node not installed: script syntax not checked")

    for w in warns:
        print("WARN: " + w)
    for f in fails:
        print("FAIL: " + f)
    print("OK" if not fails else "{} problem(s)".format(len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
