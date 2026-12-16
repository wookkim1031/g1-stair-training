"""Full log page: every attempt in date order, one collapsible box per period."""
import json, html as H

CSS = """<style>
.fl details{border:1px solid var(--line);border-left:5px solid var(--fg);border-radius:6px;margin:.9em 0;background:var(--card)}
.fl summary{cursor:pointer;list-style:none;padding:14px 18px;font-weight:600;display:flex;justify-content:space-between;align-items:center}
.fl summary::-webkit-details-marker{display:none}
.fl summary::after{content:"\\203A";font-size:1.5rem;color:var(--mut);transition:transform .15s}
.fl details[open] summary::after{transform:rotate(90deg)}
.fl .in{padding:0 18px 12px;background:var(--bg);border-top:1px solid var(--line)}
.fl .in p{margin:.8em 0 .2em}
.fl td:first-child{white-space:nowrap;color:var(--mut)}
.fl .ctl{font-size:.9rem;margin:.4em 0}
.fl .ctl a{cursor:pointer;margin-right:1em}
</style>"""


def build(page, path="fulllog.json"):
    data = json.load(open(path))
    o = [CSS, '<div class="fl"><h1>The full log</h1>',
         '<p>The other pages explain the parts that mattered. This is everything, in order, '
         'including what failed. Each row is one attempt with its own measurement. All stair '
         'numbers are from simulation unless a row says otherwise.</p>',
         '<p class="ctl"><a onclick="document.querySelectorAll(\'.fl details\').forEach(d=>d.open=true)">Open all</a>'
         '<a onclick="document.querySelectorAll(\'.fl details\').forEach(d=>d.open=false)">Close all</a></p>']
    for i, p in enumerate(data["periods"], 1):
        o.append(f'<details><summary>{i}. {H.escape(p["title"])} ({H.escape(p["dates"])})</summary><div class="in">')
        if p.get("summary"):
            o.append(f'<p>{H.escape(p["summary"])}</p>')
        o.append('<table><tr><th style="width:9%">Date</th><th style="width:37%">What was tried</th>'
                 '<th style="width:36%">Result</th><th>Outcome</th></tr>')
        for r in p["rows"]:
            o.append("<tr>" + "".join(f"<td>{H.escape(str(r[k]))}</td>" for k in ("date", "tried", "result", "outcome")) + "</tr>")
        o.append("</table></div></details>")
    o.append("</div>")
    page("fulllog.html", "full log", "".join(o))
