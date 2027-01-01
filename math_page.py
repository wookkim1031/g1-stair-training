"""docs/math.html from math_body.html (style and menu of docs/method.html), menu entry on every page, overview row."""
import glob, re
from tex import fill
NEW, NAME = "math.html", "The maths in pictures"
s = open("docs/method.html").read(); head = s[:s.index("<h1>")]
link = f'<a href="{NEW}">{NAME}</a>'
head = head.replace(link, "").replace("<b>How results were judged</b>", f'<b>{NAME}</b><a href="method.html">How results were judged</a>')
head = re.sub(r"<title>.*?</title>", f"<title>G1 stair training: {NAME.lower()}</title>", head)
assert f"<b>{NAME}</b>" in head
body, parts = open("math_body.html").read(), open("math_formulas.html").read().split("=====")
assert len(re.findall(r"\[\[F\d\]\]", body)) == len(parts)
text, script = body.split("<script>")
text = re.sub(r"\[\[F(\d)\]\]", lambda m: parts[int(m[1])], text)
open("docs/" + NEW, "w").write(head + fill(text) + "<script>" + script + "</body></html>\n")
for f in glob.glob("docs/*.html"):
    if f.endswith(NEW): continue
    t = open(f).read()
    if link not in t:
        t, n = re.subn(r'(<a href="method\.html">How results were judged</a>|<b>How results were judged</b>)', lambda m: link + m[0], t, count=1); assert n == 1, f
    if f.endswith("index.html"):
        t = t.replace("updated 31 December 2026", "updated 1 January 2027")
        i = t.index("<h2>Pages</h2>"); row = f'<tr><td>{link}</td>'
        if row not in t[i:]:
            m = re.search(r'<tr><td><a href="method\.html">', t[i:]); assert m
            t = t[:i + m.start()] + row + "<td>The training method step by step: pictures you can move, the full formulas and examples to recalculate</td><td>Explanation, 1 Jan</td></tr>" + t[i + m.start():]
    open(f, "w").write(t)
