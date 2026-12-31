"""docs/robot-stairs.html from docs/robot-step.html (same style and menu), menu entry on every page, overview row."""
import re, glob
OLD, NEW, NAME, ONAME = "robot-step.html", "robot-stairs.html", "Several steps, 27-31 Dec", "One step up, 26 Dec"
s = open("docs/" + OLD).read(); head = s[:s.index("<h1>")]
head = re.sub(r"<title>.*?</title>", "<title>G1 stair training: several steps, and the first try on real stairs</title>", head)
head = head.replace(f'<a href="{NEW}">{NAME}</a>', "").replace(f"<b>{ONAME}</b>", f'<a href="{OLD}">{ONAME}</a><b>{NAME}</b>')
def bars(title, rows, of, cap, lab=190):
    h = 34 + 30 * len(rows); g = f'<text class="tt" x="10" y="18">{title}</text>'
    for i, (n, v, c) in enumerate(rows):
        y = 34 + 30 * i; w = 340 * v / of
        g += f'<text class="tx" x="{lab}" y="{y+14}" text-anchor="end">{n}</text><rect x="{lab+10}" y="{y}" width="340" height="19" style="fill:var(--line);opacity:.45"/><rect class="{c}" x="{lab+10}" y="{y}" width="{w:.1f}" height="19" rx="2"/><text class="tx" x="{lab+360}" y="{y+14}">{v} of {of}</text>'
    alt = "; ".join(f"{n}: {v} of {of}" for n, v, _ in rows)
    return f'<figure><svg viewBox="0 0 640 {h}" role="img" aria-label="{title}. {alt}">{g}</svg><figcaption>{cap}</figcaption></figure>'
