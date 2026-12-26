"""docs/robot-step.html from docs/robot.html (same style and menu), menu entry on every page, overview row."""
import re, glob
OLD, NEW, NAME = "robot.html", "robot-step.html", "One step up, 26 Dec"
s = open("docs/" + OLD).read(); head = s[:s.index("<h1>")]
head = head.replace("<title>G1 stair training: first runs on the real robot</title>", "<title>G1 stair training: the real robot climbs one step</title>")
if NEW not in head: head = head.replace("<b>Real robot, 23 Dec</b>", f'<a href="{OLD}">Real robot, 23 Dec</a><b>{NAME}</b>')
else: head = head.replace("<b>Real robot, 23 Dec</b>", f'<a href="{OLD}">Real robot, 23 Dec</a>').replace(f'<a href="{NEW}">{NAME}</a>', f"<b>{NAME}</b>")
R = [("7 cm", "SSSSS"), ("10 cm", "SCSSS"), ("14.5 cm, short top", "CC"), ("14.5 cm, deep top", "SSS"), ("17 cm, deep top", "CNSC")]
g = ""
for i, (n, t) in enumerate(R):
    y = 24 + 34 * i; g += f'<text class="tx" x="180" y="{y+4}" text-anchor="end">{n}</text>'
    for j, c in enumerate(t):
        x = 210 + 42 * j
        g += (f'<circle cx="{x}" cy="{y}" r="11" style="fill:var(--ok)"/><path d="M{x-5} {y}l4 4 7-8" style="stroke:var(--bg);stroke-width:2.5;fill:none"/>' if c == "S" else
              f'<circle cx="{x}" cy="{y}" r="10" style="fill:none;stroke:var(--b);stroke-width:2.5"/>' if c == "C" else
              f'<path d="M{x-8} {y-8}l16 16m0 -16l-16 16" style="stroke:var(--bad);stroke-width:3;fill:none"/>')
    g += f'<text class="tx" x="450" y="{y+4}">stood {t.count("S")} of {len(t)}</text>'
fig = f'<figure><svg viewBox="0 0 640 184" role="img" aria-label="Result of every counted try by step height">{g}</svg><figcaption>Every counted try, in order. Check mark: climbed and stood. Open circle: climbed, then stepped back or fell on top. Cross: did not get properly onto the mats.</figcaption></figure>'
body = f'''<h1>The real robot climbs one step</h1>
<p class="sub">26 December 2026. Unitree G1 with a safety rope, one head depth camera, stacked foam mats as the step.</p>
<div class="box"><b>In short.</b> The first step climbed on the real robot. Up to 14.5 cm it climbed every time. At 17 cm it got up in 3 of 4 tries and stood in 1 of 4. Standing on top is now the weak point, not the climb. The robot does not find the step by itself yet: a person has to place it.</div>
<h2>What was tested</h2>
<p>One walker, trained in simulation only for a single step up and for standing afterwards. The distance to the step and its height were typed into the robot program. A person holds the stick forward; the program stops the walk when both feet are on the step. When the robot waited in front of the step, the program asked for a slow pace until a foot lifted. Without that push it had often just stood there.</p>
{fig}
<table><tr><th>Step height</th><th class="n">Tries</th><th class="n">Climbed</th><th class="n">Stood on top</th></tr>
<tr><td>7 cm</td><td class="n">5</td><td class="n">5</td><td class="n">5</td></tr>
<tr><td>10 cm</td><td class="n">5</td><td class="n">5</td><td class="n">4</td></tr>
<tr><td>14.5 cm, top 60 cm deep</td><td class="n">2</td><td class="n">2</td><td class="n">0</td></tr>
<tr><td>14.5 cm, top 120 cm deep</td><td class="n">3</td><td class="n">3</td><td class="n">3</td></tr>
<tr><td>17 cm, top 120 cm deep</td><td class="n">4</td><td class="n">3</td><td class="n">1</td></tr></table>
<p>Two tries are not counted because the network cable came loose. In one of the 7 cm tries the rope was tight, and in another the network link was lost while the robot stood; the robot had not lost its balance. The deep mats are 60 cm wide, the short ones 120 cm wide, so width changed as well as depth.</p>
<h2>What goes wrong</h2>
<ul><li><b>Start too far to the side.</b> In the first two tries at 17 cm the robot stood about 15 cm right of the middle and landed at the edge of the mats. Lowering the robot in the rope moved it about 10 cm to its right in 5 of 6 tries.</li>
<li><b>Sinking back on top.</b> In the last try at 17 cm it climbed in the middle and stood for about 3 seconds. Then the upper body slowly lost its forward lean, from about 5 to 0 degrees, and it stepped back over the edge. In four good tries the lean stayed at 5 to 7 degrees. The cause is not known.</li>
<li><b>Short first step.</b> The first foot lands with its heel at the front edge, in good tries too.</li></ul>
<h2>What this does not show</h2>
<p>There are few tries per height, and settings were changed between them. All tries were on foam mats with a safety rope. It is one step, not a staircase. The robot was placed by hand and the numbers were typed in.</p>
<h2>A real two-step stair, in simulation only</h2>
<p>We measured a small stair in a hall: 20 cm up, a tread of 28 cm, another 20 cm up. The same walker was tested on a model of it, 24 simulated robots each. This simulation is stricter than the real robot was at 17 cm.</p>
<table><tr><th>Model</th><th class="n">Stood at the end</th></tr>
<tr><td>One 20 cm step with a deep top</td><td class="n">13 of 24</td></tr>
<tr><td>Two-step stair, aim 30 cm behind the first edge</td><td class="n">5 of 24</td></tr>
<tr><td>Two-step stair, aim 15 cm behind the first edge</td><td class="n">8 of 24</td></tr></table>
<p>So the walker is not ready for it. It needs training on narrow treads and on a second step.</p>
<h2>Next</h2>
<ol><li>The robot finds the step itself: look, walk in front of the middle, stand and look again, climb. A first draft measures the step from recorded camera pictures. It has not run on the robot.</li>
<li>Find out why it sinks back on top at 17 cm.</li>
<li>Train a first step that puts the whole foot on the step.</li>
<li>Then the two-step stair: step, stand, next step.</li></ol>
</body></html>'''
open("docs/" + NEW, "w").write(head + body)
for f in glob.glob("docs/*.html"):
    if f.endswith(NEW): continue
    t = open(f).read()
    if f'<a href="{NEW}">{NAME}</a>' not in t:
        t, n = re.subn(r'(<a href="robot\.html">Real robot, 23 Dec</a>|<b>Real robot, 23 Dec</b>)', lambda m: m[0] + f'<a href="{NEW}">{NAME}</a>', t, count=1); assert n == 1, f
    if f.endswith("index.html"):
        t = t.replace('<td>No stair has been climbed on the robot.</td><td>&ndash;</td>', f'<td>One step climbed on the robot for the first time (26 Dec), foam mats, with a safety rope. Up to 14.5 cm it climbed in every counted try; at 17 cm it climbed in 3 of 4 and stood in 1 of 4. No staircase yet, and a person still places the robot in front of the step.</td><td><a href="{NEW}">{NAME}</a></td>').replace("updated 23 December 2026", "updated 26 December 2026")
    open(f, "w").write(t)
