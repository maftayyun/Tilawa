"""Build redesign/index.html from redesign/template.html.

The Quranic words and phrases are not typed by hand: tokens in the template
name a recording code, and this script fills them from the live site's own
lesson data (gh-pages lesson.html, which takes them from the Uthmani text).

  python3 -I redesign/build.py <gh-pages lesson.html> redesign/template.html redesign/index.html

Tokens:
  {{word:CODE}}  the card's word (marks such as the red letters stripped)
  {{said:CODE}}  the phrase the clip says, with the word wrapped in <b class="hit">
  {{form:CODE}}  the joined / stopped form shown on the card
  {{cap:CODE}}   the card's caption (the book's time wording)
  {{voice:CODE}} بصوت المؤلّفة or بصوت المنشاوي
  {{ayah:S:A:W}} the whole ayah S:A, its word W (counted from 0) wrapped in <b class="hit">
"""
import json
import re
import sys


def grab(html, name):
    i = html.index("const " + name + " =")
    s = html[html.index("=", i) + 1:].lstrip()
    depth, in_s, esc, q = 0, False, False, ""
    for k, c in enumerate(s):
        if in_s:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == q:
                in_s = False
            continue
        if c in "\"'":
            in_s, q = True, c
            continue
        if c in "{[":
            depth += 1
        elif c in "}]":
            depth -= 1
            if depth == 0:
                return json.loads(s[:k + 1])
    raise ValueError(name)


def strip(s):
    return re.sub(r"<[^>]+>", "", s or "").strip()


def walk(node, word, out):
    if isinstance(node, dict):
        word = node.get("word", word)
        code = node.get("code")
        if isinstance(code, str) and code and code not in out:
            out[code] = {
                "word": strip(word),
                "said": node.get("said", ""),
                "form": strip(node.get("form", "")),
                "cap": strip(node.get("cap", "")),
            }
        for v in node.values():
            walk(v, word, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, word, out)


def main(lesson_path, tpl_path, out_path):
    html = open(lesson_path, encoding="utf-8").read()
    data = grab(html, "ALL")
    look = {}
    walk(data, "", look)

    def sub(m):
        kind, code = m.group(1), m.group(2)
        if code not in look:
            sys.exit("missing code in site data: " + code)
        e = look[code]
        if kind == "said":
            s = re.sub(r'<span class="hit">', '<b class="hit">', e["said"])
            s = s.replace("</span>", "</b>")
            if not strip(s):
                sys.exit("no phrase for " + code)
            return s
        if kind == "voice":
            return "بصوت المنشاوي" if code.startswith("MN-") or "المنشاوي" in e["cap"] else "بصوت المؤلّفة"
        val = e[kind]
        if not val:
            sys.exit("empty " + kind + " for " + code)
        return val

    ayat = grab(html, "AYAT")

    def sub_ayah(m):
        key, w = m.group(1) + ":" + m.group(2), int(m.group(3))
        if key not in ayat:
            sys.exit("missing ayah in site data: " + key)
        words = ayat[key].split(" ")
        words[w] = '<b class="hit">' + words[w] + "</b>"
        return " ".join(words)

    tpl = open(tpl_path, encoding="utf-8").read()
    tpl = re.sub(r"\{\{ayah:(\d+):(\d+):(\d+)\}\}", sub_ayah, tpl)
    out = re.sub(r"\{\{(word|said|form|cap|voice):([A-Z0-9-]+)\}\}", sub, tpl)
    left = re.findall(r"\{\{[^}]*\}\}", out)
    if left:
        sys.exit("unfilled tokens: " + ", ".join(sorted(set(left))))
    open(out_path, "w", encoding="utf-8").write(out)
    print("wrote", out_path, len(out), "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:4])
