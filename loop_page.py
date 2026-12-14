# Autoresearch loop page: reads loop/history.tsv and loop/sealed.tsv, writes loop.html through make_report's page().
import json, html

def _rows():
    lines = open("loop/history.tsv").read().splitlines(); head = lines[0].split("\t"); out = []
    for l in lines[1:]:
        f = dict(zip(head, l.split("\t")))
        if float(f["score"]) < 0: continue           # rejected without training (agent made no change)
        out.append(dict(r=int(f["round"]), kept=f["kept"] == "yes", score=float(f["score"]), clean=float(f["clean"]), stress=float(f["stress"]),
                        slow=float(f["slow"]), taps=float(f["taps"]), flight=float(f["flight"]), changes=f.get("changes", ""), hyp=f.get("hypothesis", "")))
    return out

def _sealed():
    out = {}
    for l in open("loop/sealed.tsv").read().splitlines()[1:]:
        r, ts, sm, c = l.split("\t"); out[int(r)] = (float(sm), json.loads(c))
    return out

def _chart(rows):
    w, h, L, R, T, B = 720, 300, 52, 16, 30, 44; pw, ph = w - L - R, h - T - B; lo, hi = 50, 80
    X = lambda i: L + pw * (i + 0.5) / len(rows); Y = lambda v: T + ph * (1 - (v - lo) / (hi - lo))
    o = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Score per round"><title>Score per round</title>']
    for v in range(lo, hi + 1, 5):
        o.append(f'<line x1="{L}" x2="{w-R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" class="grid"/><text x="{L-6}" y="{Y(v)+4:.1f}" class="ax" text-anchor="end">{v}</text>')
    best = []; b = None
    for x in rows:
        if x["kept"]: b = x["score"]
        best.append(b)
    pts = []
    for i, v in enumerate(best):
        if i: pts.append(f"{X(i):.1f},{Y(best[i-1]):.1f}")
        pts.append(f"{X(i):.1f},{Y(v):.1f}")
    o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="2" stroke-dasharray="5 4"/>')
    for i, x in enumerate(rows):
        cls = "s0" if x["kept"] else "s1"; r = 7 if x["kept"] else 5
        tip = f'Round {x["r"]}: {x["score"]:.1f}, ' + ("kept" if x["kept"] else "not kept") + (f' ({x["changes"]})' if x["changes"] else "")
        o.append(f'<circle cx="{X(i):.1f}" cy="{Y(min(max(x["score"], lo), hi)):.1f}" r="{r}" class="{cls}"><title>{html.escape(tip)}</title></circle>')
        o.append(f'<text x="{X(i):.1f}" y="{T+ph+16}" class="ax" text-anchor="middle">{x["r"]}</text>')
        if x["kept"]: o.append(f'<text x="{X(i):.1f}" y="{Y(x["score"])-11:.1f}" class="val" text-anchor="middle">{x["score"]:.1f}</text>')
    o.append(f'<text x="{L+pw/2}" y="{h-6}" class="ax" text-anchor="middle">round</text>')
    o.append(f'<circle cx="{L+8}" cy="14" r="6" class="s0"/><text x="{L+20}" y="18" class="ax">kept</text><circle cx="{L+80}" cy="14" r="5" class="s1"/><text x="{L+91}" y="18" class="ax">not kept</text>'
             f'<line x1="{L+170}" x2="{L+200}" y1="14" y2="14" stroke="currentColor" stroke-opacity=".45" stroke-width="2" stroke-dasharray="5 4"/><text x="{L+206}" y="18" class="ax">best so far</text>')
    o.append("</svg>"); return "\n".join(o)

_CH = {"TRACK_STD": "speed-tracking tolerance", "TRACK_XY": "speed-tracking weight", "SPEED_MAX": "top training speed", "SPEED_MIN": "lowest training speed",
       "W_PROG": "progress reward", "CMD_MIX": "share of plain speed commands", "CMD_VMAX": "top plain command", "YAW_W": "heading-hold reward",
       "DR_ACT_DELAY_MS": "motor delay training", "DR_SCAN_DROP": "map holes training", "DR_SCAN_LAG_MS": "late map training", "ACC_W": "joint acceleration cost",
       "RESTEP_W": "cost for placing a foot twice", "RESTEP_D": "distance that counts as the same spot", "TORQ_W": "torque cost", "YAW_STD2": "heading-hold tolerance",
       "AIR_W": "stepping reward", "EDGE_W": "cost for landing on a tread edge", "PELVIS_PITCH_W": "cost for leaning forward"}