T = lambda h, rows: "<table><tr>" + "".join(f'<th{" class=n" if i else ""}>{c}</th>' for i, c in enumerate(h)) + "</tr>\n" + "\n".join("<tr>" + "".join(f'<td{" class=n" if i else ""}>{c}</td>' for i, c in enumerate(r)) + "</tr>" for r in rows) + "</table>"
body = f'''<h1>Several steps, and the first try on real stairs</h1>
<p class="sub">27 to 31 December 2026. Simulation unless the text says real robot. The real robot always had a safety rope.</p>
<div class="box"><b>In short.</b> In simulation the robot now climbs staircases, also at places it never practised at: 145 of 156 tries. The real robot climbs foam mats every time, but balances at once in only 10 of 25 climbs. The first try on a real staircase with two steps failed. The walker climbs on its toes, and the last three trainings made the climbing worse. A fourth one is running.</div>
<h2>Real robot, 30 December</h2>
<p>"Balanced at once" means: both feet are on top and no foot moves again. This is stricter than the "stood on top" of 26 December, where extra steps were allowed. By the strict rule, 26 December was 0 of 17.</p>
{T(["Step", "Tries", "Climbed", "Balanced at once"], [["7 cm mats", 8, 8, 4], ["10 cm mats", 14, 14, 6], ["14.5 cm mats", 3, 3, 0], ["Real stairs, two steps of 20 cm", 1, 0, 0]])}
<p>Three versions of the walker were used and settings were changed between the tries, so the rows are not a clean comparison. One start on 14.5 cm is left out, because the robot hung too low and it never became a climb.</p>
<h3>What helped</h3>
<ul><li><b>The whole ankle correction.</b> The ankles report a wrong angle: about 1.5 degrees left and 4 degrees right, up and down. Until then only half of it was taken out. On 7 cm: 0 of 3 climbs of the same walker balanced at once with half of the correction, 4 of 4 with all of it.</li>
<li><b>Ankles sideways.</b> With 2 degrees left and 4 degrees right also taken out, the hip stood 0.5 cm beside the middle of the feet instead of 8.5 cm. One try.</li>
<li><b>Weight 1 degree forward.</b> A walker that had practised with the measured joint errors balanced at once on 10 cm in 1 of 3 climbs. With its weight moved 1 degree forward it was 2 of 2, once for 73 seconds. On 14.5 cm it stayed up once, with an extra step.</li></ul>
<h3>The real stairs</h3>
<p>One try, failed. The robot waited about 1.5 seconds, leaned 13 to 15 degrees to the right while climbing and got both feet onto the first step only. The program then stopped it, because it thought the robot stood on the second step: the height counted from the legs was 24 cm too high. It tipped over and fell. The stop rule is repaired and fits the recorded numbers, but has not run on the robot.</p>
<h2>Several steps in simulation</h2>
{T(["Training", "What was new", "Result of the best saved version"], [
["Staircase lessons", "2 to 4 steps instead of one", "82 of 90 on four steps, 72 clean"],
["Narrow steps", "Steps only 88 cm wide", "28 of 30 in the middle, but a wall beside the steps confuses it"],
["Wall", "A wall beside the steps", "28 of 30 straight, toes point down a lot"],
["Scanned place", "The camera sees the scan of a real place", "25 of 30 straight, 27 of 30 slanted; before 10 and 9"],
["Part of the picture", "Only the middle and lower part of the camera picture, plus a flat-foot rule", "26 of 30 straight, 28 of 30 slanted; 78 of 90 on four steps"]])}
{bars("13 new places: reached the top", [("Part of the picture", 145, "s0"), ("Wall", 76, "s0"), ("Many real places", 56, "s0"), ("Scanned place", 23, "s0")], 156, "4 house staircases (first four steps), 6 rooms and 3 places in a hall, 12 tries each. None of these versions had practised there. Usual test with half of the planned errors.")}
<p>With all errors at full size the best version still reached the top at the scanned place in 31 of 60 tries, against 54 in the usual test. With a perfect tilt sensor it was 51 of 60, so that sensor matters most in this test.</p>
<h2>The robot finds the step itself</h2>
<p>Simulation only. The robot is put down anywhere, builds a small map from its depth pictures, walks in front of the middle and climbs.</p>
{T(["Test", "Result"], [["112 new rooms with one step: up and balanced at once", "104, no falls"], ["8 rooms without a step", "8 refused"], ["Stairs, start anywhere around them: stands in front", "40 of 40"], ["Camera sees the scan of a real place: reaches the top", "26 of 56"]])}
<h2>Flat feet</h2>
<p>A person saw in the film that the best version walks on its toes. The table had called these climbs clean. Several versions of a rule followed:</p>
<ul><li>A bent landing costs points: it stopped climbing, 0 of 90.</li><li>A flat landing earns points: it stepped on the spot to collect them.</li><li>Flat the whole time, full strength at once: it stopped climbing, 2 of 90.</li><li>The same rule, growing slowly: 86 of 90, with flatter feet.</li></ul>
<p>Pushing off was still free in these versions, and there the foot stays on its tip: 59 % of the push-off time in the best version for several steps.</p>
<h2>Trainings that made it worse, 30 and 31 December</h2>
{bars("Reached the top of two steps", [("Version they started from", 16, "s0"), ("Flat while pushing off", 9, "s1"), ("Bigger joint errors", 10, "s1"), ("In the simulator, best", 13, "s1"), ("In the simulator, last", 3, "s1")], 30, "Model of the real stairs, all errors at full size, best saved version of each training. One training each, 30 robots.")}
<p>All three also had to keep the foot flat while pushing off, at full strength from the start. This is a suspect, not proven. The third one learned directly in the simulator instead of in a learned world model. Its points rose the whole time while climbing fell: it had learned to wait on the first step, where standing flat pays.</p>
<p><b>Running now:</b> the same training, but a robot that stays one step behind for 3 seconds loses the try. It passes only if at least 7 of 10 saved versions reach the top in 12 or more of 30 tries, and their feet are flatter than before. The rule was written before the training started.</p>
<h2>What this does not show</h2>
<p>Every training ran once, so chance plays a part, and results jump between saved versions. The simulation is too kind: on 14.5 cm the newest one-step walker balanced in 30 of 30 tries in the usual test, the real robot in 0 of 3. The best version for several steps has not climbed the real stairs.</p>
<p>The same story with pictures and films: <a href="https://g1-thinking-steps.vercel.app">a robot learns a step</a>.</p>
</body></html>'''
open("docs/" + NEW, "w").write(head + body)
for f in glob.glob("docs/*.html"):
    if f.endswith(NEW): continue
    t = open(f).read()
    if f'<a href="{NEW}">{NAME}</a>' not in t:
        t, n = re.subn(r'(<a href="robot-step\.html">One step up, 26 Dec</a>|<b>One step up, 26 Dec</b>)', lambda m: m[0] + f'<a href="{NEW}">{NAME}</a>', t, count=1); assert n == 1, f
    if f.endswith("index.html"):
        for a, b in [("updated 26 December 2026", "updated 31 December 2026"),
          ('No staircase yet, and a person still places the robot in front of the step.</td><td><a href="robot-step.html">One step up, 26 Dec</a></td>', f'On 30 December it balanced at once for the first time, in 10 of 25 climbs on mats. The first try on real stairs failed. A person still places the robot in front of the step.</td><td><a href="robot-step.html">One step up, 26 Dec</a>, <a href="{NEW}">{NAME}</a></td>'),
          ('<tr><td><b>Stairs, real robot</b></td>', f'<tr><td><b>Several steps, depth camera</b></td><td>The best version reached the top in 145 of 156 tries at 13 new places (30 Dec, simulation, usual errors). With all errors at full size it fails about half of the time, and it climbs on its toes.</td><td><a href="{NEW}">{NAME}</a></td></tr><tr><td><b>Stairs, real robot</b></td>')]:
            if b not in t: assert t.count(a) == 1, a; t = t.replace(a, b)
        i = t.index("<h2>Pages</h2>"); row = f'<tr><td><a href="{NEW}">{NAME}</a></td>'
        if row not in t[i:]:
            m = re.search(r'<tr><td><a href="v8\.html">.*?</tr>', t[i:]); assert m
            more = '<tr><td><a href="robot.html">Real robot, 23 Dec</a></td><td>First runs of the camera walkers on the real robot, standing test</td><td>Results, 23 Dec</td></tr><tr><td><a href="robot-step.html">One step up, 26 Dec</a></td><td>The first steps climbed on foam mats, 7 to 17 cm</td><td>Results, 26 Dec</td></tr>'
            t = t[:i + m.end()] + more + row + '<td>Staircases in simulation, finding the step, flat feet, 25 climbs on mats and the first try on real stairs</td><td>Results, 27-31 Dec</td></tr>' + t[i + m.end():]
    open(f, "w").write(t)