def _plain(ch):
    parts = []
    for c in ch.split():
        k, _, v = c.partition(":"); old, _, new = v.partition("->")
        parts.append(f'{_CH.get(k, k)} <code>{k}</code> {(old or "off")} &rarr; {new}')
    return "; ".join(parts) or "start recipe"

def build(page):
    rows = _rows(); sealed = _sealed(); kept = [x for x in rows if x["kept"]]; b0, bN = kept[0], kept[-1]
    p = lambda v: f"{100*v:.0f} %"
    t = ['<table><tr><th>Round</th><th>Change</th><th>Score</th><th>Clean</th><th>Stress</th><th>Slow</th><th>Touchdowns</th><th>Kept</th></tr>']
    for x in rows:
        t.append(f'<tr><td>{x["r"]}</td><td>{_plain(x["changes"])}</td><td>{x["score"]:.1f}</td><td>{p(x["clean"])}</td><td>{p(x["stress"])}</td><td>{p(x["slow"])}</td><td>{x["taps"]:.2f}</td>'
                 f'<td>{"<span class=ok>yes</span>" if x["kept"] else "no"}</td></tr>')
    t.append("</table>")
    names = {"up0.10_goal": "10 cm up", "down0.10_goal": "10 cm down", "up0.179_p0.5": "17.9 cm up, plain 0.5 m/s", "down0.179_p0.5": "17.9 cm down, plain 0.5 m/s",
             "H21_solid_up": "21 cm solid up", "H21_solid_down": "21 cm solid down", "H22_open_up": "22 cm open risers up", "H22_open_down": "22 cm open risers down",
             "H22_lag100_up": "22 cm up, map 0.1 s late", "H22_lag100_down": "22 cm down, map 0.1 s late",
             "F_gallery_model_open_plates_up": "model of a second stair (open plates) up", "F_gallery_model_open_plates_down": "the same, down"}
    ks = sorted(sealed); s = ['<table><tr><th>Held-out cell</th>' + "".join(f"<th>Round {k}</th>" for k in ks) + "</tr>"]
    for c, nm in names.items():
        s.append(f"<tr><td>{nm}</td>" + "".join(f"<td>{p(sealed[k][1][c])}</td>" if c in sealed[k][1] else "<td>&ndash;</td>" for k in ks) + "</tr>")
    s.append("<tr><td><b>Mean</b></td>" + "".join(f"<td><b>{p(sealed[k][0])}</b></td>" for k in ks) + "</tr></table>")
    last = rows[-1]["r"]
    content = f'''<h1>Autoresearch loop</h1>
<p class="sub">14 December 2026, 28 rounds (0 to {last}), finished at 23:54. An AI agent changes the training recipe one small step at a time; a fixed script trains, tests and scores each change and keeps it only if the score rises beyond the noise. Simulation only.</p>
<h2>In short</h2>
<ul>
<li>Score {b0["score"]:.1f} &rarr; {bN["score"]:.1f} in {last + 1} rounds; {len(kept) - 1} changes kept. After round 16 nothing beat the best in 11 more tries.</li>
<li>Largest gain: the slow stair, a 0.3 m/s command as a path planner sends it, from {p(b0["slow"])} to {p(bN["slow"])}. The cause was found by the agent: with a constant command the robot kept its speed but slowly turned and walked a circle. A stronger heading hold fixed it.</li>
<li>Clean stairs stayed about level ({p(b0["clean"])} &rarr; {p(bN["clean"])}); touchdowns per foot and step went from {b0["taps"]:.2f} to {bN["taps"]:.2f} (a person: 1.0).</li>
<li>On held-out cells the agent never sees, the mean went from {p(sealed[0][0])} to {p(sealed[14][0])} at round 14, then back to {p(sealed[max(sealed)][0])} with the last kept change. The best held-out policy is round 14, not the final one: see below.</li>
<li>A full training from scratch of the final recipe, two seeds, tested against the base recipe, is running to check whether the gain is real.</li>
</ul>
<h2>Score per round</h2>
<figure>{_chart(rows)}<figcaption>Every round starts from the same base policy and fine-tunes it for 1,000 iterations (about 17 minutes). Filled: kept. Dashed: the best score so far. A round that beats the best by more than 2 points gets a second seed; the mean of both must still beat the best.</figcaption></figure>
<h2>How it works</h2>
<table><tr><th style="width:24%">Part</th><th>What it does</th></tr>
<tr><td>Agent</td><td>Reads the notes, the results and the training logs, changes at most 3 switches of the recipe, and writes down what it expects and how it will read the result.</td></tr>
<tr><td>Script (fixed)</td><td>Trains, runs the tests, computes the score, keeps or discards. The agent cannot change the script, the tests or the score.</td></tr>
<tr><td>Score (0&ndash;100)</td><td>40 &times; clean + 25 &times; stress + 10 &times; slow + 25 &times; gait. Clean: 8 stair tests without errors. Stress: 8 tests with a late map, holes in the map, a blind strip or delayed motors. Slow: the 17.9 cm stair at 0.3 m/s. Gait: 1 for one touchdown per foot and step, 0 at 2.5; 0 if both feet are off the ground more than 5 % of the time.</td></tr>
<tr><td>Held-out cells</td><td>Kept rounds are also tested on 12 cells the agent never sees, to catch tuning to the visible tests.</td></tr>
<tr><td>Not allowed</td><td>Changes to the network inputs, the tests, facing the goal, the arm lock, or the episode length.</td></tr></table>
<h2>All rounds</h2>
{"".join(t)}
<p>Touchdowns: per foot and step going up 17.9 cm. Clean, stress and slow: share of robots that pass the strict check.</p>
<h2>What the agent learned</h2>
<ul>
<li><b>Slow commands fail by circling, not by stalling.</b> The agent read the traces of the failed slow tests and saw a turn rate of 0.36 to 0.70 rad/s under a straight command. A heading-hold reward (rounds 10 and 11) took slow stairs from 25 % to 80 %.</li>
<li><b>Placing a foot twice can be priced, but only so far.</b> A cost for a touchdown near the last foot position (round 6), counted over 12 cm instead of 6 cm (round 9), cut touchdowns a little. A higher price (round 8) or more stepping reward (round 12) made things worse.</li>
<li><b>Most failures that are not falls are leaning.</b> The agent counted the failure reasons and found the torso tilting past 20&deg; as the largest one. A cost on pelvis pitch beyond 10&deg; (round 14) gave the best held-out result of the loop.</li>
<li><b>Some blind-strip training helps, too much hurts.</b> Training with a blind strip in the map in 15 % of episodes (round 16) was kept; 30 % (round 15) was not. Its held-out result was lower than round 14, so this gain may be seed luck.</li>
<li><b>Edge landings are not the cause of the bounce.</b> Round 13 charged landings over a tread edge. Only about 10 % of landings were over an edge, and the bounce did not change.</li>
<li><b>Error training costs clean climbing in a short fine-tune.</b> Training with a late map and motor delays (rounds 4 and 7) lowered clean stairs by 6 to 13 points.</li>
</ul>
<h2>Held-out cells</h2>
{"".join(s)}
<p>The visible score rose 13 points; the held-out mean rose at most 6 (round 14) and ended 2 points above the start. Gains on the held-out slow-like cells (17.9 cm at a plain 0.5 m/s command: up 70 &rarr; 91 %, down 54 &rarr; 92 %) match the visible slow gain. The 22 cm stair with a late map going up is the weak spot throughout (41 % at the start, 27 % at the end). The second-stair model going up dropped at round 11 and recovered with round 14 (68 %).</p>
<h2>Limits</h2>
<ul>
<li>One fine-tune of 1,000 iterations per round, mostly one seed. Seed noise is a few points: round 11 gave 76.7 and 72.5 on its two seeds.</li>
<li>Changes that need a full retraining look weak here and may be discarded unfairly.</li>
<li>The last 12 of the planned 40 rounds did not run: the agent reached its usage limit at 23:53, so it made no change and the script rejected those rounds at once. They are left out of the chart and table.</li>
<li>Once, in round 13, the agent opened a log file with the held-out results while looking for failure reasons. It wrote this down itself, did not use it for that round, and did not open it again. Rounds after 13 may still be influenced; the held-out numbers should be read with this in mind.</li>
<li>Nothing here has run on the robot.</li>
</ul>
'''
    page("loop.html", "autoresearch loop", content)
