# Builds the report pages into report/ (copy them to docs/): stair tests, speech and face pages, charts as inline SVG.
def bars(title, labels, series, names, ymax, unit="", w=720, h=300, fmt="{:.2f}", note=None):
    L, R, T, B = 52, 12, 34, 64
    pw, ph = w - L - R, h - T - B
    n, k = len(labels), len(series)
    gw = pw / n; bw = min(46, gw * 0.8 / k)
    o = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>']
    for i in range(5):
        v = ymax * i / 4; y = T + ph - ph * i / 4
        o.append(f'<line x1="{L}" x2="{w-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>')
        o.append(f'<text x="{L-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{fmt.format(v)}{unit}</text>')
    for i, lab in enumerate(labels):
        cx = L + gw * (i + 0.5)
        for j, s in enumerate(series):
            v = s[i]
            if v is None: continue
            x = cx - bw * k / 2 + bw * j; bh = ph * min(v, ymax) / ymax
            tip = lab.replace("|", " ") + ": " + names[j] + " " + fmt.format(v) + unit
            o.append(f'<rect x="{x+1:.1f}" y="{T+ph-bh:.1f}" width="{bw-2:.1f}" height="{max(bh,1):.1f}" class="s{j}" rx="2"><title>{tip}</title></rect>')
            o.append(f'<text x="{x+bw/2:.1f}" y="{T+ph-bh-4:.1f}" class="val" text-anchor="middle">{fmt.format(v)}</text>')
        for m, part in enumerate(lab.split("|")):
            o.append(f'<text x="{cx:.1f}" y="{T+ph+16+13*m}" class="ax" text-anchor="middle">{part}</text>')
    x = L
    for j, nm in enumerate(names):
        o.append(f'<rect x="{x}" y="8" width="12" height="12" class="s{j}" rx="2"/><text x="{x+17}" y="18" class="ax">{nm}</text>')
        x += 30 + 7 * len(nm)
    o.append('</svg>')
    return "\n".join(o)

c1 = bars("Old success rate against robots that really climbed, 17.9 cm stairs up",
          ["SONIC|alone", "old|adapter", "v1", "seg05", "seg06", "seg07"],
          [[0.19, 0.646, 0.729, 0.875, 0.854, 0.764], [0.00, 0.021, 0.042, 0.000, 0.007, 0.01]],
          ["finished the clip (old success)", "climbed the stairs"], 1.0)
c2 = bars("SONIC alone: share of runs that climb, by step height",
          ["3 cm", "6 cm", "10 cm", "17.9 cm|(our stair)"], [[0.56, 0.19, 0.04, 0.00]],
          ["climbed"], 1.0, w=560)
c3 = bars("Adapters inside SONIC: distance behind the reference on flat ground",
          ["SONIC|alone", "seg 3", "seg 4", "seg 5", "seg 6", "seg 7", "seg 8"],
          [[0.15, 0.81, 0.90, 0.47, 1.05, 0.12, 0.82]], ["metres behind the reference at the end of a walk clip"], 1.2, unit="")
c4 = bars("From-scratch stock task: stair level at start and after 10 000 iterations",
          ["stairs up", "stairs down", "all terrain"], [[2.5, 2.5, 2.5], [2.43, 2.19, 3.95]],
          ["average start level", "level after 10 000 iterations (top level is 9)"], 9, fmt="{:.1f}", w=560)
c5 = bars("Step heights: stock task, our stair, new task",
          ["stock task|highest step", "our stair", "new task|highest step"], [[10, 17.9, 22]], ["step height in cm"], 25, fmt="{:.1f}", w=560)

g1 = bars("Stairs up 17.9 cm, plain forward command of 0.5 m/s: share of robots at the top",
          ["goal reward|only (A)", "+ speed|reward (I)", "+ face the|goal (N)", "+ knee|rule (O)", "+ strong|penalty (U)"],
          [[0.0, 0.0, 0.987, 0.994, 0.995], [0.0, 0.0, 0.001, 0.179, 0.751]],
          ["reached the top", "reached the top with no knee, shin or arm touch"], 1.0)
g2 = bars("Share of climbs up 17.9 cm with a knee or shin touch, by strength of the contact penalty",
          ["no penalty|(P)", "penalty 1|(N)", "penalty 1 +|knee rule (O)", "penalty 5|(U)"],
          [[0.999, 0.999, 0.845, 0.290]], ["climbs with a knee or shin touch"], 1.0, w=560)
g3 = bars("Old check against the strict check, stairs up 17.9 cm, goal command, 256 robots",
          ["A|(walks backwards)", "N|(face-the-goal fix)", "O|(fix + knee rule)"],
          [[0.996, 0.008, 0.348], [0.996, 1.0, 1.0], [0.0, 0.0, 0.027]],
          ["old check: climbed", "really reached the top", "strict pass: forward, upright, no knock"], 1.0)

def topview():
    o = ['<svg viewBox="0 0 720 250" role="img" aria-label="Top view: how the robot walked to the goal before and after the fix"><title>Top view: how the robot walked to the goal before and after the fix</title>',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>']
    for k, (x0, title, face, lines) in enumerate([
        (0, "Before: walks backwards", 150, ["faces about 150 degrees away from the goal", "moves backwards and sideways, 0.8 m/s", "plain forward command: spins on the spot"]),
        (360, "After the fix: walks forward", 5, ["faces the goal within 2 to 7 degrees", "walks forward", "plain forward command: climbs (98.7 %, old check)"])]):
        cx, cy, gx = x0 + 80, 105, x0 + 300
        o.append(f'<text x="{x0+14}" y="24" class="tt">{title}</text>')
        for i in range(5):
            xx = gx - 70 + i * 14
            o.append(f'<line x1="{xx}" y1="50" x2="{xx}" y2="160" class="st"/>')
        o.append(f'<text x="{gx-42}" y="176" class="ax" text-anchor="middle">stairs</text>')
        o.append(f'<circle cx="{gx}" cy="{cy}" r="7" class="fb"/><text x="{gx}" y="{cy-13}" class="ax" text-anchor="middle">goal</text>')
        import math
        r = math.radians(face); fx, fy = math.cos(r), -math.sin(r)
        o.append(f'<line x1="{cx+34}" y1="{cy}" x2="{gx-90}" y2="{cy}" class="sb" marker-end="url(#ah)"/><text x="{(cx+gx-56)/2}" y="{cy+18}" class="ax" text-anchor="middle">direction of travel</text>')
        o.append(f'<circle cx="{cx}" cy="{cy}" r="20" class="lnm"/>')
        o.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+38*fx:.1f}" y2="{cy+38*fy:.1f}" class="sa" marker-end="url(#ah)"/>')
        o.append(f'<text x="{cx}" y="{cy+40}" class="ax" text-anchor="middle">robot faces</text>')
        for m, t in enumerate(lines):
            o.append(f'<text x="{x0+14}" y="{200+16*m}" class="tx">{t}</text>')
    o.append('<line x1="352" y1="12" x2="352" y2="240" class="grid"/></svg>')
    return "\n".join(o)
g4 = topview()


html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>G1 stair training: tests of 10-11 December 2026</title>
<style>
:root{{--bg:#fff;--fg:#1c1e21;--mut:#5c6370;--line:#d9dce1;--a:#257de0;--b:#f47230;--c:#00b894;--card:#f6f7f9;--bad:#b42318;--ok:#18794e}}
@media(prefers-color-scheme:dark){{:root{{--bg:#14161a;--fg:#e6e8eb;--mut:#9aa3af;--line:#30343b;--a:#338ced;--b:#e76624;--c:#00a888;--card:#1c1f25;--bad:#ff8a80;--ok:#5fd39a}}}}
body{{background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;max-width:860px;margin:0 auto;padding:28px 18px 60px}}
h1{{font-size:1.7rem;line-height:1.25;margin:.2em 0}} h2{{font-size:1.25rem;margin-top:2.2em;border-top:1px solid var(--line);padding-top:1.1em}} h3{{font-size:1.02rem;margin-top:1.5em}}
.sub{{color:var(--mut)}} table{{border-collapse:collapse;width:100%;margin:.8em 0;font-size:.93rem}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}} th{{color:var(--mut);font-weight:600}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:1em 0}}
figure{{margin:1.2em 0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 10px 6px}} figcaption{{color:var(--mut);font-size:.88rem;padding:4px 6px}}
svg{{width:100%;height:auto;display:block}} .grid{{stroke:var(--line);stroke-width:1}} .ax{{fill:var(--mut);font-size:11.5px}} .val{{fill:var(--fg);font-size:11px}}
.s0{{fill:var(--a)}} .s1{{fill:var(--b)}} .s2{{fill:var(--c)}} .ln{{stroke:var(--fg);stroke-width:2;fill:none}} .lnm{{stroke:var(--mut);stroke-width:1.5;fill:none}} .st{{stroke:var(--line);stroke-width:2}} .fa{{fill:var(--a)}} .fb{{fill:var(--b)}} .sa{{stroke:var(--a);stroke-width:3;fill:none}} .sb{{stroke:var(--b);stroke-width:3;fill:none}} .tt{{fill:var(--fg);font-size:13px;font-weight:600}} .tx{{fill:var(--fg);font-size:12px}} .bad{{color:var(--bad);font-weight:600}} .ok{{color:var(--ok);font-weight:600}} code{{background:var(--card);padding:1px 5px;border-radius:4px;font-size:.9em}}
.flow{{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch;margin:1em 0}} .flow div{{flex:1 1 150px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:.9rem}} .flow b{{display:block;margin-bottom:3px}}
</style></head><body>
<p class="sub">Unitree G1 humanoid &middot; simulation only &middot; 10-11 December 2026</p>
<h1>Teaching the G1 to climb stairs: what two days of tests showed</h1>
<p><b>Result in one line (11 December, evening):</b> the number we had been reporting as "85 % success" did not measure climbing at all, and nothing built on the pretrained model climbs a 17.9 cm stair. A policy trained from scratch now walks forward and reaches the top of a 17.9 cm stair in 99 % of the episodes when it gets a plain forward command, in simulation. It is not finished: it knocks its shins on the step edges, and it curves when told to go straight. <b>Update 12 Dec:</b> a later run, V, passes the strict check on 17.9 cm stairs: 96 to 99 % going up over three training seeds, 66 to 85 % going down. It fails on models of our two real stairs and under robot-like sensing. See the <a href="log.html">log of 11-12 Dec</a>.</p>
<div class="box"><b>The four findings</b>
<ol><li>The old success rate counted robots that finished the motion clip while stepping on the spot in front of the stairs. Counted honestly, 0 to 4 % climb.</li>
<li>SONIC alone climbs steps of 3 cm in 56 % of runs, 10 cm in 4 %, and 17.9 cm never.</li>
<li>Small adapters inside the frozen SONIC model (eight training segments) never beat SONIC alone. Whenever the adapter changed SONIC's output, the robot learned to take shorter steps everywhere.</li>
<li>Training a new policy from scratch with a stock task did not learn stairs either, but that task only had steps up to 10 cm. A task with our step heights and a goal-reaching reward is now being tested.</li></ol></div>

<h2>11 December in pictures</h2>
<p>This section sums up the day. The details and all tables are further down.</p>
<div class="flow">
<div><b>1. Morning: "99 % climbed"</b>A policy trained only to reach a goal climbed 17.9 cm stairs in 99 % of the episodes.</div>
<div><b>2. It failed a plain command</b>With "0.5 m/s straight ahead" it did not climb at all. More speed only made it fall.</div>
<div><b>3. Cause: it walked backwards</b>A trace showed the robot faced away from the goal and moved backwards. A forward command was new to it.</div>
<div><b>4. Fix: face the goal</b>The command became forward speed plus turn only, and progress was paid only while facing the goal.</div>
<div><b>5. Stronger contact penalty</b>Five times the penalty for knee, shin and arm contact: clean climbs rose from 0 to 75 % in the old check (strict check: 66 %).</div>
<div><b>6. Two review teams</b>53 agents checked every run and read the papers. Verdict on 11 Dec: good base, but no run passed a strict check yet. Run V passed it later that day.</div>
</div>
<figure>{g4}<figcaption>Top view. Blue arrow: where the robot faces. Orange arrow: where it moves. Before the fix the reward paid for getting closer to the goal in any way, and the command itself asked for slow backward motion whenever the robot faced away. Measured on 512 robots.</figcaption></figure>
<figure>{g1}<figcaption>Each step of the day, tested the same way: stairs up 17.9 cm with a plain forward command, 1024 robots, old check. The letters are the run names. One seed per bar, except the face-the-goal recipe, which a second seed confirms.</figcaption></figure>
<figure>{g2}<figcaption>All four runs have the face-the-goal fix and a plain forward command of 0.5 m/s. The weak penalty changes nothing; five times the penalty cuts the touches to under a third. Old check, which misses some short knocks, so the true shares are higher.</figcaption></figure>
<h3>What the review teams found</h3>
<div class="flow">
<div><b>Run review: 20 agents</b>One reviewer per finished run, five reviewers across all runs (check code, shin contact, command following, training curves, literature), a skeptic for every review, one judge.</div>
<div><b>Paper review: 33 agents</b>Twelve angles read in full (papers and open code), a source critic per angle, six gap topics, a critic of our direction, one editor.</div>
<div><b>Build team: 3 agents</b>A strict frozen check, a test of the shin shape in the robot model, and new training options.</div>
</div>
<figure>{g3}<figcaption>The old check was wrong in both directions. It counted a backward climb as a success (A), and it missed real climbs because it compared the pelvis height with the height at the start, while the robot stops lower at the goal (N, O). The strict check asks for: at the top, never fell, facing forward, upright, no knee, shin or arm knock above 50 N.</figcaption></figure>
<table><tr><th>Question</th><th>Answer of the reviews</th></tr>
<tr><td>Are the shin touches real?</td><td>Yes. Short knocks of 20 to 60 ms, about once per step. Counting only knocks above 50 N, run N has about 9 per climb with a median peak near 570 N (the robot weighs 327 N). The shin of the standing leg hits the edge of the next step. It is not kneeling: the shin carries 0.3 to 4 % of the weight.</td></tr>
<tr><td>Are they needed to climb?</td><td>No. With shin collisions switched off the policy still climbs 97 %.</td></tr>
<tr><td>Does the robot crouch?</td><td>Not while climbing. But the pelvis is tipped 22 to 27 degrees, in one run the waist joint sits at its end stop, and the robot stops about 10 cm low at the goal.</td></tr>
<tr><td>Can a path planner drive it today?</td><td>No. It follows forward speed, but with a zero turn command it curves left (about 180 degrees in 16 s). Stop and turn on the spot were never trained. <b>Update 12 Dec, run V:</b> holding the heading at 0.5 m/s works as well as the training command (95 % up, 88 % down). A zero command on a step does not stop the robot; it walks on about 1 m and 23 % fall within 6 s. Turning on the spot fails.</td></tr>
<tr><td>What do the papers say?</td><td>No paper reports shin contact, crouch or lean on stairs, so there is no known recipe. One idea, that the thick shin shape in the robot model causes the knocks, was tested and ruled out. The reference pose with bent knees is still a possible cause of the low stance. Other stair papers train 8 000 to 50 000 iterations; ours train 3 000.</td></tr></table>
<h3>What is running now (11 December, 21:00)</h3>
<table><tr><th>Where</th><th>What</th><th>Why</th></tr>
<tr><td>Workstation, one after another</td><td>Second and third seed of the strong-penalty run; penalty 10; a run that ends the episode at the first knee touch</td><td>One seed is not enough: two runs with the same seed already differ.</td></tr>
<tr><td>Kaggle, 2 GPUs, about 8 hours</td><td>Long run of the strong-penalty recipe: 12 000 iterations, two seeds, checked at 3 000, 6 000 and 9 000</td><td>To see whether longer training alone helps.</td></tr>
<tr><td>Workstation, after those</td><td>Four runs with the new options: penalty per knock, stand-tall reward, planner-style commands (stop, turn on the spot), and all combined</td><td>To remove the knocks and the low stance, and to make the policy drivable by a path planner.</td></tr>
<tr><td>Colab, 1 GPU</td><td>Strong penalty with stair heights from 10 to 24 cm</td><td>To train at the height of our stair and above.</td></tr>
<tr><td>Build team</td><td>Strict frozen check (finished on 11 Dec)</td><td>The next runs are judged only by the strict check.</td></tr></table>

<h2>The setup</h2>
<div class="flow">
<div><b>Robot and target</b>Unitree G1, 29 joints. Target: a stair with 17.9 cm risers and 30 cm treads; a second test at 22 cm.</div>
<div><b>Route A: SONIC + add-on</b>SONIC is a pretrained whole-body motion-tracking model. It stays frozen; a small trained add-on gets a height scan of the ground (121 values) and corrects the 29 joint targets.</div>
<div><b>Route B: from scratch</b>A new policy trained with PPO on generated stair terrain, with a height scan as input and a velocity command.</div>
</div>
<p>All tests ran in simulation (Isaac Lab for route A, mjlab / MuJoCo-Warp for route B). No robot hardware was moved.</p>

<h2>Decision of 11 December: which three tests run on the GPUs</h2>
<p>By midday on 11 December seven runs were going at once and it was no longer clear what each would tell us. All GPU runs were stopped. Four agent teams then went through three rounds to choose exactly three tests, one per GPU machine: a research team (web search), an evaluation team (reads our code and logs and looks for mistakes), an improvement team (proposes tests) and a judge. In rounds 2 and 3 the teams had to attack the judge's previous pick.</p>

<h3>What we knew when the runs were stopped</h3>
<table><tr><th>Run</th><th>State when stopped</th><th>What it says</th></tr>
<tr><td>Goal reward, Isaac Lab, 4096 robots</td><td>Iteration 504: stair level 8.1 going up (about 18 to 20 cm), 7.9 going down. Share that ended standing at the goal: 70 % up, 61 % down, 94 % flat. 27 % fell.</td><td><span class="ok">First sign of climbing.</span> Not confirmed: nobody watched a rollout, it is a 37-joint robot model with hands, and the numbers mix all step heights.</td></tr>
<tr><td>Goal reward, mjlab, 2048 robots</td><td>Iteration 373: all levels 0, nobody at the goal, robots fell after about 86 steps.</td><td>Nothing. See round 1 below.</td></tr>
<tr><td>Speed reward with our step heights, mjlab (two runs)</td><td>Cancelled after about an hour, no numbers read.</td><td>Nothing.</td></tr></table>

<h3>Thought process, round by round</h3>
<table><tr><th>Round</th><th>What the teams found</th><th>What the judge did with it</th></tr>
<tr><td>1</td><td>
<b>Evaluation:</b> the mjlab run was stopped after 18 million samples. The Isaac Lab run had seen the same number at iteration 187, when it was also still falling everywhere. So the mjlab "zero" is not a result. The mjlab task also had no penalty for falling, random pushes from the first step, and still paid for speed tracking.<br>
<b>Evaluation:</b> the Isaac Lab "70 % at the goal" can be too high. "Arrived" does not check that the robot is upright, and the goal can lie close enough to the stair to count from the last tread.<br>
<b>Research:</b> the published goal-reaching method needs the long horizon of the second critic, not the second critic as such: two critics with the same horizon scored 12 %, one critic 20 %, two horizons 81 %. Its sparse reward needed 20 000 updates. A dense "toward the goal" reward still scored 68 % on terrain.</td>
<td>Picked: (1) check the Isaac Lab checkpoint at fixed step heights, then train the same recipe on our 29-joint robot; (2) a fair mjlab rerun, one critic against two critics; (3) a speed-reward run on Colab.</td></tr>
<tr><td>2</td><td>
All three teams found a mistake in the judge's round-1 rule: "climbed" asked for 6.5 risers on a stair that has 6 or 7, so every test could have read 0 %.<br>
<b>Research and improvement:</b> drop the two-critic arm. Our code used the same horizon for both critics, which is exactly the variant that failed in the paper, and 3000 iterations are too few for it.<br>
<b>Evaluation:</b> in the port to our robot, change only the robot, so that a failure can be traced.</td>
<td>Fixed the "climbed" rule (number of risers taken from the generated terrain, both feet past the last riser, upright, no body contact). Replaced the two-critic arm by an arm with pushes. Cut the mjlab run from 6000 to 3000 iterations after correcting the sample count.</td></tr>
<tr><td>3</td><td>
<b>Research and evaluation:</b> the two simulators build different stairs from the same settings: 7 risers in Isaac Lab, 6 in mjlab. The check must count them per simulator.<br>
<b>Research:</b> mjlab never ends an episode for kneeling or crawling; add a torso-contact stop and log knee and hand contact.<br>
<b>Improvement:</b> the speed-reward test on Colab needs about 40 new untested lines and, at this length, a failure would only mean "too few samples".</td>
<td>Replaced the Colab speed-reward test by a second seed of the mjlab test. A test whose failure cannot be read is waste; a second seed tells us whether the mjlab result is luck.</td></tr></table>

<h3>The three tests</h3>
<table><tr><th>Machine</th><th>Test</th><th>Question</th><th>Pass rule</th></tr>
<tr><td>Local workstation (Isaac Lab)</td><td>Check the saved checkpoint at fixed heights (flat, 10, 17.9, 22 cm; up and down; 1024 episodes each). Then train the same recipe on the 29-joint G1, 4096 robots, 3000 iterations, and check it the same way.</td><td>Was level 8 real climbing, and does the recipe still work on our robot?</td><td>29-joint robot at 17.9 cm: lower 95 % bound of "climbed" at least 60 % up and 60 % down; flat: at least 95 % arrive, at most 2 % fall.</td></tr>
<tr><td>Kaggle (2 GPUs)</td><td>mjlab goal task brought in line with the Isaac Lab recipe (fall penalty, no speed-tracking reward, same weights, 16 s episodes, goals within 30 degrees of a tile axis, torso-contact stop). Arm A without pushes, arm B with pushes. 2048 robots, 3000 iterations, then the same fixed-height check.</td><td>Does the 29-joint mjlab setup take off on stairs, and do pushes stop it?</td><td>Take-off: at least 30 % climb 10 cm. Pass: lower bound at 17.9 cm at least 50 % up and down, flat at least 95 %.</td></tr>
<tr><td>Colab (1 GPU)</td><td>Arm A again with a second seed, 2800 iterations.</td><td>Is the mjlab result repeatable or seed luck?</td><td>At least 30 % climb 10 cm and the 17.9 cm value within 10 points of arm A.</td></tr></table>
<p>The judge's own guesses before the results, so they can be checked later: the Isaac Lab checkpoint climbs 40 to 60 % going up at 17.9 cm; mjlab arm A takes off between iteration 1000 and 1500; pushes cost less than 10 points.</p>

<h3>What was rejected, and why</h3>
<ul><li><b>Sparse goal reward and two critics now:</b> needs separate horizons and about 10 000 or more iterations; at 3000 it would read 0 and prove nothing. It is the next long run if the mjlab test passes.</li>
<li><b>Speed-tracking reward as one of the three:</b> published work says it can climb 18 to 23 cm with a height scan and a fall penalty, but the run we could afford here could not be read if it failed.</li>
<li><b>Continuing the 37-joint Isaac Lab run as the main job:</b> it improves a robot we cannot deploy. Kept only as a diagnostic.</li>
<li><b>Giving the Isaac Lab policy a speed command right away:</b> a second change before the first one (the robot) is proven.</li></ul>

<h3>Open risks</h3>
<ul><li>The 29-joint robot model may not load in Isaac Lab without a download; the fallback is to convert the mjlab model, which adds porting risk.</li>
<li>The new torso-contact stop in mjlab could change early learning.</li>
<li>One seed on the workstation.</li>
<li>The workstation cannot render, so there is no video. Nothing counts as a winner before a replay in a second simulator.</li>
<li>The Colab run dies if the laptop sleeps.</li>
<li>The paper numbers above were collected by the research team through web search and were not re-checked against the papers by a second reader.</li></ul>

<h2>What we are trying: all approaches</h2>
<table><tr><th>#</th><th>Approach</th><th>How it works</th><th>Simulator</th><th>State on 11 December</th></tr>
<tr><td>1</td><td>SONIC alone</td><td>Pretrained whole-body motion tracker follows a stair-climbing motion clip. No view of the ground.</td><td>Isaac Lab</td><td><span class="bad">Fails</span> above 6 cm steps</td></tr>
<tr><td>2</td><td>Add-on outside SONIC</td><td>SONIC stays frozen. A small network sees a height scan and corrects the 29 joint targets.</td><td>Isaac Lab</td><td><span class="bad">Fails</span>: finishes clips, 0 to 4 % climb</td></tr>
<tr><td>3</td><td>Adapters inside SONIC (LoRA)</td><td>Small trainable layers inside the frozen SONIC network, trained on stair clips.</td><td>Isaac Lab</td><td><span class="bad">Fails</span>: eight segments, robot learns shorter steps</td></tr>
<tr><td>4</td><td>New policy, speed command</td><td>Trained from scratch with PPO. Input: body state, height scan, wanted speed. Reward: match the wanted speed.</td><td>mjlab</td><td>Stock task: no stair progress. With our step heights: running, kept as the comparison</td></tr>
<tr><td>5</td><td>New policy, goal reward</td><td>Same network and input, but the command points at a goal behind the stairs. Reward: getting closer to the goal and standing at it.</td><td>mjlab and Isaac Lab</td><td>Isaac Lab, 37-joint robot: climbs 17.9 cm, 99 % up and down in the old fixed-height check (withdrawn: the old check also counted backward walking). 29-joint port: still falling, being fixed. mjlab: training at mid stair levels</td></tr>
<tr><td>6</td><td>Goal reward with two critics</td><td>As 5, with two value networks: one judges the goal rewards, one judges the walking-style rewards. Their advantages are normalised separately and added.</td><td>mjlab</td><td>Written and load-tested. Set aside until a long run is possible (see decision)</td></tr>
<tr><td>7</td><td>Camera or depth image instead of height scan</td><td>What a published goal-reaching stair method uses, together with a terrain decoder.</td><td>-</td><td>Not started. Only if 5 and 6 are not enough</td></tr></table>

<h3>The policy in approaches 5 and 6</h3>
<div class="flow">
<div><b>Input</b>Body speed and tilt, joint angles and speeds, last action, a height scan of the ground around the robot, and a 3-value command (forward, sideways, turn) that always points at the goal.</div>
<div><b>Policy network</b>A small fully connected network. Output: 29 joint position targets, 50 times per second.</div>
<div><b>Terrain</b>Stairs up, stairs down and flat ground. Ten levels from 2 cm to 22 cm step height, 30 cm treads. Our 17.9 cm stair is about level 7.</div>
<div><b>Reward</b>Speed toward the goal measured in the world, a bonus for standing at the goal, plus the usual terms for upright posture, smooth actions and clean foot placement.</div>
<div><b>Curriculum</b>A robot that arrives moves to higher steps. A robot that covers less than half the way moves to lower steps.</div>
</div>
<p>Why the change from approach 4 to 5: a speed reward measured in the robot's own frame can be collected by stepping on the spot in front of a stair. A goal behind the stair cannot be reached without climbing it. The command keeps the same three values a navigation planner sends, so the policy can later be driven by the planner without changes.</p>
<p>Training method for 4 to 6: PPO, 2048 simulated robots in parallel (4096 in Isaac Lab), free cloud GPUs (Kaggle, Colab) for mjlab and one local workstation GPU for Isaac Lab.</p>

<h2>The plan</h2>
<table><tr><th>Step</th><th>What</th><th>Pass rule</th><th>State</th></tr>
<tr><td>1</td><td>The three tests chosen on 11 December (approach 5 in both simulators)</td><td>See the decision section: share of robots that really climb at fixed 10, 17.9 and 22 cm</td><td>Running</td></tr>
<tr><td>2</td><td>Long run of the best variant</td><td>Stair level reaches 7 or more (17.9 cm)</td><td>Open</td></tr>
<tr><td>3</td><td>Honest evaluation on fixed stairs of 17.9 cm and 22 cm, up and down, several seeds, with videos</td><td>"Climbed" counted by where the robot ends, not by a finished clip</td><td>Open</td></tr>
<tr><td>4</td><td>Check the same policy in a second physics engine</td><td>Climb rate does not collapse</td><td>Open</td></tr>
<tr><td>5</td><td>Match the robot model. The Isaac Lab run uses the stock G1 model with hands (37 joints); our robot has 29 joints.</td><td>Trained on the 29-joint model</td><td>Open</td></tr>
<tr><td>6</td><td>Drive the policy from the navigation planner in the simulated hall</td><td>Robot follows planner commands across a stair</td><td>Open</td></tr>
<tr><td>7</td><td>Hardware, only after steps 1 to 6 pass: a low two-step stair, robot secured on a gantry, started by a person</td><td>-</td><td>Not planned yet</td></tr></table>
<p>If the mjlab test passes, the next long run is approach 6 with separate horizons. If nothing climbs on the 29-joint robot, the next thing to try is approach 7 (camera input and terrain decoder), not a longer run of the same setup.</p>

<h2>1. The success rate did not measure climbing</h2>
<p>A test run counted as a success when the robot finished the motion clip while staying inside limits on body height, body orientation and limb positions. All of these are measured relative to the robot's own body, and the reference motion was placed on the ground under the robot. No rule asked where the robot was along the path. A robot that stayed on the start platform and stepped on the spot "finished the clip".</p>
<p>The new measure, <b>climbed</b>, counts a run only if the robot finished upright and did at least all but one of the steps the clip asks for.</p>
<figure>{c1}<figcaption>17.9 cm stairs going up, 48 stair clips per seed (seg05 to seg07: three seeds). Grey is the number we reported for days. Blue is the share of robots that actually got up the stairs.</figcaption></figure>
<table><tr><th>Checkpoint</th><th>Scene</th><th class="n">Finished clip</th><th class="n">Finished and did 1+ step</th><th class="n">Climbed</th><th class="n">Mean steps done / asked</th></tr>
<tr><td>old adapter</td><td>up 17.9 cm</td><td class="n">0.65</td><td class="n">0.15</td><td class="n">0.02</td><td class="n">0.67 / 3.69</td></tr>
<tr><td>old adapter</td><td>down 17.9 cm</td><td class="n">0.60</td><td class="n">0.33</td><td class="n">0.08</td><td class="n">2.10 / 3.81</td></tr>
<tr><td>v1</td><td>up 17.9 cm</td><td class="n">0.73</td><td class="n">0.10</td><td class="n">0.04</td><td class="n">0.42 / 3.90</td></tr>
<tr><td>seg05</td><td>up 17.9 cm</td><td class="n">0.88</td><td class="n">0.08</td><td class="n">0.00</td><td class="n">0.16 / 4.15</td></tr>
<tr><td>seg06</td><td>up 17.9 cm</td><td class="n">0.85</td><td class="n">0.12</td><td class="n">0.01</td><td class="n">0.28 / 4.15</td></tr>
<tr><td>seg06</td><td>up 22 cm</td><td class="n">0.88</td><td class="n">0.06</td><td class="n">0.00</td><td class="n">0.15 / 4.19</td></tr>
<tr><td>seg06</td><td>down 17.9 cm</td><td class="n">0.83</td><td class="n">0.40</td><td class="n">0.12</td><td class="n">1.50 / 4.06</td></tr></table>
<p>The training between the old adapter and seg06 raised the old number from 0.65 to 0.85 and at the same time <span class="bad">lowered</span> the mean number of steps climbed from 0.67 to 0.28. The training had been rewarding safe standing.</p>

<h2>2. What SONIC can do without any add-on</h2>
<figure>{c2}<figcaption>SONIC alone on stair clips at four step heights, share of runs that climbed.</figcaption></figure>
<p>A second sweep with 36 synthetic reference motions per height shows where it breaks:</p>
<table><tr><th>Step height</th><th class="n">Climbed (of 36)</th><th class="n">Foot never passed the first riser</th><th class="n">Foot on the first tread, body did not follow</th></tr>
<tr><td>5 cm</td><td class="n">31</td><td class="n">1</td><td class="n">4</td></tr><tr><td>8 cm</td><td class="n">6</td><td class="n">5</td><td class="n">25</td></tr>
<tr><td>10 cm</td><td class="n">0</td><td class="n">13</td><td class="n">21</td></tr><tr><td>12 cm</td><td class="n">0</td><td class="n">24</td><td class="n">12</td></tr>
<tr><td>15 cm</td><td class="n">0</td><td class="n">30</td><td class="n">5</td></tr><tr><td>17.9 cm</td><td class="n">0</td><td class="n">33</td><td class="n">3</td></tr>
<tr><td>22 cm</td><td class="n">0</td><td class="n">36</td><td class="n">0</td></tr></table>
<p>Up to about 10 cm the foot reaches the tread but the body is not pushed up. From 12 cm on the foot is lifted high enough but stays in front of the riser. A further test showed that SONIC's motion does not react when the reference is lifted in height, so the frozen model itself carries no "step higher" signal.</p>

<h2>3. Adapters inside SONIC (eight segments, one night)</h2>
<p>Low-rank updates (rank 16) were added to the seven linear layers of SONIC's action decoder, gated by the height scan: 339 thousand trainable values next to 25.9 million frozen ones. With the gate off, the model is exactly SONIC.</p>
<figure>{c3}<figcaption>Flat ground, walk clips: how far behind the reference motion the robot ends. SONIC alone drifts 0.15 m. Every segment that changed SONIC's output walks much shorter; segment 7 stayed close to SONIC and learned nothing on stairs.</figcaption></figure>
<table><tr><th>Segment</th><th>Change</th><th class="n">Up 17.9 cm: finished / climbed</th><th class="n">Down 17.9 cm</th><th class="n">Up 22 cm</th><th class="n">Flat: behind reference</th></tr>
<tr><td>SONIC alone</td><td>baseline (one seed)</td><td class="n">0.19 / 0.00</td><td class="n">0.15 / 0.15</td><td class="n">0.56 / 0.00</td><td class="n">0.15 m</td></tr>
<tr><td>1, 2</td><td>ending rule "0.6 m from the reference, any direction"; weaker pushes</td><td colspan="4">stopped early: the rule ended 18-27 % of flat-ground episodes because SONIC itself drifts that far</td></tr>
<tr><td>3</td><td>rule counts only lag behind; first stair rows 2 cm</td><td colspan="3">stopped at iteration 305</td><td class="n">0.81 m</td></tr>
<tr><td>4</td><td>+ penalty on lag (weight 1)</td><td class="n">0.12 / 0.00</td><td class="n">0.15 / 0.08</td><td class="n">0.23 / 0.00</td><td class="n">0.90 m</td></tr>
<tr><td>5</td><td>penalty weight 4, leg joints only</td><td class="n">0.09 / 0.00</td><td class="n">0.19 / 0.12</td><td class="n">0.29 / 0.01</td><td class="n">0.47 m</td></tr>
<tr><td>6</td><td>segment 5 continued</td><td class="n">0.03 / 0.01</td><td class="n">0.05 / 0.05</td><td class="n">0.02 / 0.00</td><td class="n">1.05 m</td></tr>
<tr><td>7</td><td>less exploration noise</td><td class="n">0.17 / 0.00</td><td class="n">0.06 / 0.06</td><td class="n">0.40 / 0.00</td><td class="n">0.12 m</td></tr>
<tr><td>8</td><td>segment 7, larger policy steps</td><td class="n">0.03 / 0.00</td><td class="n">0.00 / 0.00</td><td class="n">0.05 / 0.00</td><td class="n">0.82 m</td></tr></table>
<h3>Why it fails</h3>
<ul><li><b>The reward does not see lost ground.</b> SONIC's tracking rewards compare the robot to the clip relative to the robot's own body. Short steps in front of the stairs still look like the clip; stepping up risks a fall that ends the episode. Short steps have the higher expected reward. This explanation fits all eight segments but was not tested directly.</li>
<li><b>The fixes were too weak.</b> The lag penalty was about 2 % of the reward at weight 1; at weight 4 the slide came later but still came.</li>
<li><b>It leaks to flat ground.</b> The adapter weights are shared across all terrain; only the gate sees the ground.</li>
<li><b>Lower noise was not the cure.</b> Segment 7 kept the walking intact only because the adapter stayed near zero. Segment 8 slid again at the same low noise.</li></ul>
<p>Open idea, not tried: replace the lag penalty with a reward for progress along the reference path in the world frame.</p>

<h2>4. From scratch with the stock task</h2>
<p>Task <code>Mjlab-Velocity-Rough-Unitree-G1</code> from mjlab 1.6.1, unchanged. Two seeds on Kaggle (one T4 GPU each, 2048 robots, 10 000 iterations, 8 h 14 min) and one run on Colab that was lost when the machine disconnected at about iteration 1158.</p>
<figure>{c4}<figcaption>Terrain level per robot, averaged. Robots start on a random level from 0 to 5 (average 2.5). After 10 000 iterations the stair robots are where they started.</figcaption></figure>
<figure>{c5}<figcaption>The stock task's stairs stop at 10 cm. Even a perfect result would not have reached our stair.</figcaption></figure>
<table><tr><th>Setting of the stock task</th><th>Value</th><th>Consequence</th></tr>
<tr><td>Step height</td><td>0 to 10 cm over 10 levels</td><td>Cannot reach 17.9 cm</td></tr>
<tr><td>Stair share</td><td>2 of 7 terrain columns</td><td>Most experience is not stairs</td></tr>
<tr><td>Start level</td><td>random 0 to 5</td><td>A mean of 2.4 is not progress</td></tr>
<tr><td>Noise on the height scan</td><td>&plusmn;10 cm</td><td>As large as the highest step; small steps may be invisible (not verified)</td></tr>
<tr><td>Top level</td><td>robot is sent to a random level</td><td>The mean never reaches 9</td></tr></table>
<p>Early training on Colab looked normal: falls per report dropped from 294 to 11 and the mean episode grew from 8 to 377 steps by iteration 1158. The policy learned to walk; it did not learn stairs.</p>

<h2>5. What is running now</h2>
<table><tr><th></th><th>Stock task</th><th>New task</th></tr>
<tr><td>Step height</td><td>0 to 10 cm</td><td>2 to 22 cm (17.9 cm is about level 7)</td></tr>
<tr><td>Terrain columns</td><td>7, two of them stairs</td><td>3: stairs up, stairs down, flat</td></tr>
<tr><td>Start level</td><td>random 0 to 5</td><td>0 or 1</td></tr>
<tr><td>Noise on the height scan</td><td>&plusmn;10 cm</td><td>&plusmn;2 cm (one comparison run keeps &plusmn;10 cm)</td></tr></table>
<p>The seven runs of the morning of 11 December were all stopped (see the decision section above). The three chosen tests, state at 13:20 on 11 December:</p>

<h3>Test 1: fixed-height check of the saved Isaac Lab checkpoint (37-joint robot, iteration 500)</h3>
<p>1024 episodes per cell, goal 3.5 m away on the tile axis, no pushes, no curriculum. "Climbed" counts only if the pelvis rose or fell by at least 6.5 of the 7 risers, both feet passed the last riser, and no torso contact happened. "Strict" also rejects episodes where a knee, hand or the pelvis came within 3 cm of the ground. The lower bound is the 95 % Wilson bound.</p>
<table><tr><th>Cell</th><th>Climbed (lower bound)</th><th>Strict (lower bound)</th><th>Reached goal, old rule</th><th>Fell</th></tr>
<tr><td>flat</td><td>-</td><td>-</td><td>99.9 %</td><td>0.1 %</td></tr>
<tr><td>up 10 cm</td><td>99.9 % (99.4)</td><td>99.9 % (99.4)</td><td>99.9 %</td><td>0.1 %</td></tr>
<tr><td><b>up 17.9 cm</b></td><td><b>99.2 % (98.5)</b></td><td>99.2 % (98.5)</td><td>98.8 %</td><td>1.2 %</td></tr>
<tr><td>up 22 cm</td><td>93.1 % (91.3)</td><td>69.7 % (66.8)</td><td>91.6 %</td><td>8.4 %</td></tr>
<tr><td>down 10 cm</td><td>99.9 % (99.4)</td><td>99.8 % (99.3)</td><td>99.8 %</td><td>0.2 %</td></tr>
<tr><td><b>down 17.9 cm</b></td><td><b>98.8 % (98.0)</b></td><td>95.4 % (93.9)</td><td>98.3 %</td><td>1.7 %</td></tr>
<tr><td>down 22 cm</td><td>96.1 % (94.7)</td><td>79.3 % (76.7)</td><td>89.6 %</td><td>10.4 %</td></tr></table>
<p><span class="ok">The loophole the teams feared is not there:</span> at 17.9 cm the old "reached" number and the strict "climbed" number agree within one point. Median time to the top is about 2.5 s. At 22 cm a knee comes close to the step in about a quarter of the episodes going up. The judge had guessed 40 to 60 % at 17.9 cm going up; the result is far better.</p>
<p><span class="bad">Corrections after an independent review of this check:</span> the counting is right, but the result is weaker than it looks. (1) The robot does not walk, it sprints: 1.1 to 2.1 m/s, about 8 steps per second, torso leaning 30 to 34 degrees, knee joints at their speed limit. The reward paid for speeds up to 1.5 m/s. (2) In this robot model only the torso and the two feet have collision shapes, so shins and knees can pass through the step edges without the simulator noticing. (3) "Climbed" was not taken back when the robot fell afterwards. Counting "climbed and did not fall", 17.9 cm comes out at about 98 %. The 22 cm numbers do not hold. So this test shows that the reward recipe works, not that this policy is usable.</p>
<p><b>Limits:</b> this is the 37-joint robot model with hands, not our 29-joint G1, and nobody has watched a rollout yet (the workstation cannot render). The contacts of knees and hands are checked geometrically because those links have no collision shape in this model.</p>

<h3>Test 1, part 2: the same recipe on our 29-joint G1</h3>
<p><span class="ok">Update 13:20:</span> after the fault was found the run was restarted. At iteration 2716 of 3000 the robots stand at stair level 6 of 9, 98 % end at the goal and 1.8 % fall. The fixed-height check follows when training ends.</p>
<p><span class="bad">Result of the fixed-height check: failed, 0 % climbed.</span> The robot reaches the goal in 96 to 97 % of the episodes at every step height, but it does so on hands and knees: the pelvis drops to about 0.2 m, a knee touches in 95 to 98 % and a hand in over 99 % of the episodes. The "98 % at the goal" during training was crawling. Nothing in the task forbids it: the only fall rule is torso contact. The 37-joint model above could not crawl like this because its knees and hands have no collision shapes, which is why it looked so good. Flat ground also misses the rule (3.1 % falls, allowed 2 %).</p>
<p>What changed for the restart: the first attempt used a robot file with 14 extra finger joints, feet spawned 3.5 cm inside the ground and gains meant for arm work. The restart uses the same 29-joint model as the mjlab runs (collision shapes on shins, thighs, arms) and caps the paid speed at 0.8 m/s.</p>
<p>First attempt: <span class="bad">failed.</span> At iteration 1350 of 3000 every robot still fell after about 80 control steps (stair level 0, nobody at the goal). The 37-joint run stopped falling by iteration 200, so this points to a setup fault in the port (robot model, gains, joint order or the reset), not to slow learning. The run was stopped at iteration 1350 to find the cause before a restart.</p>

<h3>Tests 2 and 3: the mjlab goal task (29-joint G1), training numbers</h3>
<p>These are curriculum numbers during training, pooled over all step heights. The fixed-height check runs after training.</p>
<table><tr><th>Run</th><th>Iteration</th><th>Stair level down / up</th><th>Reached the goal</th><th>Knee or hand contact in the episode</th></tr>
<tr><td>Kaggle arm A, no pushes, seed 1</td><td>about 1100 of 3000</td><td>6.2 / 6.4</td><td>69 %</td><td>54 %</td></tr>
<tr><td>Kaggle arm B, pushes, seed 1</td><td>about 1100 of 3000</td><td>6.1 / 7.0</td><td>50 %</td><td>58 %</td></tr>
<tr><td>Colab, no pushes, seed 2</td><td>1207 of 2800</td><td>6.0 / 6.2</td><td>77 %</td><td>46 %</td></tr></table>
<p>The take-off rule (at least 30 % climb 10 cm) looks likely to be met: robots are at mid levels and most reach the goal. Seed 2 behaves like seed 1, so the take-off is not luck. Knee or hand contact in about half of the episodes is the open risk: the strict count at 17.9 cm may come out well below the reached share.</p>

<h3>Test 2, final check (Kaggle, 3000 iterations, 1024 episodes per cell)</h3>
<p><b>Note of 12 Dec:</b> these are old-check numbers. One of the two runs walked backwards; the strict check gives 0 % for that.</p>
<p>Same "climbed" rule as above, 6 risers, goal 3.5 m away, speed 0.5 to 0.8 m/s. In mjlab the shins have collision shapes, so "clean" (climbed and no knee, shin or arm ever touched the stair) is a real measurement here. The lower bound is the 95 % Wilson bound.</p>
<table><tr><th>Cell</th><th>A (no pushes): climbed (lower bound)</th><th>A: clean</th><th>A: fell</th><th>B (pushes): climbed (lower bound)</th><th>B: clean</th><th>B: fell</th></tr>
<tr><td>flat, reached the goal standing</td><td>99.8 %</td><td>-</td><td>0.2 %</td><td>99.9 %</td><td>-</td><td>0.1 %</td></tr>
<tr><td>up 10 cm</td><td>99.7 % (99.1)</td><td>85.8 %</td><td>0.2 %</td><td>94.5 % (93.0)</td><td>68.5 %</td><td>0.9 %</td></tr>
<tr><td>down 10 cm</td><td>99.8 % (99.3)</td><td>98.8 %</td><td>0.2 %</td><td>99.3 % (98.6)</td><td>98.8 %</td><td>0.1 %</td></tr>
<tr><td><b>up 17.9 cm</b></td><td><b>99.0 % (98.2)</b></td><td>36.3 %</td><td>0.9 %</td><td><b>99.4 % (98.7)</b></td><td>53.5 %</td><td>0.6 %</td></tr>
<tr><td><b>down 17.9 cm</b></td><td><b>99.1 % (98.3)</b></td><td>92.4 %</td><td>0.4 %</td><td><b>98.7 % (97.8)</b></td><td>85.1 %</td><td>0.6 %</td></tr>
<tr><td>up 22 cm</td><td>99.7 % (99.1)</td><td>12.0 %</td><td>0.3 %</td><td>99.4 % (98.7)</td><td>25.3 %</td><td>0.6 %</td></tr>
<tr><td>down 22 cm</td><td>99.3 % (98.6)</td><td>80.1 %</td><td>1.1 %</td><td>98.4 % (97.5)</td><td>67.3 %</td><td>1.7 %</td></tr>
<tr><td>up 17.9 cm, fixed command 0.5 m/s straight ahead</td><td>0 %</td><td>-</td><td>4.2 %</td><td>0 %</td><td>-</td><td>11.2 %</td></tr>
<tr><td>down 17.9 cm, fixed command 0.5 m/s straight ahead</td><td>13.0 %</td><td>-</td><td>29.8 %</td><td>6.2 %</td><td>-</td><td>48.6 %</td></tr></table>
<p>Judged by the rules fixed before the runs:</p>
<ul><li><span class="ok">Take-off: passed.</span> At iteration 1000, 92 % (A) and 97 % (B) climbed 10 cm; the rule asked for 30 %.</li>
<li><span class="ok">Main rule: passed by both arms.</span> Lower bound at 17.9 cm is 98 % up and down (rule: 50 %), flat 99.8 % (rule: 95 %). A policy trained from scratch in mjlab climbs the hall stair height and also 22 cm.</li>
<li><span class="ok">Pushes cost nothing:</span> A and B differ by less than one point at 17.9 cm (rule: a gap counts from 10 points).</li>
<li><span class="bad">Clean climbing: not reached.</span> Going up 17.9 cm, a knee, shin or arm touches the stair in 46 to 64 % of the episodes; at 22 cm in 75 to 88 %. The robot gets up, but it leans on the steps. Going down is much cleaner.</li>
<li><span class="bad">Fixed-command check: failed.</span> With a constant "0.5 m/s straight ahead" instead of the goal command, the robot does not climb at all (0 %; rule: at least 40 % of the goal-cell value). The policy has learned to follow the goal command of training, not a plain speed command as a path planner would send it.</li></ul>
<p><span class="bad">Correction, 14:10: the policy walks to the goal backwards.</span> A trace of arm A (512 robots, command and motion every half second) shows that during a successful run the robot faces about 150 degrees away from the goal the whole time. It moves backwards and sideways (-0.65 m/s forward, +0.45 m/s sideways in its own frame, 0.8 m/s toward the goal) and ignores the turn command, which stays at its maximum for the whole walk. This holds on flat ground and on the 17.9 cm stairs. So the 99 % above is real climbing by height, but backwards. The reward only paid for getting closer to the goal, not for facing it.</p>
<p>This also explains the failed fixed-command check. In training the policy only ever saw a small backward command with a full turn command. A plain "forward" command is new to it: at 0.5 m/s it spins on the spot at about 150 degrees per second and moves 0.8 m in 16 s; at 0.8 m/s it spins faster and falls in 31 % of the episodes on flat ground. Fixing the speed of the goal command at 0.5 or at 0.8 m/s changes nothing (99.8 % and 98.8 % climbed), so speed is not the cause.</p>
<h3>The fix: face the goal (16:20)</h3>
<p><b>Note of 12 Dec:</b> the numbers in this section are from the old check. The strict check of run N gives 0.4 % up with the plain command, 72 % down with the plain command, 79 % down with the goal rule and 61 % down on 22 cm.</p>
<p>Two runs that only added a reward for matching the commanded speed (weight 1.0 and 2.0) did not help: the robot still walked backwards and a plain forward command still failed. The reason is that the command itself asked for slow backward motion whenever the robot faced away from the goal. The fix has two parts: the command is now forward speed plus turn only, as a path planner sends it, and progress toward the goal is paid only while the robot faces the goal.</p>
<p>First run with the fix (one seed, 3000 iterations, 1024 episodes per cell, contact penalty on):</p>
<table><tr><th>Cell</th><th>Climbed (lower bound)</th><th>Fell</th><th>Knee or shin touched</th><th>Touch longer than 0.2 s</th></tr>
<tr><td>flat, plain forward 0.5 m/s</td><td>walks, 4.6 m</td><td>0 %</td><td>0 %</td><td>0 %</td></tr>
<tr><td>flat, plain forward 0.8 m/s</td><td>walks, 12 m</td><td>0 %</td><td>0 %</td><td>0 %</td></tr>
<tr><td><b>up 17.9 cm, plain forward 0.5 m/s</b></td><td><b>98.7 % (97.8)</b></td><td>2.1 %</td><td>99.9 %</td><td>0.7 %</td></tr>
<tr><td>up 17.9 cm, plain forward 0.8 m/s</td><td>97.4 % (96.2)</td><td>4.4 %</td><td>99.9 %</td><td>0.3 %</td></tr>
<tr><td><b>down 17.9 cm, plain forward 0.5 m/s</b></td><td><b>99.6 % (99.0)</b></td><td>3.1 %</td><td>44 %</td><td>1.4 %</td></tr>
<tr><td>down 17.9 cm, goal command</td><td>99.2 % (98.5)</td><td>0.9 %</td><td>2.4 %</td><td>0 %</td></tr>
<tr><td>down 22 cm, goal command</td><td>95.9 % (94.5)</td><td>5.1 %</td><td>3.9 %</td><td>0.1 %</td></tr></table>
<p><span class="ok">The robot now faces where it walks</span> (heading error 2 to 7 degrees with the goal command) <span class="ok">and climbs with a plain forward command</span>, which is what a path planner sends. <span class="bad">Open:</span> going up, a knee or shin touches a step in every episode. The touch is short (longer than 0.2 s in under 1 % of the episodes), so it is a shin brushing the step edge and not kneeling, but it is not clean. With the goal command going up, the robot reaches the goal in 99.8 % of the episodes, but the "climbed" rule does not fire because the robot stops in a crouch about 17 cm low right at the top edge; that cell needs a corrected rule and is left out of the table. Runs with a hard rule against knee contact and a second seed are in progress.</p>
<p><b>Test 3 (Colab, seed 2) is lost.</b> The free machine was taken away during training; the last reading was iteration 1207 of 2800 with numbers close to seed 1 at the same point. So the result above rests on one seed with two arms.</p>
<p><b>What follows from this:</b> the reward must also pay for facing the goal and for moving as commanded. A run with a penalty for knee, shin and arm contact was started before the backward walking was found; it has the same flaw.</p>

<h2>What we got wrong</h2>
<ul><li>Seven runs were started in one morning without a rule for what each result would mean. They were all stopped and replaced by three chosen tests.</li><li>A run was called a failure at iteration 373 although it had seen fewer samples than the working run had when it was still falling.</li><li>The reward paid for matching a speed in the robot's own frame, which a robot can earn without getting anywhere. It took a day of failed runs to change it.</li><li>We reported a success rate for days without checking where the robots ended up.</li>
<li>An 8-hour run was started on a stock task without reading its terrain settings first.</li>
<li>A run was left on a machine that stops when the laptop sleeps.</li></ul>
<h2>Limits of this report</h2>
<ul><li>Everything is simulation. Nothing here says how any of these policies behave on the real robot.</li>
<li>"Climbed" depends on a step counter with fixed thresholds; no videos were reviewed for the tables.</li>
<li>The explanation for the short-step behaviour is a reading of the reward terms, not an experiment.</li>
<li>Most checks use 48 clips and one to three seeds; differences of a few percent are within the seed spread.</li></ul>
</body></html>"""

# ---------- split into a short main page and subpages ----------
import re, html as H
head, body = html.split("<body>", 1)
head += "<body>"
body = body.replace("</body></html>", "")
head = head.replace("</style>", ".nav{font-size:.9rem;margin:0 0 1.4em;padding-bottom:.7em;border-bottom:1px solid var(--line)} .ng{display:flex;gap:2px 14px;padding:2px 0} .ng span{color:var(--mut);flex:0 0 9.5em} .ng div{display:flex;flex-wrap:wrap;gap:2px 14px} .nav a{color:var(--a);text-decoration:none} .nav b{color:var(--fg)} @media(max-width:560px){.ng{flex-wrap:wrap} .ng span{flex-basis:100%;font-size:.82rem;margin-top:.3em}} a{color:var(--a)} .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px;margin:1em 0} .cards a{display:block;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;text-decoration:none;color:var(--fg)} .cards a b{display:block;color:var(--a);margin-bottom:3px} .src{font-size:.88rem;padding-left:1.2em} .src li{margin:.25em 0;overflow-wrap:anywhere} .bx{fill:var(--bg);stroke:var(--mut);stroke-width:1.5} .bxa{fill:var(--bg);stroke:var(--a);stroke-width:2.5} .ar{stroke:var(--mut);stroke-width:2;fill:none} .txs{fill:var(--fg);font-size:10.5px} .da{stroke:var(--b);stroke-width:2;fill:none;stroke-dasharray:5 4}</style>")
GROUPS = [("", [("index.html", "Overview"), ("summary.html", "Project in brief"), ("fulllog.html", "Full log")]),
          ("Stairs: results", [("story.html", "First two days"), ("sonic.html", "Pretrained model"), ("scratch.html", "From scratch"), ("log.html", "Log 11-12 Dec"), ("search.html", "Recipe search"), ("loop.html", "Autoresearch loop"), ("grail.html", "Motion data: GRAIL"), ("depth.html", "Depth camera policy"), ("v8.html", "V8 on stairs, memory"), ("robot.html", "Real robot, 23 Dec")]),
          ("Stairs: method", [("plan.html", "Plan and decisions"), ("method.html", "How results were judged"), ("techniques.html", "Techniques: how and why")]),
          ("Stairs: reading", [("papers.html", "Papers v1: stair methods"), ("papers2.html", "Papers v2: commands"), ("papers3.html", "Papers v3: fresh look")]),
          ("Stairs: next", [("next.html", "What to train"), ("ideas.html", "Ideas: agent team")]),
          ("Brain and senses", [("brain.html", "Brain: architecture idea"), ("camera.html", "Camera only: stair check"), ("selfview.html", "Self view")]),
          ("Speech and face", [("speech.html", "Speech"), ("face.html", "Face recognition")])]
PAGES = [x for _, items in GROUPS for x in items]
def nav(cur):
    o = ['<div class="nav">']
    for g, items in GROUPS:
        o.append('<div class="ng">' + (f'<span>{g}</span>' if g else ""))
        o.append('<div>' + "".join(f"<b>{t}</b>" if f == cur else f'<a href="{f}">{t}</a>' for f, t in items) + "</div></div>")
    return "".join(o) + "</div>"
def page(fname, title, content):
    h = re.sub(r"<title>.*?</title>", f"<title>G1 stair training: {title}</title>", head)
    open("report/" + fname, "w").write(h + nav(fname) + content + "</body></html>")

parts = re.split(r"(?=<h2>)", body)
intro, secs = parts[0], parts[1:]
def pick(*keys):
    return "".join(x for x in secs if any(x.startswith("<h2>" + k) for k in keys))
pics = pick("11 December in pictures")
i = pics.index("The old check was wrong in both directions"); f0 = pics.rfind("<figure>", 0, i); f1 = pics.index("</figure>", i) + 9
fig_old_strict = pics[f0:f1]; pics = pics[:f0] + pics[f1:]

cards = """<h2>More detail</h2><div class="cards">
<a href="plan.html"><b>Plan and decisions</b>The setup, the two routes, and why three tests were chosen on 11 December.</a>
<a href="sonic.html"><b>Tests on the pretrained model</b>The old success rate, what the pretrained model can do alone, and the adapters.</a>
<a href="scratch.html"><b>Tests from scratch</b>Every from-scratch run with its numbers, up to the face-the-goal fix.</a>
<a href="method.html"><b>How results were judged</b>The test cells, the old check and its faults, the strict check, the agent reviews, the shin shape test.</a>
<a href="papers.html"><b>Papers v1: stair methods</b>What was read, how it was checked, the method families as diagrams, and the full source list.</a>
<a href="papers2.html"><b>Papers v2: commands</b>How other groups tell a stair-walking policy where to go: velocity, goal point or waypoint. Diagrams, comparison tables, and what it means for us.</a>
<a href="papers3.html"><b>Papers v3: fresh look</b>Nine teams looked at the problem again from zero, each in a different direction. What they found, what we had missed, and what runs now.</a>
<a href="log.html"><b>Log 11-12 Dec: thinking and results</b>Each question we asked after the first good run, what we tested, what came out, where we were wrong, and the newest numbers.</a>
</div>"""
page("story.html", "first two days", intro + pics + cards)
page("plan.html", "plan and decisions", "<h1>Plan and decisions</h1>" + pick("The setup", "Decision of 11 December", "What we are trying", "The plan"))
page("sonic.html", "tests on the pretrained model", "<h1>Tests on the pretrained model</h1>" + pick("1. ", "2. ", "3. "))
page("scratch.html", "tests from scratch", "<h1>Tests from scratch</h1>" + pick("4. ", "5. "))

# ---------- diagrams ----------
def chain(title, rows, note=None, w=720):
    """rows: list of (row label, [box texts], index of highlighted box or None). Boxes are joined by arrows."""
    bh, gap, top = 54, 26, 30
    h = top + len(rows) * (bh + gap) + (18 if note else 0)
    o = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>',
         '<defs><marker id="am" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
         f'<text x="8" y="18" class="tt">{title}</text>']
    for r, (lab, boxes, hi) in enumerate(rows):
        y = top + r * (bh + gap); x0 = 96; n = len(boxes); ag = 30 if n < 4 else 22; tc = "tx" if n < 4 else "txs"
        bw = (w - x0 - 8 - ag * (n - 1)) / n
        for m, part in enumerate(lab.split("|")):
            o.append(f'<text x="8" y="{y+24+14*m}" class="ax">{part}</text>')
        for k, b in enumerate(boxes):
            x = x0 + k * (bw + ag)
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{bh}" rx="6" class="{"bxa" if k == hi else "bx"}"/>')
            ls = b.split("|"); yy = y + bh / 2 - 7 * (len(ls) - 1) + 4
            for m, part in enumerate(ls):
                o.append(f'<text x="{x+bw/2:.1f}" y="{yy+14*m:.1f}" class="{tc}" text-anchor="middle">{part}</text>')
            if k < n - 1:
                o.append(f'<line x1="{x+bw+3:.1f}" y1="{y+bh/2}" x2="{x+bw+ag-4:.1f}" y2="{y+bh/2}" class="ar" marker-end="url(#am)"/>')
    if note:
        o.append(f'<text x="8" y="{h-6}" class="ax">{note}</text>')
    o.append("</svg>")
    return "\n".join(o)

J = "29 joint|targets"
d1 = chain("A. Blind policy: no view of the ground", [("on the|robot", ["joint sensors,|tilt sensor,|speed command", "network with|memory", J], 1)])
d2 = chain("B. Teacher and student: the most common design with a camera or LiDAR",
           [("training|step 1", ["exact ground heights|from the simulator", "teacher policy", J], 1),
            ("training|step 2,|robot", ["camera or LiDAR,|noisy and delayed", "terrain encoder|rebuilds the heights", "student policy|copies the teacher", J], 2)])
d3 = chain("C. One policy with a height scan (what we train)",
           [("training|and robot", ["height scan with noise,|joint sensors,|forward speed + turn", "one policy", J], 1),
            ("training|only", ["exact state of the|robot and the ground", "critic: judges how|good a state is", "reward terms:|progress, contact, posture"], None)])
d4 = chain("D. Motion prior: human clips as a style teacher",
           [("training|and robot", ["sensors and|speed command", "policy", J], 1),
            ("training|only", ["recorded human|walking and stair clips", "discriminator: does this|look like the clips?", "style reward|added to the task reward"], 1)])
d5 = chain("E. Pretrained motion tracker with a terrain branch",
           [("robot", ["reference motion or|motion generator", "pretrained tracker|+ new height-map branch,|whole network retrained", J], 1)])
d6 = chain("F. Planner as a teacher during training",
           [("training|only", ["exact ground heights", "foothold planner picks|where the foot should land", "reward for landing there;|target shown to the critic"], 1),
            ("robot", ["height map and|joint sensors", "policy alone,|no planner on board", J], 1)])
d7 = chain("G. Navigation on top of the walking policy",
           [("robot", ["map and goal", "path planner", "forward speed|+ turn rate", "walking and|stair policy", J], 3)])

def fig(svg, cap):
    return f"<figure>{svg}<figcaption>{cap}</figcaption></figure>"

# ---------- papers page ----------
src = []
for line in open("papers_sources.txt"):
    m = re.match(r"- \[(\d+)\] (.*)", line.strip())
    if not m: continue
    t = H.escape(m.group(2))
    t = re.sub(r"(https?://[^\s,]+)", r'<a href="\1">\1</a>', t)
    src.append(f'<li value="{m.group(1)}">{t}</li>')
papers = f"""<h1>Papers: what was read and what it means for the stair policy</h1>
<p class="sub">Literature session of 11 December 2026. Numbers in square brackets point to the source list at the bottom.</p>
<div class="box"><b>Read this first</b><ul>
<li>Almost all G1 stair sources are preprints from 2025 and 2026 that have not been peer reviewed. Each tests its own method against its own baselines.</li>
<li>Most numbers were read through a summarising tool, not from the PDF. They must be checked against the paper before anyone cites them.</li>
<li>Sources marked "unchecked" in the list were not opened by the source critic.</li></ul></div>

<h2>How the papers were read</h2>
<div class="flow">
<div><b>1. Twelve angles</b>One reader per angle: blind stairs, stairs with a camera or LiDAR, clearance and collision, posture, command following, terrain and curriculum, training recipe, real-robot transfer, pretrained controllers, open code, descending, evaluation.</div>
<div><b>2. A critic per angle</b>A second agent opened the cited sources and checked each key claim. Claims that did not hold were dropped or corrected.</div>
<div><b>3. Six gap topics</b>A second round on what the first missed: why policies crouch, constraints instead of penalties, motion priors, model-based methods, contact accuracy, safety. This round was not checked by a critic.</div>
<div><b>4. Direction critic and editor</b>One agent challenged our own plan. One editor merged everything into a single report. 33 agents in total.</div>
</div>

<h2>The method families, as diagrams</h2>
<p>These are simplified drawings of the families the papers fall into, not the exact network of any single paper. The box with the blue border is the part that is trained.</p>
{fig(d1, "Used in [1] and as the blind baseline in [2] and [3]. The robot feels the steps through its recent sensor history, so it needs memory; a plain network did poorly in [1]. A blind biped did 8 of 10 real climbs in [1]; blind G1 results in simulation disagree widely (98 % in [3], 52 % in [2], with different rules).")}
{fig(d2, "Used in [12], [13], [14], [16] and [17]. A teacher learns with perfect ground heights. A student then learns to act the same way from noisy sensor data. The papers model the sensor errors in detail: gain and offset errors, dropouts, and 100 to 200 ms delay.")}
{fig(d3, "Our task, and close to [5] and to the stock tasks in [29], [31] and [32]. The policy reads a noisy height scan directly. The second row exists only in training. This is the simplest design; the teacher-and-student step in B becomes relevant once the scan comes from a real sensor.")}
{fig(d4, "Used in [5], [20], [34] and based on [37]. A second network compares the robot's motion with human clips and pays a style reward. One paper reports 0 % on stairs up without it [20]. No paper reports pelvis height or knee angle with and without the prior, and stair clips with matching terrain are scarce.")}
{fig(d5, "Used in [57], [58] and [59]. Large motion trackers such as [61] and [62] are trained on flat ground and state no stair ability. The papers that put one on stairs add a height-map input and retrain the network. None does it with a small add-on beside a frozen model, which is the route that failed for us.")}
{fig(d6, "Used in [10] and [71]. A simple planner picks foot targets during training and the policy is paid to hit them. On the robot the policy runs alone. Foothold search in [10] takes about 4 ms for 4096 robots.")}
{fig(d7, "Used in [20], [39] and [40], and the layout we aim for with a standard path planner. Recent stair papers restrict the command to forward speed plus turn, which matches our face-the-goal fix.")}

<h2>What the papers say, by topic</h2>
<table><tr><th>Topic</th><th>Main point</th><th>Meaning for us</th></tr>
<tr><td>Shin and knee contact</td><td>Default humanoid tasks barely price it. Papers that do use weights from 0.001 to 15, on different scales [3][9][12][21][22][23]. No paper tests a shin penalty with and without.</td><td>Our contact penalty is a trial, not a known recipe. The strength matters: five times the weight cut touches from 100 to 29 %.</td></tr>
<tr><td>Clearance before the touch</td><td>A penalty for moving the foot toward a riser or landing on an edge [5]; a shin-to-edge clearance term in an open repository [4].</td><td>Candidates for the next arms. The weights in [5] are not fully given.</td></tr>
<tr><td>Posture</td><td>Upright gaits come from three terms: pelvis height, torso orientation, small penalties on hips, waist and arms [5][14][28]. A height reward measured above the standing feet works on stairs [4][14].</td><td>Built as an option (stand-tall reward, pelvis pitch penalty). No paper gives a lean limit.</td></tr>
<tr><td>Command following</td><td>Forward speed plus turn only [20][39][41]. Wide tracking rewards let a slow robot earn almost full reward [73].</td><td>Matches our fix. A narrower tracking reward is built as an option.</td></tr>
<tr><td>Terrain and curriculum</td><td>Move up a level after walking off the tile, down when covering less than half the commanded distance [23][29]. Other rules: three successes in a row [28].</td><td>"Move up only after a clean climb" is built as an option.</td></tr>
<tr><td>Training length</td><td>1 500 to 50 000 iterations, often 8 000 or more for stairs [14][23][42][50].</td><td>Ours are 3 000. A 12 000-iteration run is going.</td></tr>
<tr><td>Real G1 results</td><td>Short tests: 8 of 10 on 15 cm steps [28], all passed on 12 cm [41], 15 cm stairs shown without counts [5].</td><td>Nobody reports a real G1 on 17.9 cm risers with counts. Real trials are 5 to 30 per cell.</td></tr>
<tr><td>Going down</td><td>The weaker direction in several papers [3][64]. Terms exist for sole overhang and touchdown position [51].</td><td>In our runs down is the easier direction so far.</td></tr>
<tr><td>Evaluation</td><td>Success rules differ and none checks heading or style [1][6][20][23]. Simulation success can hide edge problems that cost 20 to 40 points on the real robot [20].</td><td>We need our own strict check; see <a href="method.html">How results were judged</a>.</td></tr>
<tr><td>Constraints instead of penalties</td><td>End the episode with a probability that grows with the violation [65]; limits on contact probability [66][67]. Unchecked.</td><td>Held back; our "end at the first knee touch" arm is a crude version.</td></tr></table>

<h2>What the source critics threw out</h2>
<ul><li>An edge-penalty result attributed to [26] is not in the paper.</li>
<li>Two "collision" weights quoted as shin penalties ([42] and [29]) are penalties for the robot touching itself.</li>
<li>"Blind methods only reach 10 cm" [13] is contradicted by [1] and [3].</li>
<li>A reading of [5] that its penalty speeds up the curriculum by 1 000 iterations was wrong.</li>
<li>Several failure causes and one "0.32 m riser" claim could not be confirmed.</li>
<li>One idea from the papers was tested by us and ruled out: that the thick shin shape in the robot model causes the knocks. See <a href="method.html">How results were judged</a>.</li></ul>

<h2>What the direction critic said about our plan</h2>
<ul><li>Training from scratch with a height scan is defensible and is what most G1 stair papers do.</li>
<li>The open spot in the literature is a stair policy driven by a standard path planner, reported with honest contact and posture numbers.</li>
<li>The real robot differs from the simulation in ways not yet modelled: sensor blind zones and delay, and motor torque limits.</li></ul>

<h2>Sources</h2>
<ol class="src">{"".join(src)}</ol>"""
page("papers.html", "papers", papers)

# ---------- method page ----------
method = f"""<h1>How results were judged</h1>
<p class="sub">The test cells, the two checks, the agent reviews and the shin shape test. Simulation only.</p>

<h2>The test cells</h2>
<p>Every trained policy is tested the same way after training. One cell is one terrain with one kind of command, run with 256 to 1024 robots at once.</p>
<table><tr><th>Part</th><th>Values</th></tr>
<tr><td>Terrain</td><td>Flat; stairs up and stairs down with risers of 10, 17.9 and 22 cm, 30 cm treads, 6 risers.</td></tr>
<tr><td>Goal command</td><td>The robot gets a goal 3.5 m away; the task turns it into forward speed and turn.</td></tr>
<tr><td>Plain command</td><td>"0.5 m/s straight ahead" (also 0.8 m/s), with no turn. This is what a path planner would send.</td></tr>
<tr><td>Randomness</td><td>Pushes off and a fixed seed for the check. Two runs of the same cell still differ by about 2 points, because the GPU physics is not exactly repeatable.</td></tr></table>

<h2>The old check and its faults</h2>
<p>The old check counted a robot as "climbed" when its pelvis had risen by 5.5 risers, both feet were far from the start, the torso had no contact and the tilt was under 20 degrees at that moment. "Clean" added: no knee, shin or arm touch.</p>
{fig_old_strict}
<table><tr><th>Fault</th><th>Effect</th></tr>
<tr><td>Height compared with the height at the start</td><td>The robot starts 7 cm higher than it walks and stops lower at the goal. Going up, real climbs were missed (0.8 % counted, 100 % real).</td></tr>
<tr><td>No check of facing</td><td>A policy that climbed backwards scored 99.6 %.</td></tr>
<tr><td>Tilt checked at one moment only</td><td>The pelvis tips 30 to 35 degrees during the climb and still passes.</td></tr>
<tr><td>Climbed and later fell still counts</td><td>About 3 % in one cell.</td></tr>
<tr><td>Contact read once per 20 ms step, without a force limit</td><td>Short knocks inside a step are missed; a touch at almost zero force counts as much as a hard hit.</td></tr>
<tr><td>"Knee" means the whole shin</td><td>The numbers called knee contact are mostly shin knocks on step edges.</td></tr>
<tr><td>Arrived at the goal ignores posture</td><td>A robot that sits in a deep squat at the goal counts as arrived.</td></tr></table>

<h2>The strict check</h2>
<p>A robot passes only if all of these hold: both feet on the top step of its own stair, never fell (also not afterwards), walked facing forward, stayed upright, and no knee, shin or arm knock above 50 N. Forces are averaged over the four physics sub-steps of each 20 ms step. It also reports pelvis height above the standing foot, torso and pelvis tilt, knocks per climb, and for plain commands the speed and the drift to the side.</p>
<p>A first version exists and gave the numbers in the chart above. The frozen version is finished. Run V: 96 % going up 17.9 cm (lower bound 94 %). In the chart above, the value for run O (0.03) is from the first version with 256 robots; the frozen check gives 0.004.</p>

<h2>The agent reviews</h2>
<div class="flow">
<div><b>One reviewer per run</b>Each read the training log, the test log and the reward settings of one run and replayed the policy.</div>
<div><b>Five cross-run reviewers</b>The check code, shin contact, command following, training curves, and literature.</div>
<div><b>A skeptic per review</b>Each skeptic tried to disprove one review with its own measurements. Several numbers were corrected this way.</div>
<div><b>One judge</b>Merged the reviews into a verdict and a ranked list of next steps.</div>
</div>
<p>Examples of corrections by skeptics: shin forces of "500 to 1000 N" were 5 ms spikes; averaged over a step the peaks are 250 to 590 N, and the shin carries only 0.3 to 4 % of the weight. "The robot walks too slowly on flat ground" was wrong; it curves, and the straight-line distance hid that.</p>

<h2>The shin shape test</h2>
<p>The papers suggested that the shin in the robot model, a pill shape 4.5 cm in radius, might be thicker than the real shin and cause the knocks. We replayed three trained policies, unchanged, with five shin shapes. Stairs up, 256 robots, mean over three policies and both kinds of command.</p>
<table><tr><th>Shin shape</th><th class="n">17.9 cm: robots with a knock above 50 N</th><th class="n">knocks per climb</th><th class="n">reached the top</th><th class="n">22 cm: reached the top</th></tr>
<tr><td>Pill, 4.5 cm (as trained)</td><td class="n">75 %</td><td class="n">4.0</td><td class="n">99.3 %</td><td class="n">96.5 %</td></tr>
<tr><td>Pill, 3.0 cm</td><td class="n">69 %</td><td class="n">2.7</td><td class="n">99.3 %</td><td class="n">89.5 %</td></tr>
<tr><td>Pill, 2.0 cm</td><td class="n">68 %</td><td class="n">2.5</td><td class="n">98.6 %</td><td class="n">69.2 %</td></tr>
<tr><td>True shape of the shin shell</td><td class="n">82 %</td><td class="n">4.8</td><td class="n">99.3 %</td><td class="n">97.4 %</td></tr>
<tr><td>Shin collisions off</td><td class="n">0 %</td><td class="n">0</td><td class="n">98.5 %</td><td class="n">94.5 %</td></tr></table>
<p><b>Result:</b> the knocks are real. The pill is not thicker at the front than the shin shell; with the true shape the robots knock slightly more. A thinner pill would only hide the problem. The reward is the lever: the policy with the strong contact penalty knocks about ten times less than the one with the weak penalty, with every shape (0.3 to 0.8 against 8 to 10 knocks per climb).</p>
<p>Not checked: the shell in the model against a real G1 shin, and whether a policy retrained with the true shape behaves differently.</p>
""" + pick("What we got wrong", "Limits of this report")
page("method.html", "how results were judged", method)

print(len(html))


# ---------- papers v2: command interfaces ----------
e1 = chain("1. Planner sends a clamped velocity command", [("robot", ["map and goal", "planner: path|and obstacle|limits", "clamp to a box:|forward -0.3..0.8|turn +-0.8", "walking and|stair policy|(depth camera)", J], 3)])
e2 = chain("2. Velocity command computed from a goal by a fixed rule (ours today)", [("training|and robot", ["goal point|a few metres away", "rule: speed from|distance ahead, turn|from angle to goal", "walking and|stair policy", J], 2)])
e3 = chain("3. Goal position goes straight into the policy", [("training|and robot", ["goal relative to the robot|+ time left|+ LiDAR voxels", "one policy: chooses speed,|path and steps itself", J], 1)])
e4 = chain("4. Two learned levels", [("robot", ["goal", "high-level|policy, slow|(about 5 Hz)", "velocity or|position target", "low-level|walking policy,|frozen (50 Hz)", J], 1)])
e5 = chain("5. Language model on top", [("robot", ["instruction|+ camera", "vision-language|model,|about 1 Hz", "three fixed|commands: 0.5 m/s,|turn, stop", "walking policy", J], 1)])
e6 = chain("6. Heading target instead of a turn rate", [("training|and robot", ["waypoint or|wanted heading", "small controller:|turn = gain x|heading error", "walking policy", J], 2)])
e7 = chain("7. What the direction critic proposes for us", [("flat|ground", ["path planner|(reacts to people)", "reshape command:|clamp, snap slow|speeds to 0 or 0.4", "walking policy", J], 1), ("stairs", ["planner stops at|the foot of the|stair, aligned", "rule 2 with a goal|at the top", "stair policy", J], 1)])

papers2 = f"""<h1>Papers v2: how the walking policy gets its commands</h1>
<p class="sub">Second literature session of 11 December 2026. Question: should our stair policy keep a velocity command (forward speed and turn rate), or should that be replaced by a goal point or a waypoint?</p>
<div class="box"><b>Short answer</b><ul>
<li>Both designs are in use on a G1 with stairs: a clamped velocity command from a planner [4], and a goal position fed straight into one policy [2].</li>
<li>Velocity commands are the majority in the stair papers we opened. Our own rule, a velocity command computed from a goal point, is a published design [3].</li>
<li>The one direct comparison favours a goal position, but it is on a four-legged robot in simulation against a fixed 1 m/s command [1]. Two humanoid papers show that on stairs the interface changes success by under 2 points [3][5].</li>
<li>Our numbers do not show that the velocity command is the problem. They show that our policy saw only a narrow set of commands in training.</li></ul></div>

<h2>How this session was run</h2>
<div class="flow">
<div><b>Seven researchers</b>Command types in stair papers; goal-driven policies; planners above learned policies; learned navigation on top; training settings for robust command following; open code; safety.</div>
<div><b>Source critic</b>Opened the cited papers and code files again and checked about 40 claims. 30 held, 7 were corrected, 3 were dropped.</div>
<div><b>Direction critic</b>Challenged our plan to replace the velocity command.</div>
</div>
<p>Limits: the critic read pages through a summarising tool. The open-code survey and the safety survey were not checked by the critic. "Not found" below means not found in about six searches per researcher, not that it does not exist.</p>

<h2>The interfaces, as diagrams</h2>
<p>Simplified drawings. The box with the blue border is the part the paper trains or designs.</p>
{fig(e1, "Used in [4] on a G1 and in one public repository that runs a standard navigation stack over a learned policy [20]. The paper shows 15 stairs in a row and a 70 m route with two staircases, as single showcase runs without counts.")}
{fig(e2, "Used in [3] on a G1, in [6] on an H1, and in our task. In [3] a small share of robots is trained on pure turning, and the design cannot walk backwards or sideways.")}
{fig(e3, "Used in [1] on a four-legged robot and in [2] on a G1. The reward is paid for being at the goal near the end of the episode, with a penalty for standing still far from it. The authors of [2] argue that this lets the policy use the terrain; they do not test a velocity version.")}
{fig(e4, "Used in [7] and in a standard open navigation task [18]. In [7], giving the high level the time left and the wanted heading raised success from 81 to 98 % on one course.")}
{fig(e5, "Used in [8]. The language model is slow and sends only three fixed commands. Stairs are shown only as a picture; the walking policy was not trained on stairs.")}
{fig(e6, "Built into the common open training codes [14][15][16] and used with waypoints in [9]. The gain differs between codes: 0.5, 0.8 or 1.0.")}
{fig(e7, "A proposal, not a result. It keeps the planner's reaction to people on flat ground and uses the rule only where the 96 % was measured. It needs the test described below before anything is built.")}

<h2>Comparison of the interfaces</h2>
<table><tr><th>Interface</th><th>Good</th><th>Bad</th><th>Evidence on stairs</th></tr>
<tr><td>1. Clamped velocity from a planner</td><td>Works with a standard navigation stack. A safety layer can slow the robot near people.</td><td>The policy must follow every command in the box, also slow ones and stops.</td><td>G1 hardware, showcase runs only [4].</td></tr>
<tr><td>2. Velocity from a goal by a rule</td><td>Simple. Commands in use match the ones in training.</td><td>No backward or sideways walking. Needs a goal position on the robot.</td><td>G1 simulation: stairs 100 % against 99.7 % for random velocity commands; faster by about 1 s [3].</td></tr>
<tr><td>3. Goal position in the policy</td><td>The policy picks its own speed and path; can wait or detour.</td><td>Sparse reward, training can fail with another seed; forward only; sensitive to errors in the goal position; no speed handle for a safety layer.</td><td>Four-legged, simulation: 0.40 m steps against 0.22 m [1]. G1 simulation: 96 % up, 98 % down [2].</td></tr>
<tr><td>4. Two learned levels</td><td>The high level learns what the low level can do.</td><td>Two trainings. Hand-placed targets did much worse than learned ones in [7].</td><td>Four-legged parkour [7].</td></tr>
<tr><td>5. Language model on top</td><td>Follows spoken instructions.</td><td>Slow and coarse; cannot recover from drift.</td><td>None measured [8].</td></tr>
<tr><td>6. Heading target</td><td>Already in our training code. Removes drift at zero turn command.</td><td>Needs a heading estimate on the robot.</td><td>Not measured separately.</td></tr></table>

<h2>The numbers that compare interfaces</h2>
<table><tr><th>Paper</th><th>Robot</th><th>Compared</th><th>Result</th><th>Limit</th></tr>
<tr><td>Rudin 2022 [1]</td><td>four-legged, simulation</td><td>goal position against a constant 1 m/s command</td><td>steps 0.40 m against 0.22 m; gap 1.2 m against 0.15 m, at 95 % success</td><td>The velocity side is one fixed speed, not a planner. A variant with reward at every step was worse than velocity on stairs.</td></tr>
<tr><td>Hiking in the Wild [3]</td><td>G1, simulation</td><td>velocity from a goal rule against random velocity commands</td><td>stairs up 100 against 99.7 %, down 99.95 against 100 %; small box 99.1 against 90.7 %</td><td>Same interface, different way of making the commands.</td></tr>
<tr><td>GuideWalk [5]</td><td>humanoid</td><td>with and without navigation guidance</td><td>stairs up 96.8 against 96.2 %, down 98.5 against 96.4 %; obstacles 99.0 against 69.9 %</td><td>Hardware: 10 of 10 down, 7 of 10 up.</td></tr>
<tr><td>Gallant [2]</td><td>G1, simulation</td><td>no velocity version tested</td><td>96.2 % up, 97.9 % down</td><td>LiDAR delay of 100 to 200 ms named as the main failure on hardware.</td></tr>
<tr><td>Ours, run V</td><td>G1, simulation, strict check</td><td>rule from a goal against a plain constant command</td><td>up 17.9 cm: 96 % against 81 %; at 0.2 m/s 26 %</td><td>One seed. The plain command has no heading correction, so this is not a fair test of the interface. Fair test done on 12 Dec: holding the heading at 0.5 m/s gives 95 %.</td></tr></table>

<h2>How standard training codes make a policy follow any command</h2>
<table><tr><th>Code</th><th>New command every</th><th>Share of robots told to stand</th><th>Speed range forward</th><th>Turn range</th><th>Other</th></tr>
<tr><td>mjlab velocity task [16]</td><td>3 to 8 s</td><td>10 %</td><td>-1 to 1 m/s, widened later</td><td>+-0.5 rad/s</td><td>30 % of robots get a heading target</td></tr>
<tr><td>Unitree G1 29-joint task [17]</td><td>10 s</td><td>2 %</td><td>starts at +-0.1, grows to -0.5..1.0</td><td>+-0.2 rad/s</td><td>ranges grow with tracking success</td></tr>
<tr><td>legged_gym [14]</td><td>10 s</td><td>none</td><td>-1 to 1 m/s</td><td>+-1 rad/s</td><td>commands below 0.2 m/s are set to zero</td></tr>
<tr><td>Humanoid-Gym [19]</td><td>8 s</td><td>none</td><td>-0.3 to 0.6 m/s</td><td>+-0.3 rad/s</td><td>extra rewards for low speed and exact tracking</td></tr>
<tr><td>Ours until today</td><td>never, follows the goal</td><td>only at the goal</td><td>0.5 to 0.8 m/s, scaled by the rule</td><td>from the rule</td><td>no stop, no turn on the spot, no slow walking</td></tr></table>
<p>None of these codes limits commands on stairs. Two of them remove slow commands instead of asking the policy to creep.</p>

<h2>What the source critic corrected or threw out</h2>
<ul><li>"Goal position beats velocity on stairs" must carry its limits: four-legged robot, simulation, fixed 1 m/s baseline [1].</li>
<li>A claim that one paper says velocity commands "track poorly" [10] is not in that paper. Dropped.</li>
<li>"31 % success at 26 cm steps" in [11] is one of four robots; the others reach 43 to 99 %.</li>
<li>"The planner does not model stairs" in [4] is our reading; the paper only describes obstacle limits.</li>
<li>"10 of 17 stair papers use velocity commands" comes from a sample that was not systematic. Read it as "the majority".</li>
<li>Details from search results only, not used for decisions: stair modes of commercial robots, safety filters [12][13], and several speed figures.</li></ul>

<h2>What the direction critic said</h2>
<ul><li>Keep the velocity command. Widen what the policy accepts, and limit what the planner may send.</li>
<li>Do not remove the planner's controller in the whole hall: it is the part that reacts to people, and the velocity command is the handle for slowing down near them.</li>
<li>On stairs use a fixed step: align at the foot of the stair, then climb straight with the rule and a goal at the top.</li>
<li>For flat ground, train stop, turn on the spot and slow walking as a short extra training.</li>
<li>Useful and missing in the papers: a measured table of which commands a stair policy can take (speed, turn rate, approach angle, stopping on a step).</li>
<li>Still open on our side: going down, stopping on the stairs, and a goal that comes from localisation instead of the simulator.</li></ul>

<h2>What we do next</h2>
<p>A test on the frozen best policy, with no training: constant speed with a heading hold, a point that moves ahead of the robot, approaches at 15 and 30 degrees and 0.3 m to the side, speeds from 0.2 to 0.8 m/s, a 3-second stop on the third step, the same going down, and stop, turn and slow walking on flat ground. If heading hold alone reaches 90 %, the interface is fine and only a clamp is needed. <b>Result:</b> 95 % going up; going down stays below 90 % at every speed (best 88 to 89 %). The result goes on <a href="method.html">How results were judged</a>.</p>

<h2>Sources</h2>
<ol class="src">
<li>Rudin et al., Advanced Skills by Learning Locomotion and Local Navigation End-to-End, <a href="https://arxiv.org/abs/2209.12827">arxiv.org/abs/2209.12827</a>, 2022. Checked.</li>
<li>Gallant: Voxel Grid-based Humanoid Locomotion and Local-navigation, <a href="https://arxiv.org/abs/2511.14625">arxiv.org/abs/2511.14625</a>, 2025. Checked.</li>
<li>Hiking in the Wild, <a href="https://arxiv.org/abs/2601.07718">arxiv.org/abs/2601.07718</a>, 2026. Checked.</li>
<li>Terrain Consistent Reference-Guided RL for Humanoid Navigation Autonomy, <a href="https://arxiv.org/abs/2605.15517">arxiv.org/abs/2605.15517</a>, 2026. Checked.</li>
<li>GuideWalk, <a href="https://arxiv.org/abs/2606.10449">arxiv.org/abs/2606.10449</a>, 2026. Checked; robot type not confirmed.</li>
<li>Humanoid Parkour Learning, <a href="https://arxiv.org/abs/2406.10759">arxiv.org/abs/2406.10759</a>, 2024.</li>
<li>ANYmal Parkour, <a href="https://arxiv.org/abs/2306.14874">arxiv.org/abs/2306.14874</a>, 2023. Read as a summary.</li>
<li>NaVILA, <a href="https://arxiv.org/abs/2412.04453">arxiv.org/abs/2412.04453</a>, 2024. Checked.</li>
<li>Extreme Parkour with Legged Robots, <a href="https://arxiv.org/abs/2309.14341">arxiv.org/abs/2309.14341</a>, 2023.</li>
<li>Skill-Nav, <a href="https://arxiv.org/abs/2506.21853">arxiv.org/abs/2506.21853</a>, 2025. Abstract only.</li>
<li>Reinforcement Learning for Blind Stair Climbing with Legged and Wheeled-Legged Robots, <a href="https://arxiv.org/abs/2402.06143">arxiv.org/abs/2402.06143</a>, 2024. Checked.</li>
<li>Agile But Safe, <a href="https://arxiv.org/abs/2401.17583">arxiv.org/abs/2401.17583</a>, 2024. Search results only.</li>
<li>Layered perception-based safety filter for legged robots, <a href="https://arxiv.org/abs/2603.00338">arxiv.org/abs/2603.00338</a>, 2026. Abstract only.</li>
<li>legged_gym, <a href="https://github.com/leggedrobotics/legged_gym">github.com/leggedrobotics/legged_gym</a>, code. Checked.</li>
<li>extreme-parkour, <a href="https://github.com/chengxuxin/extreme-parkour">github.com/chengxuxin/extreme-parkour</a>, code. Not checked by the critic.</li>
<li>mjlab velocity task, <a href="https://github.com/mujocolab/mjlab">github.com/mujocolab/mjlab</a>, code, main branch of 11 December 2026. Checked.</li>
<li>unitree_rl_lab, G1 29-joint velocity task, <a href="https://github.com/unitreerobotics/unitree_rl_lab">github.com/unitreerobotics/unitree_rl_lab</a>, code. Checked.</li>
<li>Isaac Lab, navigation task and command classes, <a href="https://github.com/isaac-sim/IsaacLab">github.com/isaac-sim/IsaacLab</a>, code. Command class checked; navigation task not checked by the critic.</li>
<li>Humanoid-Gym, <a href="https://github.com/roboterax/humanoid-gym">github.com/roboterax/humanoid-gym</a>, code. Checked.</li>
<li>rl_hnav, navigation stack over a learned G1 policy, <a href="https://github.com/uleroboticsgroup/rl_hnav">github.com/uleroboticsgroup/rl_hnav</a>, code, README only. Not checked by the critic.</li>
<li>Zhang et al., Learning Agile Locomotion on Risky Terrains, <a href="https://arxiv.org/abs/2311.10484">arxiv.org/abs/2311.10484</a>, 2023.</li>
<li>BeamDojo, <a href="https://arxiv.org/abs/2502.10363">arxiv.org/abs/2502.10363</a>, 2025.</li>
<li>FastStair, <a href="https://arxiv.org/abs/2601.10365">arxiv.org/abs/2601.10365</a>, 2026.</li>
<li>Explicit Stair Geometry Conditioning, <a href="https://arxiv.org/abs/2605.09944">arxiv.org/abs/2605.09944</a>, 2026. Abstract only.</li>
</ol>"""
page("papers2.html", "papers v2, commands", papers2)


# ---------- papers v3: fresh look from nine directions ----------
f1 = chain("How the team worked", [("23 agents", ["nine directions,|blind to each other", "one critic per|proposal, told|to refute it", "three judges:|result, examiner,|owner", "one lead|writes the plan", "gap check"], 0)])
f2 = chain("What the best policy reads, and what the real robot can give today", [("policy V|reads", ["perfect height grid|1.6 x 1.0 m, also|under the feet", "own body speed|(forward, sideways)", "joint angles,|tilt, command", "policy V"], 3), ("real robot|has", ["LiDAR in the head,|blind near the feet", "depth camera in the|head, stream not|yet available to us", "joint angles,|tilt sensor", "no height grid,|no body speed"], 3)])
f3 = chain("How real-robot stair papers feed the policy", [("map route|[2][3][4]", ["LiDAR or depth|camera + odometry", "height grid with|memory of the|blind area", "trained with offset,|noise, rotation,|repeated old maps", "policy"], 2), ("camera route|[1]", ["depth camera|in the head", "small depth image,|last 8 frames", "trained with delay,|noise, holes, blur", "policy"], 2), ("blind route|[5]", ["no terrain|sensing", "joint history only", "feels the step|with the foot", "policy"], 1)])
f4 = chain("The known-stair idea (ours, under test)", [("robot", ["camera or 3D map|matcher finds where|the stair is", "measured stair model|placed at that|position", "height grid read|from the model", "policy V"], 1)])
f5 = chain("Specialists first, then one policy (later)", [("training", ["expert: up", "expert: down", "expert: flat|and slow", "one student policy|copies all three"], 3)])

papers3 = f"""<h1>Papers v3: a fresh look from nine directions</h1>
<p class="sub">11 December 2026. Almost all work so far went into one line: train a policy from zero. The worry was that we only look in one direction. So a team started again from the beginning.</p>
<div class="box"><b>Short answer</b><ul>
<li>The current line is right at its core. No other direction has a measured result that beats the best policy (run V, 96 % on 17.9 cm steps going up).</li>
<li>The 96 % is thinner than it looks: one training seed, one physics engine, short closed steps, and it needs the goal-rule command. <b>Update 12 Dec:</b> three seeds now give 96 to 99 % up but only 66 to 85 % down, and holding the heading works as well as the goal rule.</li>
<li>The blind spot was not the training method. We tuned the policy and never asked where its inputs come from on the real robot. The policy reads a perfect height grid and its own body speed. The robot has neither today.</li>
<li>The real hall stair was never tested: 17 steps with open risers. Training saw about 1 m of rise with closed steps. <b>Update 12 Dec:</b> tested in simulation, V fails it (0 % up, 4 % down); on the two-step stage stair 66 % up and 40 % down. A run trained on narrow, open and long stairs reaches 81 % up on the long stair. See the <a href="log.html">log of 11-12 Dec</a>.</li></ul></div>

<h2>How the team worked</h2>
{fig(f1, "Each direction wrote a proposal with a first experiment and a number that means stop or continue. Each proposal then went to a critic whose job was to refute it. Agents could read our results and the literature, but could not start anything.")}

<h2>The nine directions and the verdict</h2>
<table><tr><th>Direction</th><th>Verdict</th><th>Why</th><th>First test</th></tr>
<tr><td>Attack on our own evidence</td><td><b>do now</b></td><td>New training seeds and the long stair decide whether 96 % holds.</td><td>Two new seeds of V: both at least 85 %. Long stair up at least 80 %. <b>Result:</b> up 98 and 99 %, down 66 and 74 %; long stair 0 % up as built, 92 % on a wide copy.</td></tr>
<tr><td>Sensing and transfer to the robot</td><td><b>do now</b></td><td>Gives the first number on how V copes with an imperfect height grid.</td><td>Pass rate against grid offset, lag, rotation, missing cells, no grid.</td></tr>
<tr><td>From-zero training, redesigned</td><td>combine</td><td>Keep V. Add one switch: end the episode when the upper body leans too far.</td><td>At least 5 points better going down, at most 3 worse going up.</td></tr>
<tr><td>The whole system</td><td>combine</td><td>A pass rate for the full trip (approach, climb, stop on top) is the number the goal needs.</td><td>Trip pass rate at least 85 %.</td></tr>
<tr><td>Questioning the goal</td><td>do now, text only</td><td>Stair numbers measured with the old check are wrong and must not be quoted.</td><td>None.</td></tr>
<tr><td>Specialists, then one policy</td><td>later</td><td>Its test cannot yet separate the effect from simply more practice going down.</td><td>After the posture runs.</td></tr>
<tr><td>Adapting the pretrained controller</td><td>later</td><td>It climbs 0 % at 17.9 cm and stays the flat-ground walker.</td><td>Climbed at least 30 %; stop below 10 %.</td></tr>
<tr><td>Human motion as a guide</td><td>drop for now</td><td>We have no stair clips. A style learned on flat walking would fight the posture stairs need.</td><td>Only with stair clips.</td></tr>
<tr><td>No training at all</td><td>drop</td><td>A foreign checkpoint gives a result we cannot explain. The robot's own climbing mode is reported to stumble [16].</td><td>None.</td></tr></table>
<p>The pass numbers are the team's own choice, set before the tests ran.</p>

<h2>The blind spot: inputs</h2>
{fig(f2, "Top row: what run V gets in simulation. Bottom row: what exists on the robot today. The gap is the height grid and the body speed.")}
{fig(f3, "Three ways published work closes this gap. All of them train with the errors the real sensor makes.")}
<table><tr><th>Paper</th><th>Robot and sensor</th><th>What the policy sees</th><th>Errors used in training</th><th>Real stairs</th></tr>
<tr><td>Hiking in the Wild [1]</td><td>G1, head depth camera</td><td>32 x 18 depth image, 8 frames</td><td>one frame delay, noise, holes, blur</td><td>10 of 10 up, 10 of 10 down; step height not stated</td></tr>
<tr><td>BeamDojo [2]</td><td>G1, head LiDAR</td><td>height grid</td><td>offset 3 cm, noise 3 cm per cell, rotation, old grid repeated 20 % of the time</td><td>15 cm steps: 8 of 10. Without these errors, stepping stones fell from 4 of 5 to 1 of 5</td></tr>
<tr><td>Omnidirectional stairs [3]</td><td>G1, head LiDAR + odometry</td><td>grid 1.4 x 1.0 m, 5 frames, memory under the body</td><td>rays dropped on step faces</td><td>15 cm steps, no counts</td></tr>
<tr><td>PIM [4]</td><td>H1, LiDAR + height mapping</td><td>height grid</td><td>not read</td><td>15 cm steps, "over 90 %", no counts</td></tr>
<tr><td>Blind G1 [5]</td><td>G1, no terrain sensing</td><td>joint history</td><td>none needed</td><td>three 18 cm steps: 3 of 5 up, 2 of 5 down</td></tr>
<tr><td>Ours, run V</td><td>G1, simulation only</td><td>perfect grid 1.6 x 1.0 m, also under the feet</td><td>2 cm noise only; no delay, no offset, no memory</td><td>none</td></tr></table>
{fig(f4, "A fourth route that fits our case. The stairs in our hall are measured to about 1 cm, so the sensors only have to find where the stair is, not its shape. In simulation this equals the true height grid, shifted and turned by a small fixed error. Result: V tolerates about 2 cm and 2 degrees on a short stair, about 1 cm and 1 degree on the long flight; error along the walking direction does the harm.")}

<h2>What the directions found in the literature</h2>
<table><tr><th>Direction</th><th>Finding</th><th>Meaning for us</th></tr>
<tr><td>Human motion</td><td>On a G1, removing the motion prior gave 0 % going up [1]; but that prior contained stair clips. On another robot a plain motion prior was worse than plain training going down (82.6 against 85.6 %) [6].</td><td>A prior helps only with stair motion in it. Public sets with stairs carry non-commercial licences [14][15].</td></tr>
<tr><td>Pretrained controller</td><td>A small add-on network on a frozen controller raised success from 58 to 92 % in simulation and 117 of 120 on a G1 [7]; step heights are not given. Another reports stairs only up to 15 cm [8].</td><td>Published wins are on lower steps than ours, or the step height is not given.</td></tr>
<tr><td>Training recipe</td><td>Ending the episode on knee or body contact is a published method [10]. Keeping style limits active everywhere cut real success to 34 % there.</td><td>Run V's rule is a simple form of it. Add limits one at a time.</td></tr>
<tr><td>Whole system</td><td>Switching between expert policies caused shaking; one merged network fixed it [11]. Hard switching on a G1 is unstable unless switching is practised in training [12].</td><td>The handover between our flat walker and the stair policy is an open risk.</td></tr>
<tr><td>Outsider</td><td>Separate experts for up, down and other terrain, then copied into one policy, on a G1 [13]. No comparison against one policy trained on everything.</td><td>Worth a test later, with a fair control.</td></tr>
<tr><td>Questioning the goal</td><td>Published success rules differ, and none checks facing, posture or shin contact.</td><td>Our strict check is a result in itself.</td></tr></table>
{fig(f5, "The outsider's proposal. Kept for later.")}

<h2>What the critics corrected</h2>
<ul><li>The lead's plan justified a two-stage training with a hardware result that mixed up two papers ([2] and [5]). That step is on hold until the papers are read again.</li>
<li>The "seeds 2 and 3" in our strict check re-tested the same trained policy with other random starts. They are not new training seeds.</li>
<li>The strict check may look circular: V was trained to end at shin contact, and the check rewards exactly that. The 50 N and 20 degree limits are our choice, not robot limits.</li>
<li>Missing from every proposal: motor delay (zero in our simulator), shin friction (none), a second physics engine, a written plan for a first tethered test on the two-step stair, and whether the head camera sees the next step going down. <b>Measured since:</b> 20 ms motor delay gives 49 % up and 47 % down; without the body speed input every robot falls; a blind strip in front of the feet gives 0 % going up. The simulator does model shin friction; that point was wrong.</li></ul>

<h2>What runs now</h2>
<table><tr><th>Where</th><th>What</th></tr>
<tr><td>Own server</td><td>One ordered queue: V with training seeds 2 and 3, V with steps up to 24 cm, then three runs that each change one thing against V (pelvis-tilt penalty, planner-style commands, straighter stance).</td></tr>
<tr><td>Kaggle, two GPUs</td><td>V with training seeds 4 and 5, beside the long run already there.</td></tr>
<tr><td>Colab</td><td>A second runtime with V seed 6, tall steps seed 2 and a run twice as long. Two runtimes at once is the limit we found; a third was refused.</td></tr>
<tr><td>Evaluation only</td><td>Stress test of V: height-grid errors, the known-stair grid with position error, no body speed, motor delay, weaker motors, shin friction, the measured two-step stair (22 cm) and the measured long stair (17 steps, open risers).</td></tr></table>
<p>Runs that changed several things at once were taken out of the queue. Results go on <a href="method.html">How results were judged</a>.</p>

<h2>Sources</h2>
<p>As cited by the nine directions. "Opened" means the direction or its critic read the page; the rest is from abstracts or search results.</p>
<ol class="src">
<li>Hiking in the Wild, <a href="https://arxiv.org/abs/2601.07718">arxiv.org/abs/2601.07718</a>, 2026. Opened.</li>
<li>BeamDojo, <a href="https://arxiv.org/abs/2502.10363">arxiv.org/abs/2502.10363</a>, 2025. Opened.</li>
<li>Omnidirectional humanoid stair climbing, <a href="https://arxiv.org/abs/2603.07928">arxiv.org/abs/2603.07928</a>, 2026. Opened.</li>
<li>PIM, perceptive internal model, <a href="https://arxiv.org/abs/2411.14386">arxiv.org/abs/2411.14386</a>, 2024. Opened.</li>
<li>Blind stair climbing on a G1, <a href="https://arxiv.org/abs/2510.14947">arxiv.org/abs/2510.14947</a>, 2025. Opened.</li>
<li>T-GMP, <a href="https://arxiv.org/abs/2606.06944">arxiv.org/abs/2606.06944</a>, 2026. Opened.</li>
<li>Perceptive add-on for a frozen whole-body controller, <a href="https://arxiv.org/abs/2611.35752">arxiv.org/abs/2611.35752</a>, 2026. Read as a summary.</li>
<li>Perceptive behaviour foundation model, <a href="https://arxiv.org/abs/2606.08059">arxiv.org/abs/2606.08059</a>, 2026. Read as a summary.</li>
<li>ResMimic, <a href="https://arxiv.org/abs/2510.05070">arxiv.org/abs/2510.05070</a>, 2025. Not opened.</li>
<li>CaT, constraints as terminations, <a href="https://arxiv.org/abs/2403.18765">arxiv.org/abs/2403.18765</a>, 2024. Opened.</li>
<li>FastStair, <a href="https://arxiv.org/abs/2601.10365">arxiv.org/abs/2601.10365</a>, 2026. Opened.</li>
<li>Policy switching on a G1, <a href="https://arxiv.org/abs/2604.21355">arxiv.org/abs/2604.21355</a>, 2026. Abstract.</li>
<li>RPL, experts distilled into one depth policy, <a href="https://arxiv.org/abs/2602.03002">arxiv.org/abs/2602.03002</a>, 2026. Opened.</li>
<li>LAFAN1 motion data and licence, <a href="https://github.com/ubisoft/ubisoft-laforge-animation-dataset">github.com/ubisoft/ubisoft-laforge-animation-dataset</a>. Opened.</li>
<li>AMASS licence, <a href="https://amass.is.tue.mpg.de/license.html">amass.is.tue.mpg.de/license.html</a>. Opened.</li>
<li>Forum post on the G1 climbing mode, <a href="https://forum.mybotshop.de/t/unitree-g1-edu-climbing-mode/1602">forum.mybotshop.de</a>. One post, no replies.</li>
<li>VideoMimic, <a href="https://github.com/hongsukchoi/VideoMimic">github.com/hongsukchoi/VideoMimic</a>, code. Opened.</li>
<li>Symmetry in training: augmentation against a mirror loss, <a href="https://arxiv.org/abs/2403.04359">arxiv.org/abs/2403.04359</a>, 2024. Not opened.</li>
</ol>"""
page("papers3.html", "papers v3, fresh look", papers3)


# ---------- log 11-12 Dec: thought process and results ----------
P = lambda xs: [100 * x for x in xs]
g1 = bars("Recipe V with three training seeds: strict pass rate", ["up 17.9 cm", "up 22 cm", "down 17.9 cm", "down 22 cm", "flat, 0.5 m/s"],
          [P([.96, .81, .85, .56, 1.0]), P([.98, .94, .66, .36, 0.0]), P([.99, .97, .74, .47, .99])], ["seed 1", "seed 2", "seed 3"], 100, unit=" %", fmt="{:.0f}")
g2 = bars("Models of the two real stairs: recipe V against the run trained on such shapes", ["stage up", "stage down", "stage up,|open risers", "gallery up", "gallery up,|open risers", "gallery down"],
          [P([.66, .40, .37, .00, .00, .04]), P([.91, .62, .89, .81, .36, .30])], ["V (wide closed stairs only)", "X2 (narrow, open, long stairs added)"], 100, unit=" %", fmt="{:.0f}")
g3 = bars("The four runs with the new task file: strict pass rate", ["up 17.9 cm", "up 22 cm", "down 17.9 cm", "flat, 0.5 m/s"],
          [P([1.0, 1.0, .73, 1.0]), P([.84, .29, .75, .42]), P([.06, .00, .43, .00])],
          ["X2 real stair shapes", "X1 robot sensing", "X3 everything at once"], 100, unit=" %", fmt="{:.0f}")
h1 = chain("The order of the questions", [
    ("11 Dec", ["1. Is the command|the problem?", "2. Does it survive|real conditions?", "3. Does it repeat|with a new seed?", "4. Are we looking|in one direction?"], None),
    ("12 Dec", ["5. Build the missing|options (task v5)", "6. Train four runs|over night", "7. Large review|of everything", "8. Next recipe"], None)])
log = f"""<h1>Log 11-12 December: thinking and results</h1>
<p class="lead">On 11 December one run, called V, climbed 17.9 cm stairs upright in 96 % of the tests. This page follows what we asked next, in order, and what came out. All of it is simulation. Pass rates use the strict check (reached the top, never fell, facing forward, upright, no shin, knee or arm knock above 50 N), 512 robots per test.</p>
{fig(h1, "Each answer decided the next question.")}

<h2>Short result</h2>
<ul>
<li>Going up is solved in the ideal simulator and repeats over three training seeds (96 to 99 %).</li>
<li>Going down is not: 66 to 85 % on 17.9 cm, and most failures are the torso leaning more than 20 degrees.</li>
<li>Run V fails on models of our two real stairs. A run trained on narrow, open and long stairs (X2) lifts the long stair from 0 to 81 % going up.</li>
<li>Run V cannot work on the robot yet: it needs the body speed, a perfect height grid and motors without delay.</li>
<li>Adding all robot-like errors in one run failed (6 % up). They have to be added one at a time.</li>
<li>A review found four faults in our own reward code. They are not fixed yet.</li>
</ul>

<h2>1. Is the command the problem?</h2>
<p><b>Thought.</b> V was trained with a goal point. A path planner sends forward speed and turn rate. If V only works with its own goal rule, it is useless behind a planner.</p>
<p><b>Test.</b> 17.9 cm stairs, many ways to produce the command.</p>
<table><tr><th>Command</th><th>Up</th><th>Down</th></tr>
<tr><td>Goal rule from training</td><td>95 %</td><td>82 to 87 %</td></tr>
<tr><td>Hold the heading, 0.5 m/s</td><td>95 %</td><td>88 %</td></tr>
<tr><td>Forward only, no turn correction</td><td colspan="2">75 to 82 %</td></tr>
<tr><td>Point on the path 1.5 or 2.5 m ahead</td><td>96 %</td><td>not tested</td></tr>
<tr><td>Slow, 0.2 m/s</td><td>71 %</td><td>77 %</td></tr>
<tr><td>Zero command on the third step</td><td colspan="2">does not stop; walks on about 1 m, 23 % fall within 6 s</td></tr>
<tr><td>Turn on the spot</td><td colspan="2">fails</td></tr></table>
<p><b>Conclusion.</b> The command type is not the problem. A planner that holds the heading at 0.4 to 0.6 m/s is as good as the goal rule. Three things are missing: stopping on a step, slow walking, turning on the spot. The planner must line the robot up before the stair and send zero only on the landing.</p>

<h2>2. Does it survive real conditions?</h2>
<p><b>Thought.</b> 96 % was measured on the stairs it was trained on, with perfect sensing. We changed one thing at a time, 231 tests.</p>
<table><tr><th>Change</th><th>Up</th><th>Down</th></tr>
<tr><td>Reference, nothing changed</td><td>95 %</td><td>86 %</td></tr>
<tr><td>Motor command 20 ms late</td><td>49 %</td><td>47 %</td></tr>
<tr><td>Motor command 40 ms late</td><td>0 %</td><td>1 %</td></tr>
<tr><td>Height grid 100 ms old</td><td>41 %</td><td>57 %</td></tr>
<tr><td>No view of the 30 cm in front of the feet</td><td>0 %</td><td>57 %</td></tr>
<tr><td>Body speed input set to zero</td><td colspan="2">all fall</td></tr>
<tr><td>30 % of grid cells missing</td><td>32 %</td><td>35 %</td></tr>
<tr><td>Grid noise up to 4 cm, friction 0.4 to 0.6</td><td colspan="2">tolerated</td></tr>
<tr><td>Known stair shape placed with 2 cm and 2 degree error</td><td colspan="2">tolerated</td></tr>
<tr><td>Model of the two-step stage stair (2 x 22 cm, 90 cm wide)</td><td>66 %</td><td>40 %</td></tr>
<tr><td>Model of the long stair (17 steps, 1.2 m wide)</td><td>0 %</td><td>4 %</td></tr>
<tr><td>Long stair made wide</td><td>92 %</td><td>48 %</td></tr></table>
<p><b>Conclusion.</b> The failures have separate causes: narrow width, open risers, delay, an old or blind grid, and the body speed input, which the robot does not have. Position error of a known stair shape is the least of them. That supports using the measured stair shape as the map and letting the sensors only find where the stair is.</p>

<h2>3. Does it repeat with a new seed?</h2>
<p><b>Thought.</b> One good run can be luck. We trained the same recipe again with other random seeds.</p>
<p><b>First answer, and it was wrong.</b> Seed 2 seemed to climb only 50 %. That number came from the old check, which measures how far the pelvis rises. Seed 2 walks about 6 cm lower, so the old check missed real climbs. With the strict check, seed 2 is as good as seed 1 going up.</p>
{fig(g1, "Three training seeds of the same recipe. Up repeats. Down varies by 19 points. Seed 2 drifts to one side when told to walk straight, so it fails the flat test.")}
<p><b>Conclusion.</b> Up is repeatable. Down is the weak part. In the down tests most failures are "not upright": 126 to 151 of 512 robots lean more than 20 degrees while almost none fall. The drift of seed 2 exists because training with a goal point never punishes turning slowly. A recipe has to be judged by its worst seed.</p>

<h2>4. Are we looking in one direction only?</h2>
<p><b>Thought.</b> All runs so far were variants of one idea. Nine teams started from zero, each in another direction; the details are on <a href="papers3.html">Papers v3</a>.</p>
<table><tr><th>Direction</th><th>Verdict</th></tr>
<tr><td>Check the evidence again</td><td>do now</td></tr>
<tr><td>Sensing and transfer to the robot</td><td>do now</td></tr>
<tr><td>Whole system with the planner</td><td>combine: measure a whole trip, not one stair</td></tr>
<tr><td>Restart the recipe from zero</td><td>combine: one new switch, a torso-lean limit</td></tr>
<tr><td>Separate experts, then one merged policy</td><td>later</td></tr>
<tr><td>Fine-tune the pretrained controller</td><td>later</td></tr>
<tr><td>Human motion as a style teacher</td><td>drop for now</td></tr>
<tr><td>Solutions without training</td><td>drop</td></tr></table>
<p><b>Conclusion.</b> The blind spot was the input side: every run got a perfect height grid and the true body speed. That decided step 5.</p>

<h2>5. The missing options (task file v5)</h2>
<p>New switches, all off by default: no body speed for the policy, a short memory of past steps, random motor delay, a height grid that is late, shifted, has holes or a blind strip (the critic in training keeps the clean one), and new stairs: narrow with a drop or side beams, nosing, open risers, a two-step stage, and flights of up to 17 steps.</p>
<p>Checks before training: with no switch set it equals the old file; V gives the same strict results through it; 360 generated stairs match their intended shape. All switches together cost about 40 % more time per step.</p>

<h2>6. Four runs over night</h2>
{fig(g3, "X2 adds only the real stair shapes. X1 adds only robot sensing (no body speed, memory of 5 steps, 0 to 20 ms motor delay). X3 adds everything at once; its second seed (X4) gives 6, 0, 59 and 0 %. For comparison, V: 96, 81, 85 and 100 %.")}
{fig(g2, "The run trained on narrow, open and long stairs against V, on our models of the two real stairs.")}
<table><tr><th>Run</th><th>What it shows</th></tr>
<tr><td>X2, real stair shapes</td><td>Best run so far going up: 100 % on 17.9 and 22 cm, 91 % on the stage stair, 81 % on the long stair. With 20 ms motor delay still 80 % up (V: 49 %). Down did not improve (73 %). Slow walking on flat ground got worse (58 %). The blind strip in front of the feet still gives 0 %.</td></tr>
<tr><td>X1, robot sensing</td><td>Walks stairs without the body speed input: 84 % up and 75 % down on 17.9 cm. With 20 ms motor delay it keeps 67 % up (V: 49 %). But only 29 % on 22 cm, 28 % on the stage stair, 0 % on the long stair, and on flat ground it leans too far (42 %).</td></tr>
<tr><td>X3 and X4, everything</td><td>Failed: 6 % up in both seeds, and they do not walk straight on flat ground. Too many changes at once; we cannot tell which one broke it.</td></tr>
<tr><td>Steps of 10 to 24 cm only</td><td>0 % up, a third fall. Without the low steps the climb is never learned.</td></tr>
<tr><td>12 000 training steps instead of 3 000</td><td>Worse going up the longer it ran. Old check only.</td></tr>
<tr><td>V plus a penalty on pelvis tilt</td><td>Up as good as V (98 % on 17.9 cm, 86 % on 22 cm). Down much worse: 27 % on 17.9 cm, 0 % on 22 cm. Almost all reach the bottom without falling, but 372 of 512 fail the upright rule. The old check had rated this change as good in both directions.</td></tr></table>
<p>Smaller runs on rented notebooks stopped early when the machines disconnected; nothing can be concluded from them.</p>

<h2>7. Large review</h2>
<p>60 agents: 12 literature topics each with a source check, 6 audits of our own code and numbers each with a verifier, 5 designs for the robot side each with a critic, 4 fact sheets, 5 training designs.</p>
<table><tr><th>Finding</th><th>Meaning</th></tr>
<tr><td>The fall penalty is really 4, not 200, because it is multiplied by the step time.</td><td>Falling is far cheaper in training than intended.</td></tr>
<tr><td>The speed reward also punishes vertical speed.</td><td>A climbing robot must move up.</td></tr>
<tr><td>The turn term has almost no effect.</td><td>Fits the sideways drift of seed 2.</td></tr>
<tr><td>The knee rule ends an episode on any touch; the check allows 50 N. It caused about a quarter of all episode ends late in training.</td><td>Training is stricter than the test in one place and much softer in another.</td></tr>
<tr><td>Our "1 cm nosing" model was a plate with an undercut, and the real overhang was never measured.</td><td>The result "nosing: 4 to 6 %" may be a model error.</td></tr>
<tr><td>Filling the grid beside the stair lifts the stage stair from 66 to 86 % and the long stair from 0 to 52 %.</td><td>The sides of the map matter more than position accuracy.</td></tr>
<tr><td>The check has weak points: robots that never start count as "not facing forward"; plain-speed tests start at a random heading; the 20 degree limit decides most down failures (85 to 93 % with 25 degrees).</td><td>Some pass rates are a few points too low or depend on our own threshold.</td></tr>
<tr><td>Open G1 training setups leave the body speed out and use a memory of 5 steps.</td><td>The same choice as run X1.</td></tr></table>
<p>These findings come from the audit agents and were confirmed by a second agent each. We have not yet re-checked the code lines by hand.</p>

<h2>Where we were wrong</h2>
<ul>
<li>"Seed 2 climbs only 50 %": an error of the old check. The strict check gives 98 %.</li>
<li>"Seeds 2 and 3" in the first strict table were evaluation seeds of one policy, not new trainings.</li>
<li>An agent claimed the shin has no friction in the simulator. It has.</li>
<li>A summary mixed up two papers (a blind G1 stair policy and a LiDAR foothold policy). The claim built on it was removed.</li>
<li>The first strict check of the four night runs lost its output through a script error and had to be repeated.</li>
<li>Runs that changed several things at once taught us nothing, twice. One change per run from now on.</li>
<li>The pelvis-tilt penalty looked like the fix for going down in the old check. The strict check shows the opposite.</li>
</ul>

<h2>8. What comes next</h2>
<ol>
<li>Fix the four reward faults and repeat V and X2 with three seeds.</li>
<li>Take X2 as the new base and add one robot-like error per run: no body speed first, then motor delay, then the grid errors.</li>
<li>Work on going down: find out which part of the upright rule fails (torso lean or low pelvis) and why. The pelvis-tilt penalty is not the answer.</li>
<li>Add stop, slow walking and heading hold to the training commands.</li>
<li>Measure on the real stairs: both nosings from the side, the stage width and position. Measure the real delay between command and joint.</li>
<li>Run the policy in a second physics engine.</li>
</ol>

<h2>Not known yet</h2>
<ul>
<li>The real motor delay, the real nosing shapes, and how wrong a height map of a real stair is.</li>
<li>Why down varies between seeds.</li>
<li>Whether two more seeds trained on a rented machine are good; they were only judged by the old check.</li>
<li>Nothing here was run on the robot. The long stair stays off-limits on hardware; a first test would be the two-step stair, tethered.</li>
</ul>"""
page("log.html", "log 11-12 Dec", log)


# ---------- techniques: how and why (plain English, math, graphics) ----------
def _svg(w, h, title, body):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>'
            '<defs><marker id="tm" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>'
            + body + '</svg>')

def _box(x, y, w, h, lines, cls="bx", head=None, tc="t1", lh=18):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" class="{cls}"/>']
    n = len(lines) + (1 if head else 0)
    yy = y + h / 2 - lh * (n - 1) / 2 + 5
    if head:
        o.append(f'<text x="{x+w/2}" y="{yy:.1f}" class="th" text-anchor="middle">{head}</text>'); yy += lh
    for t in lines:
        o.append(f'<text x="{x+w/2}" y="{yy:.1f}" class="{tc}" text-anchor="middle">{t}</text>'); yy += lh
    return "".join(o)

def t_overview():
    b = []
    # observations
    b.append('<rect x="14" y="44" width="262" height="232" rx="7" class="bx"/><text x="28" y="68" class="th">What the policy sees</text>')
    for i, (t, c) in enumerate([("joint angles and joint speeds", "t1"), ("its own last action", "t1"), ("direction of gravity (tilt)", "t1"),
                                ("turning speed of the body", "t1"), ("height grid of the ground", "t1"), ("command: forward speed + turn", "t1")]):
        b.append(f'<circle cx="34" cy="{88+22*i}" r="3.5" class="fa"/><text x="46" y="{93+22*i}" class="{c}">{t}</text>')
    b.append('<circle cx="34" cy="224" r="4.5" class="fb"/><text x="46" y="229" class="t1">speed of the body</text>')
    b.append('<text x="46" y="247" class="t2">exact in the simulator,</text><text x="46" y="263" class="t2">not available on the real robot</text>')
    b.append(_box(336, 44, 250, 70, ["small neural network"], "bxa", "Policy (actor)"))
    b.append(_box(336, 150, 250, 56, ["one target angle per joint, every 20 ms"], "bx", "29 joint targets", tc="t2"))
    b.append(_box(336, 242, 250, 70, ["2048 robots at once,", "physics in 5 ms steps"], "bx", "Simulator", tc="t2"))
    b.append('<line x1="276" y1="79" x2="330" y2="79" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="461" y1="114" x2="461" y2="144" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="461" y1="206" x2="461" y2="236" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M336,296 H145 V282" class="ar" marker-end="url(#tm)"/><text x="240" y="314" class="t2" text-anchor="middle">new sensor values</text>')
    b.append(_box(14, 372, 262, 78, ["one number per step:", "progress, tracking, penalties"], "bxc", "Reward", tc="t2"))
    b.append(_box(336, 372, 250, 78, ["training only; sees exact values;", "guesses the reward still to come"], "bxb", "Critic", tc="t2"))
    b.append('<path d="M400,312 V342 H145 V366" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="520" y1="312" x2="520" y2="366" class="ar" marker-end="url(#tm)"/>')
    b.append(_box(14, 486, 572, 54, ["after each round: make actions more likely that paid more than the critic expected"], "bx", "PPO update", tc="t2"))
    b.append('<line x1="145" y1="450" x2="145" y2="480" class="ar" marker-end="url(#tm)"/><line x1="461" y1="450" x2="461" y2="480" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M586,513 H604 V79 H592" class="da" marker-end="url(#tm)"/>')
    b.append('<text x="14" y="26" class="th">The training loop</text>')
    return _svg(616, 552, "The training loop: observations, policy, joint targets, simulator, reward, critic, PPO update", "".join(b))

def t_curriculum():
    b = ['<text x="14" y="24" class="th">Stair levels: each robot moves up or down after every episode</text>']
    base, x0, cw = 250, 30, 54
    for k in range(10):
        hgt = 14 + 16 * k
        cls = "bxa" if k == 4 else "bx"
        b.append(f'<rect x="{x0+cw*k}" y="{base-hgt}" width="{cw-8}" height="{hgt}" rx="3" class="{cls}"/>')
        b.append(f'<text x="{x0+cw*k+(cw-8)/2}" y="{base+18}" class="t2" text-anchor="middle">{k}</text>')
    b.append(f'<text x="{x0}" y="{base+40}" class="t2">level 0: lowest steps</text><text x="{x0+cw*10-8}" y="{base+40}" class="t2" text-anchor="end">level 9: highest steps</text>')
    cx = x0 + cw * 4 + (cw - 8) / 2; ty = base - 14 - 64 - 16
    b.append(f'<circle cx="{cx}" cy="{ty}" r="9" class="fa"/><text x="{cx}" y="{ty-16}" class="t1" text-anchor="middle">robot</text>')
    b.append(f'<path d="M{cx+12},{ty-4} Q{cx+34},{ty-34} {cx+cw-4},{ty-22}" class="sc" marker-end="url(#tm)"/>')
    b.append(f'<path d="M{cx-12},{ty+2} Q{cx-34},{ty-4} {cx-cw+2},{ty+12}" class="sb2" marker-end="url(#tm)"/>')
    b.append(f'<text x="{cx+20}" y="60" class="t1">up: it ended standing</text><text x="{cx+20}" y="78" class="t1">within 0.4 m of the goal</text>')
    b.append(f'<text x="{cx-20}" y="60" class="t1" text-anchor="end">down: it covered less</text><text x="{cx-20}" y="78" class="t1" text-anchor="end">than half the way</text>')
    b.append(f'<text x="14" y="{base+68}" class="t2">In between (more than half the way, but not arrived): the robot stays on its level.</text>')
    return _svg(600, base + 80, "Terrain curriculum: promote on arrival, demote when less than half the way was covered", "".join(b))

def t_strict():
    g, top = 340, 172
    b = ['<text x="14" y="24" class="th">What the strict check looks at (side view)</text>']
    d = f"M14,{g} H170"
    for k in range(6):
        d += f" V{g-28*(k+1)} H{170+40*(k+1)}"
    d += " H590"
    b.append(f'<path d="{d}" class="ln"/>')
    # start robot
    b.append(f'<line x1="90" y1="{g}" x2="90" y2="{g-60}" class="lnm"/><line x1="90" y1="{g-60}" x2="90" y2="{g-110}" class="lnm"/><circle cx="90" cy="{g-120}" r="9" class="lnm"/><circle cx="90" cy="{g-60}" r="4" class="fa"/>')
    b.append(f'<text x="90" y="{g+20}" class="t2" text-anchor="middle">start</text>')
    # top robot, leaning 12 degrees
    b.append(f'<line x1="480" y1="{top}" x2="478" y2="{top-60}" class="sa"/><line x1="478" y1="{top-60}" x2="488.4" y2="{top-109}" class="sa"/><circle cx="490.5" cy="{top-119}" r="9" class="sa"/><circle cx="478" cy="{top-60}" r="4.5" class="fa"/>')
    b.append(f'<line x1="478" y1="{top-60}" x2="478" y2="{top-128}" class="da"/><path d="M478,{top-104} A44,44 0 0 1 487.2,{top-103}" class="sb2"/>')
    b.append(f'<text x="506" y="{top-96}" class="t1">torso lean</text><text x="506" y="{top-78}" class="t1">below 20°</text>')
    b.append(f'<line x1="446" y1="{top-2}" x2="446" y2="{top-58}" class="sc" marker-start="url(#tm)" marker-end="url(#tm)"/>')
    b.append(f'<text x="428" y="{top-36}" class="t1" text-anchor="end">pelvis height above the feet:</text><text x="428" y="{top-18}" class="t1" text-anchor="end">not in a crouch</text>')
    b.append(f'<line x1="410" y1="{top+12}" x2="410" y2="{top+34}" class="lnm"/><text x="418" y="{top+30}" class="t1">both feet past the last edge,</text><text x="418" y="{top+48}" class="t1">on the landing for 0.2 s</text>')
    b.append(f'<line x1="570" y1="{g-2}" x2="570" y2="{top+2}" class="lnm" marker-start="url(#tm)" marker-end="url(#tm)"/><text x="562" y="{(g+top)/2+40}" class="t1" text-anchor="end">stair height</text><text x="562" y="{(g+top)/2+58}" class="t1" text-anchor="end">N · h</text>')
    b.append(f'<text x="14" y="{g+46}" class="t2">Old check: only "the pelvis rose by at least (N − 0.5) · h".</text><text x="14" y="{g+64}" class="t2">It said nothing about how the robot got there. N = number of steps, h = height of one step.</text>')
    return _svg(600, g + 76, "Side view of a stair with the rules of the strict check", "".join(b))

def t_adr():
    ox = 22
    b = ['<text x="14" y="24" class="th">The ADR loop (our version), for each error i</text>']
    b.append(_box(ox, 44, 262, 84, ["every normal robot draws each error", "between 0 and φ<tspan baseline-shift=\"sub\" font-size=\"10\">i</tspan> × full"], "bx", "1. Sample", tc="t2"))
    b.append(_box(ox + 302, 44, 262, 84, ["1 robot in 10 is an edge tester:", "one error exactly at φ<tspan baseline-shift=\"sub\" font-size=\"10\">i</tspan> × full"], "bxa", "2. Edge test", tc="t2"))
    b.append(_box(ox + 302, 168, 262, 84, ["episode ends: goal reached, 1 or 0,", "goes into the buffer of error i"], "bx", "3. Buffer", tc="t2"))
    b.append(_box(ox, 168, 262, 84, ["after 40 tester episodes:", "r = tester success ÷ normal success"], "bx", "4. Compare", tc="t2"))
    b.append(f'<line x1="{ox+262}" y1="86" x2="{ox+296}" y2="86" class="ar" marker-end="url(#tm)"/>')
    b.append(f'<line x1="{ox+433}" y1="128" x2="{ox+433}" y2="162" class="ar" marker-end="url(#tm)"/>')
    b.append(f'<line x1="{ox+302}" y1="210" x2="{ox+268}" y2="210" class="ar" marker-end="url(#tm)"/>')
    ws = [(ox, "bxc", "r ≥ 0.9", "widen: φ + 0.05"), (ox + 191, "bx", "between", "keep φ"), (ox + 382, "bxb", "r ≤ 0.7", "narrow: φ − 0.05")]
    b.append(f'<path d="M{ox+131},252 V272 M{ox+91},272 H{ox+473}" class="ar"/>')
    for x, c, h_, t in ws:
        b.append(_box(x, 296, 182, 62, [t], c, h_, tc="t2"))
        b.append(f'<line x1="{x+91}" y1="272" x2="{x+91}" y2="290" class="ar" marker-end="url(#tm)"/>')
    b.append(f'<path d="M{ox},327 H8 V86 H{ox-6}" class="da" marker-end="url(#tm)"/>')
    b.append('<text x="14" y="384" class="t2">Dashed arrow: the new φ is used for the next episodes. Edge tests start at iteration 1000.</text>')
    return _svg(600, 396, "The ADR loop: sample, edge test, buffer, compare, widen or narrow", "".join(b))

def img(src, alt, cap):
    return f'<figure><img src="img/{src}" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>'

t_resume = chain("Rented notebook with Google Drive: training that survives a disconnect", [
    ("while it|runs", ["training saves a|checkpoint every|50 iterations", "older checkpoints|are deleted", "every 5 minutes: newest|checkpoint, logs and ADR|state go to Drive"], None),
    ("after a|disconnect", ["run the same|cell again", "state is copied|back from Drive", "training continues;|step counter restored", "stair levels restart|near the last|mean level"], 2)])

# ---------- techniques, part 12: techniques from recent papers (static and dynamic graphics) ----------
def dyn(id_, svg, cap, label, mn, mx, val):
    """A figure with a slider and a play/pause button. The script at the end of part 12 drives it."""
    return (f'<figure class="dyn" id="{id_}">{svg}<div class="ctl"><button type="button" aria-label="Play or pause the animation">Pause</button>'
            f'<label for="{id_}-s">{label}</label><input id="{id_}-s" type="range" min="{mn}" max="{mx}" step="any" value="{val}">'
            f'<output for="{id_}-s"></output></div><figcaption>{cap}</figcaption></figure>')

def r_step():
    b = ['<text x="14" y="24" class="th">Where the foot comes down on a step (side view)</text>']
    b.append('<text x="14" y="58" class="t1">riser term</text><rect x="110" y="46" width="150" height="14" rx="3" class="mbg"/><rect class="m1 fbad" x="110" y="46" width="0" height="14" rx="3"/>')
    b.append('<text x="14" y="84" class="t1">edge term</text><rect x="110" y="72" width="150" height="14" rx="3" class="mbg"/><rect class="m2 fbad" x="110" y="72" width="0" height="14" rx="3"/>')
    b.append('<text x="270" y="58" class="t2">penalty size</text>')
    b.append('<text class="s1 t1" x="14" y="112">Foot far from the riser: no penalty.</text>')
    b.append('<rect class="z1 fbad" x="260" y="180" width="40" height="80" opacity=".12"/>')
    b.append('<path d="M20,260 H300 V180 H580" class="ln"/>')
    b.append('<circle cx="300" cy="180" r="5" class="fb"/><text x="310" y="200" class="t2">step edge</text>')
    b.append('<text x="280" y="278" class="t2" text-anchor="middle">closer than d_unsafe</text>')
    b.append('<text x="120" y="282" class="t2" text-anchor="middle">lower step</text><text x="470" y="222" class="t2" text-anchor="middle">upper step</text>')
    b.append('<g class="ft" transform="translate(230,260)"><line x1="-84" y1="-16" x2="-92" y2="-58" class="lnm"/>'
             '<rect x="-110" y="-16" width="110" height="16" rx="5" class="bx"/><rect class="fh fok" x="-55" y="-16" width="55" height="16" rx="5"/></g>')
    return _svg(600, 292, "Side view of a foot coming down near a step edge, with the two penalty terms", "".join(b))

def r_fpm():
    X0, Y0, c = 36, 40, 16
    b = ['<text x="14" y="24" class="th">Height map from above: 33 × 21 = 693 cells</text>']
    b.append(f'<defs><pattern id="gp12" width="{c}" height="{c}" patternUnits="userSpaceOnUse"><path d="M{c},0 V{c} H0" class="grid" fill="none"/></pattern>'
             f'<clipPath id="mc12"><rect x="{X0}" y="{Y0}" width="{33*c}" height="{21*c}"/></clipPath></defs>')
    g = []
    for k in range(5):
        g.append(f'<rect x="{X0+160*k+80}" y="{Y0}" width="80" height="{21*c}" class="fm" opacity=".2"/>')
    for k in range(10):
        g.append(f'<line x1="{X0+80*k}" y1="{Y0}" x2="{X0+80*k}" y2="{Y0+21*c}" class="ln"/>')
    b.append(f'<g clip-path="url(#mc12)"><g class="bg">{"".join(g)}</g></g>')
    b.append(f'<rect x="{X0}" y="{Y0}" width="{33*c}" height="{21*c}" fill="url(#gp12)" class="mapf"/>')
    b.append(f'<rect class="pl pa" x="{X0+21*c}" y="{Y0+5*c}" width="{7*c}" height="{7*c}"/><rect class="pr pb2" x="{X0+16*c}" y="{Y0+9*c}" width="{7*c}" height="{7*c}"/>')
    b.append(f'<circle class="dl fa" cx="{X0+21*c+56}" cy="{Y0+5*c+56}" r="5"/><circle class="dr fb" cx="{X0+16*c+56}" cy="{Y0+9*c+56}" r="5"/>')
    b.append('<circle cx="300" cy="208" r="10" class="rob"/><line x1="300" y1="208" x2="326" y2="208" class="ln" marker-end="url(#tm)"/>')
    return _svg(600, Y0 + 21 * c + 10, "Top view of the height map with two patches that follow the predicted footholds", "".join(b))

def r_assist():
    x0, y0, w, h = 70, 190, 480, 130
    X = lambda l: x0 + w * l / 9
    Y = lambda a: y0 - h * a / 0.5
    b = ['<text x="14" y="24" class="th">Upward helper force on the torso, by mean stair level</text>']
    for a in (0, 0.25, 0.5):
        b.append(f'<line x1="{x0}" y1="{Y(a)}" x2="{x0+w}" y2="{Y(a)}" class="grid"/><text x="{x0-8}" y="{Y(a)+4}" class="t2" text-anchor="end">{a}</text>')
    for l in range(10):
        b.append(f'<text x="{X(l):.1f}" y="{y0+18}" class="t2" text-anchor="middle">{l}</text>')
    b.append(f'<polyline points="{X(0)},{Y(0.5)} {X(4):.1f},{Y(0)} {X(9)},{Y(0)}" class="sa"/>')
    b.append(f'<text x="{X(0)+12}" y="{Y(0.5)+4}" class="t1">half of the body weight is carried</text>')
    b.append(f'<text x="{X(4)+8:.1f}" y="{Y(0)-10}" class="t1">from level 4 on: no help</text>')
    b.append(f'<text x="{x0+w/2}" y="{y0+40}" class="t2" text-anchor="middle">mean terrain level l of all robots</text>')
    b.append(f'<text x="14" y="44" class="t2">share of the body weight</text>')
    return _svg(600, 240, "Helper force: 0.5 of the body weight at level 0, falling in a straight line to zero at level 4", "".join(b))

def r_geom():
    b = ['<text x="14" y="24" class="th">Three numbers describe a regular stair</text>']
    g = 230
    d = f"M20,{g} H70"
    for k in range(4):
        d += f" V{g-36*(k+1)} H{70+52*(k+1)}"
    b.append(f'<path d="{d}" class="ln"/>')
    b.append(f'<line x1="60" y1="{g-2}" x2="60" y2="{g-34}" class="ar" marker-start="url(#tm)" marker-end="url(#tm)"/><text x="50" y="{g-14}" class="t1" text-anchor="end">h</text>')
    b.append(f'<line x1="72" y1="{g-46}" x2="120" y2="{g-46}" class="ar" marker-start="url(#tm)" marker-end="url(#tm)"/><text x="96" y="{g-54}" class="t1" text-anchor="middle">d</text>')
    b.append(f'<text x="20" y="{g+22}" class="t2">side view: step height h, step depth d</text>')
    # top view
    for k in range(5):
        b.append(f'<line x1="{400+34*k}" y1="70" x2="{400+34*k}" y2="{g}" class="lnm"/>')
    b.append(f'<line x1="330" y1="150" x2="392" y2="150" class="da" marker-end="url(#tm)"/>')
    b.append(f'<circle cx="340" cy="150" r="9" class="rob"/><line x1="340" y1="150" x2="388" y2="124" class="sa" marker-end="url(#tm)"/>')
    b.append(f'<path d="M372,150 A32,32 0 0 0 368,134" class="sb2"/><text x="356" y="112" class="t1">θ</text>')
    b.append(f'<text x="330" y="{g+22}" class="t2">top view: yaw θ</text>')
    return _svg(600, g + 34, "A stair in side view with step height and depth, and in top view with the yaw angle", "".join(b))

def r_glad():
    b = ['<text x="14" y="24" class="th">GLAD: two ways to read one height map</text>']
    b.append(_box(14, 44, 170, 62, ["33 × 21 cells"], "bx", "Height map", tc="t2"))
    b.append(_box(14, 136, 170, 62, ["187 local features"], "bx", "Small CNN", tc="t2"))
    b.append(_box(14, 240, 170, 62, ["angles, speeds, tilt"], "bx", "Joint sensors", tc="t2"))
    b.append(_box(226, 110, 170, 80, ["weighted average of", "all 187 features"], "bxc", "Global branch", tc="t2"))
    b.append(_box(226, 222, 170, 80, ["keep the 32 best,", "attention picks among them"], "bxb", "Local branch", tc="t2"))
    b.append(_box(438, 166, 148, 80, ["gets c and f,", "gives 29 targets"], "bxa", "Policy", tc="t2"))
    b.append('<line x1="99" y1="106" x2="99" y2="130" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M184,160 H220" class="ar" marker-end="url(#tm)"/><path d="M200,160 V250 H220" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M184,282 H220" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="311" y1="190" x2="311" y2="216" class="da" marker-end="url(#tm)"/><text x="318" y="208" class="t2">c feeds q</text>')
    b.append('<path d="M396,150 H416 V190 H432" class="ar" marker-end="url(#tm)"/><text x="402" y="140" class="t2">c</text>')
    b.append('<path d="M396,262 H416 V222 H432" class="ar" marker-end="url(#tm)"/><text x="402" y="282" class="t2">f</text>')
    return _svg(600, 318, "GLAD: a global branch gives a context vector, a local branch picks foothold features", "".join(b))

def r_under():
    g = 220
    b = ['<text x="14" y="24" class="th">The blind spot under the body (side view)</text>']
    b.append(f'<path d="M20,{g} H330 V{g-30} H400 V{g-60} H580" class="ln"/>')
    # robot
    b.append(f'<line x1="200" y1="{g}" x2="206" y2="{g-70}" class="lnm"/><line x1="232" y1="{g}" x2="206" y2="{g-70}" class="lnm"/>'
             f'<line x1="206" y1="{g-70}" x2="212" y2="{g-135}" class="lnm"/><circle cx="214" cy="{g-148}" r="11" class="lnm"/>')
    # forward camera cone
    b.append(f'<path d="M222,{g-140} L330,{g-30} M222,{g-140} L560,{g-62}" class="da"/>')
    b.append(f'<text x="430" y="{g-112}" class="t1">forward camera or LiDAR</text>')
    # under-base camera cone
    b.append(f'<path d="M208,{g-70} L150,{g-2} H318 Z" class="cone"/>')
    b.append(f'<text x="96" y="{g-84}" class="t1" text-anchor="middle">camera under</text><text x="96" y="{g-66}" class="t1" text-anchor="middle">the body</text>')
    b.append(f'<line x1="236" y1="{g+14}" x2="326" y2="{g+14}" class="sb2" marker-start="url(#tm)" marker-end="url(#tm)"/>')
    b.append(f'<text x="282" y="{g+34}" class="t1" text-anchor="middle">not seen from the head: where the feet step</text>')
    return _svg(600, g + 46, "A forward sensor cannot see the ground at the feet; a camera under the body can", "".join(b))

def r_freq():
    b = ['<text x="14" y="24" class="th">The policy sets its own step frequency f</text>']
    for cx, lab in ((150, "left leg: phase ϕ"), (450, "right leg: phase ϕ + 0.5")):
        b.append(f'<circle cx="{cx}" cy="125" r="60" class="bx"/><line x1="{cx}" y1="65" x2="{cx}" y2="75" class="lnm"/><text x="{cx}" y="58" class="t2" text-anchor="middle">0</text>'
                 f'<text x="{cx}" y="210" class="t1" text-anchor="middle">{lab}</text><circle cx="{cx}" cy="125" r="4" class="fa"/>')
    b.append('<line class="h1 sa" x1="150" y1="125" x2="192" y2="94"/><line class="h2 sb2" x1="450" y1="125" x2="408" y2="156"/>')
    b.append('<text x="300" y="120" class="t2" text-anchor="middle">one turn =</text><text x="300" y="138" class="t2" text-anchor="middle">one step cycle</text>')
    return _svg(600, 222, "Two phase dials, one per leg, half a turn apart, turning at the frequency the policy chooses", "".join(b))

def r_clock():
    x0, w = 110, 460
    b = ['<text x="14" y="24" class="th">A gait clock: which foot should be on the ground</text>']
    b.append(f'<text x="14" y="78" class="t1">left foot</text><rect x="{x0}" y="60" width="{w}" height="26" rx="4" class="mbg"/><rect x="{x0}" y="60" width="{w*0.55:.0f}" height="26" rx="4" class="fa"/>')
    b.append(f'<text x="14" y="118" class="t1">right foot</text><rect x="{x0}" y="100" width="{w}" height="26" rx="4" class="mbg"/>'
             f'<rect x="{x0}" y="100" width="{w*0.05:.0f}" height="26" rx="4" class="fb"/><rect x="{x0+w*0.5:.0f}" y="100" width="{w*0.5:.0f}" height="26" rx="4" class="fb"/>')
    for p in (0, 0.25, 0.5, 0.75, 1):
        b.append(f'<text x="{x0+w*p:.0f}" y="146" class="t2" text-anchor="middle">{p}</text>')
    b.append(f'<text x="14" y="146" class="t2">phase ϕ</text><text x="{x0}" y="48" class="t2">filled: the clock says "on the ground" (55 % of the cycle)</text>')
    b.append(f'<g class="cu" transform="translate(120,0)"><line x1="{x0}" y1="54" x2="{x0}" y2="132" class="ln"/></g>')
    b.append('<text class="ck t1" x="14" y="176">sin = 0.00 · cos = 1.00</text>')
    b.append('<line x1="150" y1="240" x2="450" y2="240" class="ln"/>')
    b.append('<rect class="fl fa" x="200" y="226" width="70" height="14" rx="4"/><rect class="fr fb" x="330" y="226" width="70" height="14" rx="4"/>')
    b.append('<text x="235" y="258" class="t2" text-anchor="middle">left</text><text x="365" y="258" class="t2" text-anchor="middle">right</text>')
    return _svg(600, 266, "Gait clock: stance windows of the left and right foot over one cycle, with a moving cursor", "".join(b))

def r_amp():
    X = lambda D: 60 + (D + 2) * 100
    Y = lambda r: 240 - 180 * r
    pts = " ".join(f"{X(-2+i*0.05):.1f},{Y(max(0, 1-0.25*(-2+i*0.05-1)**2)):.1f}" for i in range(101))
    b = ['<text x="14" y="24" class="th">AMP reward (for α = 1) against the score D of the judge</text>']
    for r in (0, 0.5, 1):
        b.append(f'<line x1="60" y1="{Y(r)}" x2="560" y2="{Y(r)}" class="grid"/><text x="52" y="{Y(r)+4}" class="t2" text-anchor="end">{r}</text>')
    for D in range(-2, 4):
        b.append(f'<text x="{X(D)}" y="258" class="t2" text-anchor="middle">{D}</text>')
    b.append(f'<line x1="{X(-1)}" y1="{Y(1)}" x2="{X(-1)}" y2="{Y(0)}" class="da"/><line x1="{X(1)}" y1="{Y(1)-8}" x2="{X(1)}" y2="{Y(0)}" class="da"/>')
    b.append(f'<text x="{X(-1)}" y="{Y(1)-10}" class="t1" text-anchor="middle">−1: "this is the robot"</text><text x="{X(1)+6}" y="{Y(1)-14}" class="t1">+1: "this is human data"</text>')
    b.append(f'<polyline points="{pts}" class="sa"/><circle class="mk fb" cx="{X(-1)}" cy="{Y(0)}" r="8"/>')
    b.append('<text x="310" y="278" class="t2" text-anchor="middle">D: score for one step of motion (state now, state next)</text>')
    return _svg(600, 288, "The AMP reward is 0 at D = -1, rises to 1 at D = +1 and falls again beyond", "".join(b))

def r_gen():
    x0, sc = 70, 400  # px per second
    b = ['<text x="14" y="24" class="th">A new motion plan every 0.25 s, each 0.5 s long</text>']
    for k in range(4):
        x = x0 + sc * 0.25 * k
        b.append(f'<rect x="{x:.0f}" y="{50+30*k}" width="{sc*0.5:.0f}" height="20" rx="4" class="{"fa" if k == 3 else "fm"}" opacity="{1 if k == 3 else .45}"/>'
                 f'<text x="{x-8:.0f}" y="{65+30*k}" class="t2" text-anchor="end">plan {k+1}</text>')
    for k in range(6):
        x = x0 + sc * 0.25 * k
        b.append(f'<line x1="{x:.0f}" y1="176" x2="{x:.0f}" y2="184" class="lnm"/><text x="{x:.0f}" y="200" class="t2" text-anchor="middle">{0.25*k:g} s</text>')
    b.append(f'<line x1="{x0}" y1="180" x2="{x0+sc*1.25:.0f}" y2="180" class="lnm"/>')
    b.append(f'<line x1="{x0+sc*0.25*3+30:.0f}" y1="44" x2="{x0+sc*0.25*3+30:.0f}" y2="176" class="da"/><text x="{x0+sc*0.25*3+36:.0f}" y="44" class="t1">now</text>')
    return _svg(600, 210, "Receding horizon: overlapping motion plans of 0.5 s, renewed every 0.25 s", "".join(b))

def r_gate():
    b = ['<text x="14" y="24" class="th">One robot: its coefficient c (share of the full randomisation)</text>']
    for v in (0, 0.5, 1):
        y = 250 - 200 * v
        b.append(f'<line x1="50" y1="{y}" x2="570" y2="{y}" class="grid"/><text x="42" y="{y+4}" class="t2" text-anchor="end">{v}</text>')
    b.append('<text x="310" y="272" class="t2" text-anchor="middle">episodes (newest on the right)</text>')
    b.append('<polyline class="gl sa" points="50,250"/><text class="gt t1" x="50" y="292"> </text>')
    return _svg(600, 300, "The coefficient rises by 0.01 after a good episode and falls by 0.01 after a bad one", "".join(b))

def r_act():
    X = lambda L: 70 + 0.49 * L
    Y = lambda K: 250 - (K - 35) / 30 * 200
    b = ['<text x="14" y="24" class="th">Joint stiffness K follows how long the robot survives</text>']
    for K in (40, 50, 60):
        b.append(f'<line x1="70" y1="{Y(K):.1f}" x2="560" y2="{Y(K):.1f}" class="grid"/><text x="62" y="{Y(K)+4:.1f}" class="t2" text-anchor="end">{K}</text>')
    for L in (0, 250, 500, 750, 1000):
        b.append(f'<text x="{X(L):.0f}" y="272" class="t2" text-anchor="middle">{L}</text>')
    b.append(f'<line x1="{X(0)}" y1="{Y(60):.1f}" x2="{X(1000)}" y2="{Y(40):.1f}" class="sa"/><circle class="am fb" cx="{X(0)}" cy="{Y(60):.1f}" r="8"/>')
    b.append(f'<text x="{X(0)+14}" y="{Y(60)-12:.1f}" class="t1">start K₀ = 60: stiff joints, the task is easier</text>')
    b.append(f'<text x="{X(1000)}" y="{Y(40)+22:.1f}" class="t1" text-anchor="end">end K* = 40: the value measured on the real motors</text>')
    b.append('<text x="14" y="44" class="t2">stiffness K</text><text x="315" y="290" class="t2" text-anchor="middle">mean episode length (steps)</text>')
    return _svg(600, 298, "Stiffness falls in a straight line from 60 to 40 as the mean episode length grows from 0 to 1000", "".join(b))

def r_vb():
    import random as _r
    order = list(range(72)); _r.Random(3).shuffle(order)
    b = ['<text x="14" y="24" class="th">Two policies; return guesses decide which one acts</text>']
    b.append('<text x="20" y="46" class="t2">height map (orange: wrong cells)</text>')
    for i in range(72):
        b.append(f'<rect class="vc fm0" data-k="{order[i]}" x="{20+18*(i%12)}" y="{54+18*(i//12)}" width="16" height="16" rx="2"/>')
    b.append('<text x="270" y="68" class="t1">Ĝ_v: guess for the vision policy</text><rect x="270" y="76" width="260" height="16" rx="3" class="mbg"/><rect class="gv fa" x="270" y="76" width="247" height="16" rx="3"/>')
    b.append('<text x="270" y="122" class="t1">Ĝ_b: guess for the blind policy</text><rect x="270" y="130" width="260" height="16" rx="3" class="mbg"/><rect class="fb" x="270" y="130" width="156" height="16" rx="3"/>')
    b.append('<line x1="426" y1="70" x2="426" y2="152" class="da"/>')
    b.append('<text class="vs t1" x="20" y="192">Ĝ_v is above Ĝ_b: the vision policy acts</text>')
    b.append('<rect class="pv bxa" x="20" y="208" width="270" height="56" rx="7"/><text x="155" y="232" class="th" text-anchor="middle">Vision policy</text><text x="155" y="250" class="t2" text-anchor="middle">joint sensors + height map</text>')
    b.append('<rect class="pb bx dim" x="310" y="208" width="270" height="56" rx="7"/><text x="445" y="232" class="th" text-anchor="middle">Blind policy</text><text x="445" y="250" class="t2" text-anchor="middle">joint sensors only</text>')
    return _svg(600, 276, "A map with wrong cells, two return guesses, and the policy that is switched on", "".join(b))

def r_wmr():
    b = ['<text x="14" y="24" class="th">World model reconstruction with a gradient stop</text>']
    b.append(_box(14, 50, 150, 70, ["sensor history"], "bx", "Noisy", tc="t2"))
    b.append(_box(200, 50, 170, 70, ["memory network (LSTM)"], "bxa", "Estimator", tc="t2"))
    b.append(_box(406, 50, 180, 70, ["body speed, foot contact,", "friction, payload, ..."], "bx", "Rebuilt state", tc="t2", lh=16))
    b.append(_box(406, 176, 180, 62, ["sees only the rebuilt state"], "bxa", "Policy", tc="t2"))
    b.append(_box(14, 176, 250, 62, ["rebuilt state against the true", "state in the simulator"], "bxc", "Reconstruction loss", tc="t2", lh=16))
    b.append('<line x1="164" y1="85" x2="194" y2="85" class="ar" marker-end="url(#tm)"/><line x1="370" y1="85" x2="400" y2="85" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="496" y1="120" x2="496" y2="170" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M139,176 V150 H285 V126" class="sc" marker-end="url(#tm)"/><text x="130" y="166" class="t2" text-anchor="end">trains the estimator</text>')
    b.append('<path d="M400,207 H330 V126" class="da"/><text x="330" y="150" class="xx" text-anchor="middle">✕</text>')
    b.append('<text x="300" y="262" class="t2" text-anchor="middle">✕ gradient stop: the policy loss may not change the estimator</text>')
    return _svg(600, 274, "Estimator rebuilds the state from noisy history; the policy loss is stopped before the estimator", "".join(b))

r_repair = chain("Repairing a sparse LiDAR height map (Jiang et al.)", [
    ("robot", ["sparse map +|mask of valid cells", "shared|encoder", "edge decoder:|where are step edges?", "height decoder:|full, sharp map"], 2)],
    note="The edge decoder passes its features to the height decoder at every level, not the other way round.")
r_geomchain = chain("From sensor to four numbers (Zhang et al.)", [
    ("robot", ["point cloud,|3 m × 3 m around|the robot", "small CNN|on a 60 × 60 grid", "kind of ground,|h, d, θ", "policy +|joint sensors"], 2)])
r_rpl = chain("RPL: experts with a perfect map, one student with cameras", [
    ("training|step 1", ["exact height grid|1.6 m × 1.0 m", "4 expert teachers: slope,|stairs up, stairs down,|stepping stones", J], 1),
    ("training|step 2,|robot", ["depth cameras with|errors (48 × 27 pixels)", "one student|policy", "copies the action of|the expert for this ground", J], 1)])
r_fast = chain("FastStair: three training stages", [
    ("stage 1", ["foothold planner|shows where to step", "reward for stepping|there (weight 0.6)", "one safe, slower|policy"], 0),
    ("stage 2", ["copy the stage 1|policy twice", "slow expert|−0.3 to 0.8 m/s", "fast expert|0.8 to 1.6 m/s"], None),
    ("stage 3", ["both experts in|one network", "small LoRA layers|are trained on top", "one policy for|all speeds"], 1)])

sec12 = """<style>
h4{font-size:1rem;margin:2em 0 .3em;padding-top:.9em;border-top:1px dashed var(--line)}
.our{border-left:4px solid var(--c)} .nt{color:var(--mut);font-size:.9rem}
.ctl{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;padding:8px 6px 4px;font-size:.9rem}
.ctl input{flex:1 1 170px;min-width:120px;max-width:100%;accent-color:var(--a);height:28px;margin:0}
.ctl button{font:inherit;min-width:64px;min-height:34px;border-radius:6px;border:1px solid var(--line);background:var(--bg);color:var(--fg);cursor:pointer}
.ctl output{font-variant-numeric:tabular-nums;color:var(--mut);flex:1 1 100%}
.fc{fill:var(--c)} .fm{fill:var(--mut)} .fm0{fill:var(--line)} .fbad{fill:var(--bad)} .fok{fill:var(--ok)} .mbg{fill:var(--line)}
.fh{opacity:.85} .dim{opacity:.3} .rob{fill:var(--bg);stroke:var(--fg);stroke-width:2.5} .mapf{stroke:var(--mut);stroke-width:1.5}
.pa{fill:var(--a);fill-opacity:.28;stroke:var(--a);stroke-width:2.5} .pb2{fill:var(--b);fill-opacity:.28;stroke:var(--b);stroke-width:2.5}
.cone{fill:var(--c);fill-opacity:.22;stroke:var(--c);stroke-width:2} .xx{fill:var(--b);font-size:22px;font-weight:700}
</style>
<h2 id="recent-tech">12. Techniques from recent papers</h2>
<p>Part 11 lists the papers. This part explains the methods inside them, one by one, in the same way as parts 1 to 10: what it is, why it is used, the math, a picture, and what it means for our G1 stair policy. All formulas and numbers come from the paper named in the heading. They were read from the web version of each paper through a reading tool, so check them against the paper before you cite them. Where a paper does not give a value, this page says "not stated in the paper".</p>
<p><b>About the pictures.</b> Some pictures move, and most of those have a slider. Every moving picture in this part is an <b>illustration, not measured data</b>. It shows how a rule works, with made-up numbers where the paper gives none. If your device is set to "reduce motion", the pictures stand still and you can move the slider by hand.</p>
<ol class="toc"><li><a href="#r1">Unsafe stepping penalty, map repair</a></li><li><a href="#r2">Anticipated perception, helper force</a></li><li><a href="#r3">Stair geometry as input</a></li><li><a href="#r4">Global and local attention (GLAD)</a></li><li><a href="#r5">Teacher and student with cameras (RPL)</a></li><li><a href="#r6">Under-body map, learned step timing</a></li><li><a href="#r7">Foothold planner, LoRA experts (FastStair)</a></li><li><a href="#r8">Reference gait as reward (PRIOR)</a></li><li><a href="#r9">Adversarial motion prior (AMP)</a></li><li><a href="#r10">Motion generation and tracking</a></li><li><a href="#r11">Performance-gated randomisation</a></li><li><a href="#r12">Actuator curriculum</a></li><li><a href="#r13">Vision and blind policy (VB-Com)</a></li><li><a href="#r14">World model reconstruction (WMR)</a></li><li><a href="#rcmp">Comparison table</a></li></ol>

<h3>Stairs and height maps on the G1</h3>

<h4 id="r1">12.1 Unsafe stepping penalty and repair of a sparse LiDAR map <span class="tag">Jiang et al., 2603.07928</span></h4>
<p><b>What.</b> A reward term that punishes two risky foot moves on stairs: swinging the foot into the riser (the vertical front of a step), and landing with the foot half over a step edge. The paper also repairs the thin height map of a LiDAR with a small network, removes the body speed from the policy input, and adds a human-walking style reward (AMP, see <a href="#r9">12.9</a>).</p>
<p><b>Why.</b> A policy that is only paid for reaching the top learns to climb, but it may clip edges with the toes. On a real stair this is where the robot trips. The penalty tells the policy early, at every step, that such a foot placement is bad.</p>
<div class="eq"><i>r</i><sub>safe</sub> = <i>w</i><sub>1</sub> · <i>r</i><sub>colli</sub> + <i>w</i><sub>2</sub> · <i>r</i><sub>edge</sub><br>
<i>r</i><sub>colli</sub> = −<i>p</i><sub>colli</sub> · <i>d</i><sub>colli</sub> &nbsp;&nbsp; <i>p</i><sub>colli</sub> = max(0, <i>v</i> · <i>d</i> / ‖<i>d</i>‖) &nbsp;&nbsp; <i>d</i><sub>colli</sub> = max(0, 1 − ‖<i>d</i>‖ / <i>d</i><sub>unsafe</sub>)<br>
<i>r</i><sub>edge</sub> = <i>p</i><sub>edge</sub> · <i>d</i><sub>edge</sub> &nbsp;&nbsp; <i>d</i><sub>edge</sub> = max(0, 1 − <i>d</i><sub>z</sub> / <i>d</i><sub>min</sub>)</div>
<ul class="sym"><li><i>r</i><sub>safe</sub>: the whole penalty. It is zero or negative. Its weight in the reward table of the paper is 1.0. <i>w</i><sub>1</sub>, <i>w</i><sub>2</sub>: weights of the two parts (values not stated in the paper).</li>
<li><i>v</i>: speed of the foot over the ground. <i>d</i>: the line from the foot to the nearest obstacle in front of the moving foot (inside a cone of 30 degrees). ‖<i>d</i>‖: its length.</li>
<li><i>p</i><sub>colli</sub>: how fast the foot moves toward the obstacle. <i>d</i><sub>colli</sub>: how close it is, from 0 (far) to 1 (touching). <i>d</i><sub>unsafe</sub>: the distance where the penalty starts (value not stated).</li>
<li>The riser part is switched off on slopes, so walking up a ramp is not punished.</li>
<li><i>p</i><sub>edge</sub>: how far the step edge lies in front of the foot centre, measured along the walking direction. The edge is found in the small height map under the foot, as the places where the height changes sharply. Going up, <i>p</i><sub>edge</sub> is negative when the edge is under the front half of the foot, and zero when it is under the back half.</li>
<li><i>d</i><sub>z</sub>: height of the foot above the ground. <i>d</i><sub>min</sub>: below this height the edge part counts (value not stated). So a foot high in the air is not punished.</li></ul>
@@STEP@@
<p><b>Map repair.</b> A LiDAR on the head gives few points on the ground near the feet. The paper keeps a rolling map of 1.4 m × 1.0 m with 5 cm cells (28 × 20 cells). A small network then fills the holes. It has one shared encoder and two decoders. One decoder finds the step edges. The other gives the heights and uses the edge features, so the repaired edges stay sharp. The paper reports 2 ms per map on the robot's small computer.</p>
<figure>@@REPAIR@@<figcaption>The repair network in the paper (drawn by us). It is trained in simulation with LiDAR rays dropped at random.</figcaption></figure>
<p><b>Policy inputs.</b> The policy gets turn speed, tilt, command, joint angles, joint speeds and its last action. It does not get the body speed. It gets the last 5 height maps. The critic gets the true body speed and clean maps. This is the asymmetric actor-critic of part 2.</p>
<p><b>Reported.</b> Unitree G1, simulation in Isaac Lab, stairs up to 23 cm in training. With the penalty the policy reached the highest stair level at about iteration 3000; without it, about level 6 at iteration 4000. On the real robot: stairs of 15 cm forward, sideways and backward, and a walk of over 400 m. No success rates in percent are given for the real robot.</p>
<div class="box our"><b>For our G1 stair policy:</b> This is the paper closest to our setup. Its policy inputs match our planned robustness run R: no body speed (<code>NO_LINVEL</code>) and 5 steps of history (<code>OBS_HIST=5</code>). Our reward has a limb-contact penalty for shins and knees. Our task file also has an optional landing check, <code>TOE_GAP_W</code>: at each touchdown it looks 5 cm ahead of the toe and penalises the landing if the ground there is more than 3 cm above the sole, so the toe sits against a riser. That covers half of this paper's idea (the foot pushed into the riser). It is off in the current recipe and has not had a strict run yet. The other half, a stair edge under the front of the foot, is <b>not in our training</b>; it would be a second down-ray per foot in the same term. Our stress test showed that a blind strip in front of the feet is one of the two worst single errors. The map repair network is aimed at this kind of gap, but it lives in the mapping software on the robot, not in the policy: <b>not in our training</b>.</div>

<h4 id="r2">12.2 Anticipated perception and a helper force that fades <span class="tag">Heyrman et al., 2610.29612</span></h4>
<p><b>What.</b> A small network guesses where the next two footholds will be. The policy then reads the height map only in two small patches around these points, not the whole map.</p>
<p><b>Why.</b> Most of a height map does not matter for the next step. With 693 heights as input, the policy must first learn which few cells are important. With two patches it gets them directly. The paper reports that training reaches stair level 5 about 3.5 times faster than with the full map (7.5 thousand iterations against 26.1 thousand).</p>
<div class="eq"><i>p̂</i> = [<i>p̂</i><sup>1</sup>, <i>p̂</i><sup>2</sup>] = <i>f</i><sub>θ</sub>(<i>x</i>) &nbsp;&nbsp;&nbsp; <i>h</i> = [<i>p̂</i><sup>1</sup>, patch<sup>1</sup>, <i>p̂</i><sup>2</sup>, patch<sup>2</sup>] &nbsp;&nbsp;&nbsp; 2 · (2 + 49) = 102 numbers</div>
<ul class="sym"><li><i>x</i>: the robot's own sensor values (70 numbers: body speed, turn speed, tilt, command, joint angles and speeds).</li>
<li><i>f</i><sub>θ</sub>: the foothold network. It is a small network with two layers of 128 units. It does not see the map.</li>
<li><i>p̂</i><sup>1</sup>, <i>p̂</i><sup>2</sup>: the two guessed footholds. Each is a point (forward, sideways) on the ground, seen from the robot.</li>
<li>patch: the 7 × 7 = 49 map cells around a foothold. With 5 cm cells this is a square of 35 cm.</li>
<li><i>h</i>: what the policy gets in place of the full map: 102 numbers instead of 693.</li></ul>
<p>The foothold network is trained on what the policy really did: where the feet landed in the last rollouts. For the first 500 iterations the patches sit under the body. Then the network is fitted again every 500 iterations.</p>
@@FPM@@
<p><b>The helper force.</b> Early in training an upward force on the torso carries a part of the robot's weight. The robot can then try high steps without falling at once. The force fades as the robots reach higher stair levels:</p>
<div class="eq"><i>α</i>(<i>l</i>) = (1 − <i>β</i>) · (1 − <i>l</i> / <i>l</i><sub>cut</sub>), kept between 0 and 1 − <i>β</i> &nbsp;&nbsp;&nbsp; <i>β</i> = 0.5, <i>l</i><sub>cut</sub> = 4</div>
<ul class="sym"><li><i>α</i>: the share of the body weight that the force carries.</li><li><i>l</i>: the mean stair level of all robots (the curriculum of part 5).</li>
<li><i>β</i>: the share the robot always carries itself. <i>l</i><sub>cut</sub>: the level where the help ends.</li></ul>
<figure>@@ASSIST@@<figcaption>Drawn from the formula in the paper. At level 0 the force carries half the weight. From level 4 on the robot carries itself.</figcaption></figure>
<p><b>Map noise in training.</b> Per episode: one shift of the whole map of up to ±5 cm along the ground and in height. Per point and step: up to ±10 cm.</p>
<p><b>Reported.</b> Unitree G1, Isaac Lab, 8192 robots. Success on the training grounds 84.6 % against 81.6 % for the full map. Note: the policy in this paper still gets the body speed as input.</p>
<div class="box our"><b>For our G1 stair policy:</b> Our policy reads the whole height scan around the robot. Foothold patches are <b>not in our training</b>. The idea fits one of our problems: the narrow long stair model failed (0 to 4 %), and our own test showed that the cells at the sides of the stair were the cause (part 8). A policy that reads only around its next footholds would not look at these side cells. But the paper's foothold network uses the body speed, which our run R removes. The helper force is also <b>not in our training</b>; our curriculum starts with 2 cm steps instead. Their map noise (±10 cm per point) is larger than the 4 cm our reference policy tolerated in the stress test.</div>

<h4 id="r3">12.3 Stair geometry as input <span class="tag">Zhang et al., 2605.09944</span></h4>
<p><b>What.</b> The policy does not get a height map. It gets four numbers that describe the stair: the kind of ground (flat, stairs up, stairs down), the step height, the step depth and the yaw (the angle between the robot and the stair).</p>
<p><b>Why.</b> A height map has many cells, and each cell can be wrong. A regular stair is fully described by a few numbers. A small network can estimate them from many points at once, so single wrong points matter less.</p>
<figure>@@GEOM@@@@GEOMCHAIN@@<figcaption>Top: the three numbers. Bottom: how they are made and used (drawn by us).</figcaption></figure>
<div class="eq"><i>z</i> = [<i>s</i>, <i>h</i>, <i>d</i>, <i>θ</i>] &nbsp;&nbsp;&nbsp; <i>L</i><sub>terrain</sub> = 0.6 · <i>L</i><sub>class</sub> + |<i>ĥ</i> − <i>h</i>| + |<i>d̂</i> − <i>d</i>|</div>
<ul class="sym"><li><i>z</i>: the four numbers the policy gets, together with its joint sensors.</li>
<li><i>s</i>: kind of ground. <i>h</i>: step height. <i>d</i>: step depth. <i>θ</i>: yaw. On flat ground <i>h</i> and <i>d</i> are zero.</li>
<li><i>L</i><sub>terrain</sub>: the error that trains the estimating network. <i>L</i><sub>class</sub>: error in the kind of ground. A hat (<i>ĥ</i>) marks the estimate; without hat it is the true value from the simulator.</li>
<li>The input of the network is a point cloud of 3 m × 3 m around the robot, sorted into a grid of 60 × 60 cells.</li></ul>
<p><b>Training.</b> First the policy is trained with the true stair numbers from the simulator. Then the estimating network is trained to give the same numbers from the sensor. (The paper speaks of three stages; the third is not clearly described.)</p>
<p><b>Reported.</b> Estimation error on a real robot: 0.9 cm in height, 1.1 cm in depth, 3.9 degrees in yaw. Rough outdoor stairs: 93 % against 75 % for the paper's own height-map policy. Steps of 22 cm, higher than in training: 82.7 %. Real G1: 33 steps in a row outdoors. The physical sensor is not stated in the paper.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> We give the policy a height scan. Our stress test already has a related case: a known stair shape placed with 2 cm and 2 degrees of error was tolerated. The four-number input would remove the side-cell problem of the narrow long stair, because the width of the stair is not part of the input. The cost: it only works on regular stairs. A landing, a kerb or an open riser is not described by <i>h</i>, <i>d</i>, <i>θ</i>. It also needs a new estimator that runs on the robot.</div>

<h4 id="r4">12.4 Global and local attention on the height map (GLAD) <span class="tag">Fu et al., 2606.00637</span></h4>
<p><b>What.</b> A terrain encoder with two branches. The global branch makes one summary of the whole map ("I am on a stair going up"). The local branch picks a few places that matter for the next step ("here is the edge").</p>
<p><b>Why.</b> One attention layer over the whole map has to do both jobs and spreads its weight over many cells. Splitting the jobs makes the local branch look at very few places. The paper measures this: at the moment a foot lands, GLAD's attention sits on about 4 map features, the single-branch method it compares with on about 99.</p>
<figure>@@GLAD@@<figcaption>The two branches (drawn by us). The dashed arrow: the summary c is used to build the question q of the local branch. "Attention" is a weighted average where the weights are computed from the data.</figcaption></figure>
<div class="eq">global: &nbsp; <i>β</i><sub>i</sub> = exp(<i>u</i><sub>i</sub>) / Σ<sub>j</sub> exp(<i>u</i><sub>j</sub>) &nbsp;&nbsp; <i>c</i> = Σ<sub>i</sub> <i>β</i><sub>i</sub> · <i>k</i><sub>i</sub><br>
local: &nbsp; keep the <i>K</i> = 32 features with the highest score <i>s</i><sub>i</sub>, then <i>f</i> = attention(<i>q</i>, kept features)</div>
<ul class="sym"><li><i>k</i><sub>i</sub>: feature number i of the map. A small CNN (a network that slides over the grid) turns the 33 × 21 map into 187 such features, each for one small area.</li>
<li><i>u</i><sub>i</sub>, <i>s</i><sub>i</sub>: two learned scores per feature. <i>u</i><sub>i</sub> says how much the feature counts for the summary. <i>s</i><sub>i</sub> says how useful it is as a foothold.</li>
<li><i>β</i><sub>i</sub>: the weight of feature i. All weights are positive and sum to 1 (this formula is called softmax).</li>
<li><i>c</i>: the summary of the whole map (64 numbers). <i>q</i>: the "question", built from the joint sensors and <i>c</i>. <i>f</i>: the answer of the local branch (64 numbers). The policy gets <i>c</i> and <i>f</i>.</li></ul>
<p><b>Reported.</b> Unitree G1 with a LiDAR map, Isaac Sim, 4096 robots, no body speed in the policy input. Success on four unseen grounds: 92 to 97 %. Training took 1.0 day against 1.36 and 1.5 days for the two compared methods. Real robot: 19 of 20 trials. The paper says it trains with "scan drift" of the map; how large the drift is, is not stated in the paper.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> Our policy is a plain network that gets all cells of the height scan as one long list. GLAD is a change of the network, not of the reward or the task. It needs no new sensor. It is a candidate if the plain network keeps reacting to cells that should not matter, as on the narrow long stair. Our ADR already trains with a placement error of the grid, which is the same kind of error as their map drift.</div>

<h4 id="r5">12.5 Teacher and student with depth cameras (RPL) <span class="tag">Zhang et al., 2602.03002</span></h4>
<p><b>What.</b> Step 1: train four expert teachers, one per kind of ground (slopes, stairs up, stairs down, stepping stones). Each sees a perfect height grid. Step 2: train one student that sees only depth cameras. The student learns to give the same action as the expert for the ground it stands on.</p>
<p><b>Why.</b> Learning directly from camera pictures with reinforcement learning is slow and unstable. Copying a teacher is a much easier learning problem: for each picture there is a correct answer.</p>
<figure>@@RPL@@<figcaption>The two steps (drawn by us). Part 8 shows the general teacher and student design.</figcaption></figure>
<div class="eq"><i>L</i><sub>distill</sub> = E[ ‖ <i>π</i><sup>student</sup>(<i>s</i>, <i>G</i>, <i>D</i>) − <i>π</i><sup>expert</sup><sub>k</sub>(<i>s</i>, <i>G</i>, <i>H</i>) ‖² ]</div>
<ul class="sym"><li><i>L</i><sub>distill</sub>: the number that training makes small. E[ ]: average over robots, time steps and kinds of ground.</li>
<li><i>π</i><sup>student</sup>, <i>π</i><sup>expert</sup><sub>k</sub>: the actions of the student and of expert k. ‖ ‖²: the squared difference between them.</li>
<li><i>s</i>: joint sensors. <i>G</i>: the walking command. <i>D</i>: depth pictures (student). <i>H</i>: the exact height grid (expert).</li>
<li>The student itself acts in the simulator while it learns, so it also sees the states its own mistakes lead to (this way of copying is called DAgger).</li></ul>
<p><b>Sensor errors in step 2.</b> 5 % of the pixels are dropped. Depth noise grows with distance (0.1 × depth). The camera position is shifted by up to ±2.5 cm and turned by up to ±3 degrees. The motor commands are delayed by 0 to 20 ms.</p>
<p><b>Reported.</b> Unitree G1, Isaac Gym. Real stairs with 20 cm steps, a 20 degree slope, stepping stones. A real course of about 200 m: 6 of 10 runs completed. The four failed runs came from feet landing near edges and from a swinging load.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> Teacher and student is listed in part 8 as "planned next, if needed". Our reference policy V could be the stair teacher: it already climbs 17.9 cm stairs with a clean height scan. A student would then learn to copy it from poor inputs, in place of learning from poor inputs directly (which failed in runs X3 and X4). Their motor delay range, 0 to 20 ms, is half of our ADR range of 0 to 40 ms. In our stress test, motor delay was one of the two worst single errors. The paper's failures at step edges point back to the edge penalty of 12.1.</div>

<h4 id="r6">12.6 A map under the body, and step timing chosen by the policy <span class="tag">Song et al., 2512.07464</span></h4>
<p><b>What, part 1.</b> A depth camera under the body looks straight down. A small network turns each depth picture into a clean height map of the ground at the feet (1.2 m × 0.8 m, 5 cm cells).</p>
<p><b>Why.</b> A camera or LiDAR on the head cannot see the ground just in front of and under the feet. The body is in the way. That is the place where the feet land.</p>
<figure>@@UNDER@@<figcaption>Why a forward sensor has a blind spot at the feet (drawn by us, not to scale).</figcaption></figure>
<div class="eq"><i>L</i><sub>total</sub> = <i>L</i><sub>height</sub> + <i>λ</i><sub>edge</sub> · <i>L</i><sub>edge</sub> &nbsp;&nbsp;&nbsp; <i>L</i><sub>height</sub> = ‖ <i>H</i><sub>out</sub> − <i>H</i><sub>true</sub> ‖<sub>1</sub></div>
<ul class="sym"><li><i>H</i><sub>out</sub>: the height map the network gives. <i>H</i><sub>true</sub>: the true map from the simulator. ‖ ‖<sub>1</sub>: the sum of the absolute differences over all cells.</li>
<li><i>L</i><sub>edge</sub>: a second error for a second output that marks the step edges. It is used only in training and keeps the edges sharp. <i>λ</i><sub>edge</sub>: its weight (value not stated in the paper).</li></ul>
<p>The paper reports a mean height error of 2.6 cm and about 11 ms per picture. Jiang et al. (12.1) built their repair network on this idea.</p>
<p><b>What, part 2.</b> The policy has one extra output: the step frequency <i>f</i>. A clock runs at this frequency and tells each leg where it is in its step cycle.</p>
<div class="eq"><i>ϕ</i><sub>t</sub> = ( <i>ϕ</i><sub>t−Δt</sub> + Δ<i>t</i> · <i>f</i><sub>t</sub> ) mod 1 &nbsp;&nbsp;&nbsp; right leg: <i>ϕ</i> + 0.5</div>
<ul class="sym"><li><i>ϕ</i>: the phase, a number from 0 to 1 that says how far the leg is in its step cycle. "mod 1" means: after 1 it starts again at 0.</li>
<li><i>f</i><sub>t</sub>: the step frequency the policy chose at time t, in cycles per second. Δ<i>t</i>: the time between two policy steps.</li>
<li>A penalty keeps <i>f</i> in a range; the paper names 0.7 to 1.3.</li></ul>
<p><b>Why.</b> With a fixed clock the robot must take a step at fixed times, even if the next step edge asks for a shorter or a longer step. With its own frequency it can wait or hurry.</p>
@@FREQ@@
<p><b>Reported.</b> A full-size humanoid (not a G1), Isaac Lab, 4096 robots. Real robot: 15 cm stairs forward, sideways and backward, 20 cm stairs, a 46 cm gap. No success rates in percent are given.</p>
<div class="box our"><b>For our G1 stair policy:</b> The blind strip in front of the feet is one of the two worst single errors in our stress test: 0 % when the 30 cm in front of the feet are not seen. This paper fixes it with a second sensor. That is a hardware and mapping change, <b>not in our training</b>. In training we take the other road: ADR includes a blind strip of 0 to 0.3 m, so the policy learns to live with it. Our new <code>GAIT=1</code> switch uses a clock with a fixed frequency of 0.8 Hz. A frequency chosen by the policy is <b>not in our training</b>. If the fixed clock turns out to fight with the step spacing on stairs, this is the next thing to try: one more action output and the clock update above.</div>

<h4 id="r7">12.7 A foothold planner as guide, and LoRA to merge speed experts (FastStair) <span class="tag">Liu et al., 2601.10365</span></h4>
<p><b>What, part 1.</b> During training, a classic planner (not a neural network) computes for every robot where the next foot should land. It uses a simple model of balance and avoids steep places such as step edges. The policy gets a reward for bringing its swing foot to that place.</p>
<div class="eq"><i>r</i><sub>foot</sub> = exp( −10 · ‖ <i>p</i><sub>f</sub> − <i>p</i><sub>f</sub><sup>d</sup> ‖ )</div>
<ul class="sym"><li><i>p</i><sub>f</sub>: where the swing foot is now. <i>p</i><sub>f</sub><sup>d</sup>: where the planner wants it at this moment, on a smooth curve from lift-off over the highest point to the landing place.</li>
<li>‖ ‖: the distance between the two, in metres. The reward is 1 when they agree and about 0.37 when they are 10 cm apart.</li></ul>
<p><b>Why.</b> Without a guide, the policy finds good footholds only by trial and error, and many trials end in a fall. The planner shows safe footholds from the first iteration. On the robot the planner is not used; the policy has learned where to step. The planner checks many candidate footholds at once on the GPU and needs about 4 ms for 4096 robots.</p>
<p><b>What, part 2.</b> One policy trained on all speeds at once drifted to middle speeds. So the stage 1 policy is copied into two experts, one for slow and one for fast walking. Then both are put into one network and tuned together with LoRA.</p>
<figure>@@FAST@@<figcaption>The three stages (drawn by us). A fixed rule picks the expert: the fast one above 0.8 m/s.</figcaption></figure>
<div class="eq"><i>W</i> = <i>W</i><sub>0</sub> + <i>B</i> · <i>A</i></div>
<ul class="sym"><li>This is the general form of LoRA (low-rank adaptation). The paper does not print the formula or the rank.</li>
<li><i>W</i><sub>0</sub>: a weight table of the trained network. It stays fixed. <i>B</i> · <i>A</i>: a small correction made of two thin tables. Only they are trained.</li>
<li>So the experts keep what they learned, and a small number of new weights smooths the change between them.</li></ul>
<p><b>Reported.</b> A full-size humanoid (not a G1), Isaac Lab, 4096 robots. Stairs at up to 1.65 m/s; 33 steps of 17 cm in 12 s. The final policy follows the planner's footholds less exactly than the stage 1 policy. The paper calls this a trade of safety for speed.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> We do not need speed: our commands are 0.5 to 0.8 m/s, and one posture run tests 0.25 to 0.45 m/s. The useful part for us is the foothold guide. It attacks the same problem as the edge penalty of 12.1 from the other side: 12.1 says "not there", the planner says "here". It is the larger change of the two, because a planner must run for all 2048 robots at every step. We used small adapters of the LoRA kind before, inside the frozen SONIC model, and they never beat SONIC alone (see the <a href="index.html">Summary</a>). In FastStair LoRA does a different job: it joins two policies that already work.</div>

<h3>Gait and posture</h3>

<h4 id="r8">12.8 A reference gait as reward, and a body-speed estimator (PRIOR) <span class="tag">Han et al., 2603.18979</span></h4>
<p><b>What.</b> A gait generator gives, for every moment of the step cycle, the joint angles of a normal human-like walk and which foot should be on the ground. It is not a neural network. It reads recorded human walking cycles, fitted to the robot, and blends between a slow and a fast cycle by the commanded speed. The policy is paid for staying close to this reference. The policy never sees the reference as input.</p>
<div class="eq"><i>ϕ</i><sub>t+1</sub> = ( <i>ϕ</i><sub>t</sub> + Δ<i>t</i> / <i>T</i> ) mod 1 &nbsp;&nbsp;&nbsp; <i>θ</i><sup>d</sup>(<i>ϕ</i>) = (1 − <i>α</i>) · <i>θ</i><sup>slow</sup>(<i>ϕ</i>) + <i>α</i> · <i>θ</i><sup>fast</sup>(<i>ϕ</i>)<br>
<i>r</i><sub>gait</sub> = Σ<sub>i</sub> <i>w</i><sub>i</sub> · exp( −<i>λ</i><sub>i</sub> · <i>e</i><sub>i</sub> )</div>
<ul class="sym"><li><i>ϕ</i>: the phase of the step cycle, from 0 to 1. <i>T</i>: the time of one cycle. Δ<i>t</i>: the time step.</li>
<li><i>θ</i><sup>d</sup>(<i>ϕ</i>): the reference joint angles at phase <i>ϕ</i>. <i>θ</i><sup>slow</sup>, <i>θ</i><sup>fast</sup>: the recorded slow and fast cycle. <i>α</i>: a number from 0 to 1 that grows with the commanded speed.</li>
<li><i>e</i><sub>i</sub>: an error, for example the squared difference between the joint angles and the reference. <i>w</i><sub>i</sub>: its weight (0.10 for joint angles, 0.05 each for body speed, joint motion and ankles). <i>λ</i><sub>i</sub>: how sharp the bell is (values not stated in the paper).</li>
<li>The generator also gives a contact signal per foot. The share of the cycle a foot is on the ground depends on the speed.</li></ul>
<p><b>Why.</b> Without any gait reward, a policy often finds an odd but working walk: shuffling, hopping, one leg leading. A reference pulls it toward a normal alternating walk. Because it is only a reward, the policy can still leave the reference when the stair needs it.</p>
@@CLOCK@@
<p><b>The body-speed estimator.</b> The real robot cannot measure its body speed. A small memory network (a GRU) reads the last 10 sensor readings and the last 2 depth pictures. It is trained to give three things: the body speed, the next sensor reading, and the height map around the robot. The true values come from the simulator.</p>
<div class="eq"><i>L</i> = MSE(<i>v̂</i>, <i>v</i>) + MSE(<i>ô</i><sub>t+1</sub>, <i>o</i><sub>t+1</sub>) + MSE(<i>m̂</i>, <i>m</i>)</div>
<ul class="sym"><li>MSE: mean squared error. A hat marks the estimate; without hat it is the true value.</li>
<li><i>v</i>: body speed. <i>o</i><sub>t+1</sub>: the next sensor reading. <i>m</i>: the height map.</li></ul>
<p><b>Reported, and a caution.</b> A 23-joint humanoid (not a G1), Isaac Lab, 1024 robots, simulation only. The full method reaches 100 % on its stair tests. But in the paper's own table the version without the reference gait also reaches 100 % and the same stair level. Only the total reward is lower. So the paper does not show that the reference gait is needed to climb. Its effect on how the walk looks is not measured in numbers.</p>
<div class="box our"><b>For our G1 stair policy:</b> This is the same idea as our new <code>GAIT=1</code> switch, which is being tested now. Ours is simpler. The policy gets the clock as input (sin and cos of the phase, at 0.8 Hz). The reward is the share of feet whose contact matches the clock. A foot should be on the ground for 55 % of the cycle. The clock stops when the command is "stand still". We use no reference joint angles and no human data: these are <b>not in our training</b>. For posture we test hand-written terms in their place (normal pose, stand tall, joint load, joint acceleration). There are no results yet for either. A body-speed estimator is <b>not in our training</b>. Run R removes the body speed and gives 5 past readings, with no extra network.</div>

<h4 id="r9">12.9 Adversarial motion prior (AMP), used only where it helps <span class="tag">Wu et al., 2604.19102</span></h4>
<p><b>What.</b> AMP (Peng et al. 2021) is a way to make a robot move like recorded human motion without copying one clip frame by frame. A second network, the discriminator, is a judge. It looks at one step of motion (the state now and the state after) and gives a score <i>D</i>. It is trained to say +1 for human data and −1 for the robot. The policy gets a reward when the judge takes its motion for human data.</p>
<div class="eq">judge: &nbsp; <i>L</i><sub>D</sub> = E<sub>robot</sub>[ (<i>D</i> + 1)² ] + E<sub>human</sub>[ (<i>D</i> − 1)² ] + <i>λ</i> · E<sub>human</sub>[ ‖∇<i>D</i>‖² ]<br>
policy: &nbsp; <i>r</i><sub>AMP</sub> = <i>α</i> · max( 0, 1 − ¼ · (<i>D</i> − 1)² ) &nbsp;&nbsp;&nbsp; <i>r</i> = (1 − <i>β</i>) · <i>r</i><sub>AMP</sub> + <i>β</i> · <i>r</i><sub>task</sub></div>
<ul class="sym"><li><i>D</i>: the score of the judge for one step of motion.</li>
<li><i>L</i><sub>D</sub>: the number the judge makes small. First part: robot motion should get −1. Second part: human motion should get +1.</li>
<li>‖∇<i>D</i>‖²: how fast the score changes when the motion changes a little. The third part keeps this small, so the judge stays smooth and the policy gets a useful signal. <i>λ</i> = 10.</li>
<li><i>r</i><sub>AMP</sub>: the style reward. It is 0 when <i>D</i> = −1 and reaches its top, <i>α</i>, when <i>D</i> = +1.</li>
<li><i>r</i><sub>task</sub>: the normal reward (follow the command, do not fall). <i>β</i>: how the two are mixed.</li></ul>
@@AMP@@
<p><b>Why "selective".</b> The human data in this paper covers walking. For running and jumping the joints must move further than in the data. The judge would then punish exactly the moves that are needed. So the paper switches AMP on per gait:</p>
<div class="tw"><table><tr><th>Gait</th><th><i>α</i> (size of style reward)</th><th><i>β</i> (share of task reward)</th></tr>
<tr><td>Walking, stair climbing</td><td>0.3</td><td>0.8</td></tr><tr><td>Goose step</td><td>0.6</td><td>0.7</td></tr><tr><td>Running, jumping</td><td>0 (AMP off)</td><td>1.0</td></tr></table></div>
<p><b>Reported, and a caution.</b> A small two-legged robot with 12 joints (not a G1, no arms), Isaac Gym. Stairs: 85 % ("estimated" in the paper). The paper says selective AMP is better than AMP for all gaits, but it prints no numbers for AMP on all gaits. The switch is a fixed setting per gait, not something the robot decides.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> We have no judge network and no human motion data in the from-scratch runs. Two papers in part 11 use AMP on stairs (this one and Jiang et al., 12.1), so it is a known way to get a normal-looking walk. Our problem it would target is posture: long training drifted into a squat (part 7). We first test the cheaper way: the hand-written posture terms and the gait clock. If they fail, AMP is the next step. It needs human stair-walking clips fitted to the G1, and a second network that trains next to the policy.</div>

<h4 id="r10">12.10 Motion generation and motion tracking <span class="tag">Zhang et al., 2604.17335</span></h4>
<p><b>What.</b> Two networks. The <b>generator</b> is a diffusion model. It looks at the ground ahead and the wanted direction and writes a short plan of whole-body motion. The <b>tracker</b> is a policy that follows such a plan with the real joints, and keeps the balance.</p>
<p><b>A diffusion model in one sentence.</b> It starts from random noise and cleans it step by step until a believable motion is left. It has learned what "believable" is from human motion data. Here that is about one hour of data, grown from about five minutes of clips by changing obstacle heights.</p>
<figure>@@GEN@@<figcaption>Blue: the plan the tracker follows now. Each plan has 25 frames. Only its first half is used before the next plan arrives. The plans overlap (drawn by us from the numbers in the paper). So the robot can change its mind every quarter of a second.</figcaption></figure>
<p><b>The tracker reward.</b> The tracker is paid for being close to the plan. One of its terms, as an example:</p>
<div class="eq"><i>r</i><sub>joint</sub> = 2.5 · exp( −2 · Σ<sub>i</sub> 0.25 · (<i>q</i><sub>i</sub> − <i>q</i><sub>i</sub>*)² )</div>
<ul class="sym"><li><i>q</i><sub>i</sub>: angle of joint i now. <i>q</i><sub>i</sub>*: its angle in the plan. Σ<sub>i</sub>: sum over the 23 joints the policy controls.</li>
<li>There are more terms of the same form for body position, body speed and the positions of hands and feet.</li>
<li>The loss that trains the generator is not printed in the paper.</li></ul>
<p><b>Why.</b> The posture comes from human data, so the robot climbs upright. And the plan depends on the ground, so one system does boxes, stairs and vaulting. First the tracker learns on the recorded clips. Then it is tuned on plans from the generator, which stays fixed.</p>
<p><b>Reported.</b> Unitree G1 with a LiDAR height map, Isaac Lab. Stairs with 25 cm steps in simulation: 98.6 % with the generator, 11.4 % with the tracker alone on a fixed clip. The authors name one limit: the system depends on the LiDAR map, and a bad map hurts it.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> Our from-scratch policy has no reference motion at all. Our earlier line of work is close to the tracker half: SONIC is a pretrained motion tracker, and nothing we built on it climbed a 17.9 cm stair (see the <a href="sonic.html">tests on the pretrained model</a>). This paper says what was missing there: a generator that makes a new stair motion for the stair in front of the robot, and a tracker tuned on those motions. It is the largest change on this page: human stair data, a diffusion model, and a second computer on the robot to run it. The warning about bad maps also holds for us.</div>

<h3>Switching errors on step by step</h3>

<h4 id="r11">12.11 Performance-gated randomisation <span class="tag">Ai et al., 2505.05753, appendix A.2</span></h4>
<p><b>What.</b> Every robot in the simulator has its own coefficient <i>c</i> between 0 and 1. All randomisation ranges (motor strength, friction, added mass, sensor noise, pushes and more) are multiplied by <i>c</i>. In this paper the penalty weights of the reward are multiplied by <i>c</i> too.</p>
<div class="eq">after a good episode: <i>c</i> ← <i>c</i> + 0.01 &nbsp;&nbsp;&nbsp; else: <i>c</i> ← <i>c</i> − 0.01 &nbsp;&nbsp;&nbsp; 0 ≤ <i>c</i> ≤ 1<br>
range in use = <i>c</i> · full range</div>
<ul class="sym"><li>Good episode: the robot did not fall, and its mean error in following the commanded speed was below 0.4 m/s.</li>
<li><i>c</i> = 0: a clean simulator. <i>c</i> = 1: the full ranges of the paper's table.</li>
<li>The start value is not stated in so many words; the text says the ranges grow from 0.</li></ul>
<p><b>Why.</b> Full randomisation from the start can make the task too hard to learn. A fixed time ramp does not know if the robot is ready. Here each robot gets exactly as much error as it can handle. The paper trains about a thousand different robot bodies with one setting; a slow body simply stays at a lower <i>c</i> for longer.</p>
@@GATE@@
<div class="box our"><b>For our G1 stair policy:</b> We have this idea already, in two forms (part 8). Our <b>success gate</b> is the closest: one scale <i>s</i> for all errors, moved up or down by flat-ground success. The differences: ours is one number for all 2048 robots, theirs is one per robot. Ours moves by 0.004 per iteration with a hold zone between 0.75 and 0.85, theirs by 0.01 per episode with no hold zone. Our <b>ADR</b> goes one step further than the paper: one range per error (five errors), tested by edge testers, widened or narrowed by relative success (0.9 and 0.7). A coefficient per robot is <b>not in our training</b>. It would be a small change. One point to copy with care: they also scale the reward penalties with <i>c</i>. We keep the reward fixed.</div>

<h4 id="r12">12.12 Actuator curriculum: start stiff, end real <span class="tag">Chakraborty et al., 2609.09492</span></h4>
<p><b>What.</b> Training starts with joints that are stiffer than the real ones. While the robot learns, the stiffness moves to the value measured on the real motors.</p>
<p><b>Why.</b> Some tasks are "narrow": almost every random try ends in a fall within a moment. The paper speaks of tasks where "most exploration trajectories terminate before producing useful gradient signal". The robot never stays up long enough to learn anything. With stiff joints the body follows the commands more exactly, more tries survive, and learning can start. Then the help is taken away slowly.</p>
<div class="eq"><i>K</i>(<i>t</i>) = <i>K</i><sub>0</sub> + <i>β</i>(<i>t</i>) · (<i>K</i>* − <i>K</i><sub>0</sub>) &nbsp;&nbsp;&nbsp; <i>β</i>(<i>t</i>) = clip( (<i>L̄</i> − <i>L</i><sub>min</sub>) / (<i>L</i><sub>max</sub> − <i>L</i><sub>min</sub>), 0, 1 )<br>
<i>B</i><sub>i</sub> = 2 · √( <i>K</i> · <i>M</i><sub>i</sub> )</div>
<ul class="sym"><li><i>K</i>: joint stiffness, the "spring" of the joint controller: how hard the motor pulls toward the target angle. <i>K</i><sub>0</sub> = 60: start. <i>K</i>* = 40: the value identified on the real robot.</li>
<li><i>β</i>: progress, from 0 to 1. <i>L̄</i>: the mean length of the last episodes, as a running average. <i>L</i><sub>min</sub> = 0 and <i>L</i><sub>max</sub> = 1000 steps.</li>
<li><i>B</i><sub>i</sub>: damping of joint i, the "brake" of the controller. <i>M</i><sub>i</sub>: the inertia the joint has to move. This formula keeps each joint from swinging past its target.</li>
<li>So progress is not set by the clock. It is set by how long the robot survives.</li></ul>
@@ACT@@
<p><b>Reported.</b> A four-legged robot (Spot) that learns a handstand on its front legs, Isaac Lab, 4096 robots, 10 seeds. Mean episode length with the curriculum 975 steps, without it about 385. The authors name the limits: one task, one stiffness value for all joints, and settings chosen by hand.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> We train with the stock joint gains of the G1 model from the first iteration. Is our task "narrow" in the paper's sense? Partly. Runs X3 and X4, with all robot errors at full strength from the start, learned almost nothing (6 % up, 0 % on flat ground). We solved that from the other side: clean simulator first, errors later (ramp, gate, ADR). The paper's lesson for us is the trigger: move the difficulty by how long the robots survive, not by the clock. A stiffness curriculum would be a small code change. But we have no identified stiffness for the real G1 yet, just as we have no measured motor delay. Without the real target value there is nothing to anneal to.</div>

<h3>When the map is wrong, and body speed</h3>

<h4 id="r13">12.13 A vision policy and a blind policy side by side (VB-Com) <span class="tag">Ren et al., 2502.14814</span></h4>
<p><b>What.</b> Two policies are trained. The vision policy gets the height map. The blind policy gets only the joint sensors. On the robot both are ready at every step. Two small networks, the return estimators, guess for each policy how much reward it would collect in the near future. The robot uses the vision policy only while its guess is the better one.</p>
<div class="eq">act with the vision policy if &nbsp; <i>Ĝ</i><sub>v</sub> &gt; <i>Ĝ</i><sub>b</sub> &gt; <i>G</i><sub>th</sub> , &nbsp; else act with the blind policy<br>
<i>G</i><sub>th</sub> = (mean of the last 5 values of <i>Ĝ</i><sub>b</sub>) − <i>α</i></div>
<ul class="sym"><li><i>Ĝ</i><sub>v</sub>, <i>Ĝ</i><sub>b</sub>: the guessed return (sum of future reward) of the vision policy and of the blind policy. Both guesses use only the history of the joint sensors, not the map.</li>
<li><i>G</i><sub>th</sub>: a threshold. If the blind guess suddenly drops below its own recent mean by more than <i>α</i>, the robot is in trouble, and the blind policy takes over.</li>
<li><i>α</i>: a setting. The paper recommends a value below 1.0 and reports its best result with 0.5.</li>
<li>No switch is made while the joints move fast.</li></ul>
<p><b>Why.</b> A vision policy trusts its map. When the map is wrong (a glass wall, a moved object, a dead sensor) it walks into things. A blind policy is slower and bumps into steps, but it does not depend on the map. The body notices a wrong map first: the feet hit something that the map did not show, and the sensor history stops fitting the vision policy's guess.</p>
@@VB@@
<p><b>Reported.</b> Unitree G1 and H1. In simulation with the whole map wrong: 84.8 % of the goals reached with VB-Com, 48.7 % with the vision policy alone. Without the threshold <i>G</i><sub>th</sub>: 48.5 %. Real-robot results are shown as pictures and plots, not as success rates.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> We train one policy that always reads the height scan. Our way to deal with a wrong map is to train with map errors (ADR: old grid, missing cells, blind strip, placement error). VB-Com is the fallback for errors that are too large to train through. The stress test gives the reason to keep it in mind: with a blind strip of 30 cm the reference policy climbed 0 %. A blind policy that climbs stairs would have to exist first. The low-level SONIC model can serve as the blind walker on flat ground, but it does not climb our stairs. Cost: a second policy, two estimators, and the switching rule.</div>

<h4 id="r14">12.14 World model reconstruction with a gradient stop (WMR) <span class="tag">Sun et al., 2502.16230</span></h4>
<p><b>What.</b> An estimator network reads the noisy history of the joint sensors and rebuilds the things the robot cannot measure: body speed, which feet are on the ground, friction, payload, joint stiffness and more. The policy gets only this rebuilt state as input. The robot in this paper is blind: it has no height map.</p>
<p><b>The gradient stop.</b> Estimator and policy are trained at the same time, but each by its own error. The error of the policy is not allowed to flow back into the estimator. In training software this is one line ("detach").</p>
<figure>@@WMR@@<figcaption>The estimator learns only from the reconstruction loss (drawn by us).</figcaption></figure>
<div class="eq"><i>L</i><sub>recon</sub> = 1.0 · <i>L</i><sub>MSE</sub> + 0.3 · <i>L</i><sub>BCE</sub> + 0.005 · <i>L</i><sub>L1</sub></div>
<ul class="sym"><li><i>L</i><sub>recon</sub>: the error that trains the estimator.</li>
<li><i>L</i><sub>MSE</sub>: mean squared error for values on a scale, such as body speed or friction.</li>
<li><i>L</i><sub>BCE</sub>: error for yes-or-no values, such as "is the left foot on the ground".</li>
<li><i>L</i><sub>L1</sub>: a small extra term that keeps the inner values of the estimator small.</li></ul>
<p><b>Why the stop.</b> Without it, two errors pull on the estimator: "rebuild the true state" and "give whatever makes the policy's reward go up". The estimator then drifts away from the true state. The paper reports that the stop made the reconstruction about 40 % more exact.</p>
<p><b>Reported.</b> Unitree G1, Isaac Lab, 4096 robots. Outdoor tests over one week, longest single walk about 3.2 km, stairs included. The authors name the limit: the robot cannot sense the shape of the ground.</p>
<div class="box our"><b>For our G1 stair policy:</b> <b>Not in our training.</b> In the planned run R the policy loses the body speed and gets its last 5 sensor readings (<code>NO_LINVEL</code>, <code>OBS_HIST=5</code>). The policy must then work out its speed inside its own network. Nothing checks if it does. Our stress test showed that the reference policy breaks when the body speed is missing. WMR and the estimator of 12.8 are the explicit way: a separate network trained to give the speed, with the true speed from the simulator as target. If run R does not recover what X1 lost (84 % up with a few robot errors, against 96 to 99 % for the reference), an estimator with a gradient stop is the next thing to add. It needs no new sensor.</div>

<h3 id="rcmp">Comparison</h3>
<p>Cost means: how much work it is to add the method to our setup (one policy, PPO in mjlab, height scan). <b>Small:</b> a new reward term or a schedule in the task file. <b>Medium:</b> a new network or a change of the policy inputs. <b>Large:</b> new data, a new sensor, or a second training stage.</p>
<div class="tw"><table><tr><th>Technique</th><th>What it needs</th><th>Cost for us</th><th>Which of our problems it targets</th></tr>
<tr><td><a href="#r1">12.1</a> Unsafe stepping penalty</td><td>height grid under each foot, foot speed</td><td>small</td><td>shin and toe knocks on step edges</td></tr>
<tr><td><a href="#r1">12.1</a> LiDAR map repair</td><td>a repair network in the mapping software, trained on simulated LiDAR</td><td>large</td><td>blind strip, missing cells</td></tr>
<tr><td><a href="#r2">12.2</a> Foothold patches</td><td>a small foothold network, new policy input</td><td>medium</td><td>narrow long stair (side cells), training speed</td></tr>
<tr><td><a href="#r2">12.2</a> Helper force</td><td>a force on the torso tied to the stair level</td><td>small</td><td>learning high steps early</td></tr>
<tr><td><a href="#r3">12.3</a> Stair geometry input</td><td>an estimator for step height, depth and yaw; regular stairs</td><td>large</td><td>noisy map, narrow long stair</td></tr>
<tr><td><a href="#r4">12.4</a> GLAD encoder</td><td>a new terrain encoder inside the policy</td><td>medium</td><td>reacting to map cells that do not matter</td></tr>
<tr><td><a href="#r5">12.5</a> Teacher and student</td><td>a good teacher (we have V), a second training stage</td><td>large</td><td>learning with poor inputs (runs X3, X4)</td></tr>
<tr><td><a href="#r6">12.6</a> Under-body map</td><td>a second depth camera and a repair network</td><td>large</td><td>blind strip in front of the feet</td></tr>
<tr><td><a href="#r6">12.6</a> Learned step frequency</td><td>one more action output, a clock</td><td>small</td><td>a fixed gait clock that does not fit the steps</td></tr>
<tr><td><a href="#r7">12.7</a> Foothold planner guide</td><td>a planner for 2048 robots at every step</td><td>large</td><td>feet landing on edges</td></tr>
<tr><td><a href="#r7">12.7</a> LoRA speed experts</td><td>two trained experts</td><td>medium</td><td>none now (we do not need speed)</td></tr>
<tr><td><a href="#r8">12.8</a> Reference gait reward</td><td>human walking cycles fitted to the G1</td><td>medium</td><td>odd gait, posture. Our <code>GAIT=1</code> clock is the small version, being tested</td></tr>
<tr><td><a href="#r8">12.8</a>, <a href="#r14">12.14</a> Speed estimator, gradient stop</td><td>an estimator network next to the policy</td><td>medium</td><td>missing body speed</td></tr>
<tr><td><a href="#r9">12.9</a> AMP</td><td>human stair clips fitted to the G1, a judge network</td><td>large</td><td>squat after long training, posture</td></tr>
<tr><td><a href="#r10">12.10</a> Motion generation and tracking</td><td>human data, a diffusion model, a tracker, more computing power on the robot</td><td>large</td><td>upright posture on stairs</td></tr>
<tr><td><a href="#r11">12.11</a> Coefficient per robot</td><td>one number per robot</td><td>small</td><td>errors switched on too early. Our gate and ADR already do this job</td></tr>
<tr><td><a href="#r12">12.12</a> Actuator curriculum</td><td>the real stiffness of the G1 joints, measured</td><td>small, after the measurement</td><td>tasks too hard to start; motor model</td></tr>
<tr><td><a href="#r13">12.13</a> Vision and blind policy</td><td>a blind policy that climbs stairs, two return estimators</td><td>large</td><td>map errors too large to train through</td></tr></table></div>
<p class="nt">The cost column is our own estimate. Nothing in part 12 was run by us. The papers test their methods against their own baselines, most in the Isaac simulators, and most are preprints.</p>
<script>
(function(){
var mq=window.matchMedia?window.matchMedia('(prefers-reduced-motion: reduce)'):{matches:false};
function A(e,k,v){e.setAttribute(k,v)}
function Q(r,s){return r.querySelector(s)}
function T(r,s,t){Q(r,s).textContent=t}
function cl(x,a,b){return x<a?a:x>b?b:x}
function fr(x){return x-Math.floor(x)}
function TW(id,o){
  var root=document.getElementById(id);if(!root)return;
  var sl=Q(root,'input'),bt=Q(root,'button'),playing=false,vis=!('IntersectionObserver' in window),raf=0,last=0,dir=1,mn=+sl.min,mx=+sl.max;
  function draw(){o.draw(+sl.value,root)}
  function frame(ts){
    raf=0;if(!playing||!vis||mq.matches)return;
    var dt=Math.min((ts-last)/1000,0.1);last=ts;
    if(o.tick){o.tick(dt,+sl.value,root)}
    else{var v=+sl.value+dir*dt*(mx-mn)/o.period;
      if(o.loop){if(v>mx)v=mn+(v-mx)}else{if(v>mx){v=mx;dir=-1}if(v<mn){v=mn;dir=1}}
      sl.value=v;draw()}
    raf=requestAnimationFrame(frame);
  }
  function go(){if(playing&&vis&&!raf&&!mq.matches){last=performance.now();raf=requestAnimationFrame(frame)}}
  function setPlay(p){playing=p&&!mq.matches;bt.textContent=playing?'Pause':'Play';bt.hidden=mq.matches;go()}
  bt.addEventListener('click',function(){setPlay(!playing)});
  sl.addEventListener('input',function(){if(!o.tick)setPlay(false);draw()});
  if('IntersectionObserver' in window){new IntersectionObserver(function(es){vis=es[es.length-1].isIntersecting;go()},{threshold:0.2}).observe(root)}
  var onmq=function(){setPlay(!mq.matches);draw()};
  if(mq.addEventListener)mq.addEventListener('change',onmq);else if(mq.addListener)mq.addListener(onmq);
  draw();setPlay(true);
}
TW('dyn-step',{period:7,draw:function(v,r){
  var up=v>300,ris=up?0:cl(1-(300-v)/40,0,1),c=v-55,ed=(up&&c<300)?(300-c)/55:0;
  A(Q(r,'.ft'),'transform','translate('+v.toFixed(1)+','+(up?180:260)+')');
  A(Q(r,'.fh'),'class','fh '+(ed>0?'fbad':(ris>0?'fm':'fok')));
  A(Q(r,'.m1'),'width',(150*ris).toFixed(1));A(Q(r,'.m2'),'width',(150*ed).toFixed(1));
  A(Q(r,'.z1'),'opacity',ris>0?0.45:0.12);
  T(r,'.s1',!up?(ris>0?'The foot moves toward the riser and is closer than d_unsafe: penalty.':'Foot far from the riser: no penalty. (It has not climbed yet.)')
    :(ed>0?'The step edge is under the front half of the foot: penalty.':(v-110<300?'The edge is under the back half of the foot: no penalty from this term.':'The whole foot is on the step: no penalty.')));
  var cm=Math.abs(v-300)/5;
  T(r,'output','toe '+cm.toFixed(0)+' cm '+(up?'past the step edge':'before the riser'));
}});
TW('dyn-fpm',{period:4,loop:1,draw:function(p,r){
  A(Q(r,'.bg'),'transform','translate('+(-160*fr(p)).toFixed(1)+',0)');
  [['.pl','.dl',fr(p),8],['.pr','.dr',fr(p+0.5),12]].forEach(function(a){
    var col=cl(Math.round(16+(0.40-0.5*a[2])/0.05),3,29),x=36+(col-3)*16,y=40+(a[3]-3)*16;
    A(Q(r,a[0]),'x',x);A(Q(r,a[0]),'y',y);A(Q(r,a[1]),'cx',x+56);A(Q(r,a[1]),'cy',y+56);});
  T(r,'output','the policy reads 2 patches of 49 cells = 98 heights, not 693');
}});
(function(){var ph=0.15;
  function d(v,r){var a=2*Math.PI*ph;
    [['.h1',150,0],['.h2',450,Math.PI]].forEach(function(h){var e=Q(r,h[0]);
      A(e,'x2',(h[1]+52*Math.sin(a+h[2])).toFixed(1));A(e,'y2',(125-52*Math.cos(a+h[2])).toFixed(1));});
    T(r,'output','f = '+v.toFixed(2)+' cycles per second, one step cycle takes '+(1/v).toFixed(2)+' s');}
  TW('dyn-freq',{tick:function(dt,v,r){ph=fr(ph+dt*v);d(v,r)},draw:d});
})();
TW('dyn-clock',{period:3,loop:1,draw:function(p,r){
  p=fr(p);A(Q(r,'.cu'),'transform','translate('+(460*p).toFixed(1)+',0)');
  var ls=p<0.55,rs=fr(p+0.5)<0.55;
  var ll=ls?0:22*Math.sin(Math.PI*(p-0.55)/0.45),rl=rs?0:22*Math.sin(Math.PI*(p-0.05)/0.45);
  A(Q(r,'.fl'),'y',(226-ll).toFixed(1));A(Q(r,'.fr'),'y',(226-rl).toFixed(1));
  T(r,'.ck','sin = '+Math.sin(2*Math.PI*p).toFixed(2)+' · cos = '+Math.cos(2*Math.PI*p).toFixed(2)+' · clock says: '+((ls&&rs)?'both feet down':(ls?'left down, right in the air':'right down, left in the air')));
  T(r,'output','phase '+p.toFixed(2)+' = '+(p/0.8).toFixed(2)+' s into a cycle of 1.25 s');
}});
TW('dyn-amp',{period:7,draw:function(D,r){var rw=Math.max(0,1-0.25*(D-1)*(D-1));
  A(Q(r,'.mk'),'cx',(60+(D+2)*100).toFixed(1));A(Q(r,'.mk'),'cy',(240-180*rw).toFixed(1));
  T(r,'output','D = '+D.toFixed(2)+', reward = '+rw.toFixed(2));
}});
(function(){var N=260,c=0,arr=[],seed=7,acc=0,ok=true;
  function rnd(){seed=(seed*1664525+1013904223)%4294967296;return seed/4294967296}
  function ep(s){var p=cl(s+0.45-0.9*c,0.03,0.97);ok=rnd()<p;c=cl(c+(ok?0.01:-0.01),0,1);arr.push(c);if(arr.length>N)arr.shift()}
  function show(s,r){var pts='';for(var i=0;i<arr.length;i++)pts+=(50+2*i)+','+(250-200*arr[i]).toFixed(1)+' ';
    A(Q(r,'.gl'),'points',pts||'50,250');
    T(r,'.gt',arr.length?('last episode: '+(ok?'good, c + 0.01':'fall or poor tracking, c − 0.01')):' ');
    T(r,'output','skill '+s.toFixed(2)+', coefficient c = '+c.toFixed(2));}
  TW('dyn-gate',{tick:function(dt,s,r){acc+=dt*30;while(acc>=1){acc-=1;ep(s)}show(s,r)},
    draw:function(s,r){if(mq.matches){c=0;arr=[];seed=7;for(var i=0;i<N;i++)ep(s)}show(s,r)}});
})();
TW('dyn-act',{period:8,draw:function(L,r){var b=cl(L/1000,0,1),K=60+b*(40-60);
  A(Q(r,'.am'),'cx',(70+0.49*L).toFixed(1));A(Q(r,'.am'),'cy',(250-(K-35)/30*200).toFixed(1));
  T(r,'output','mean episode length '+L.toFixed(0)+' steps: β = '+b.toFixed(2)+', K = '+K.toFixed(1));
}});
TW('dyn-vb',{period:8,draw:function(x,r){var f=x/100,gv=9.5-8*f,v=gv>6;
  var cs=r.querySelectorAll('.vc');for(var i=0;i<cs.length;i++)A(cs[i],'class','vc '+((+cs[i].getAttribute('data-k')<f*cs.length)?'fb':'fm0'));
  A(Q(r,'.gv'),'width',(26*gv).toFixed(1));
  A(Q(r,'.pv'),'class','pv '+(v?'bxa':'bx dim'));A(Q(r,'.pb'),'class','pb '+(v?'bx dim':'bxb'));
  T(r,'.vs',v?'Ĝ_v is above Ĝ_b: the vision policy acts':'Ĝ_v is no longer above Ĝ_b: the blind policy acts');
  T(r,'output',x.toFixed(0)+' % of the map cells are wrong');
}});
})();
</script>"""
for k, v in {
    "@@STEP@@": dyn("dyn-step", r_step(), "Illustration, not measured data. Move the slider: it sets where the foot comes down. The riser term grows as the foot gets close to the riser. The edge term is on when the edge is under the front half of the foot. Sizes are made up; the paper gives no values for the thresholds.", "Where the foot lands", 190, 480, 230),
    "@@REPAIR@@": r_repair,
    "@@FPM@@": dyn("dyn-fpm", r_fpm(), "Illustration, not measured data. Lines: step edges. Circle with arrow: the robot. Blue and orange squares: the 7 × 7 patches at the two predicted footholds. The robot walks to the right, so the ground moves to the left under it. The two patches stay on the places where the feet will land, and jump ahead after each step. Patch positions snap to map cells, as in the paper. The foot motion is made up.", "Time in one stride", 0, 1, 0.1),
    "@@ASSIST@@": r_assist(),
    "@@GEOM@@": r_geom(), "@@GEOMCHAIN@@": r_geomchain, "@@GLAD@@": r_glad(), "@@RPL@@": r_rpl, "@@UNDER@@": r_under(),
    "@@FREQ@@": dyn("dyn-freq", r_freq(), "Illustration, not measured data. Each dial is the clock of one leg. The slider plays the part of the policy: it sets the frequency. The range 0.7 to 1.3 is the one named in the paper.", "Step frequency f", 0.7, 1.3, 1.0),
    "@@FAST@@": r_fast,
    "@@CLOCK@@": dyn("dyn-clock", r_clock(), "Illustration, not measured data. This is the clock of our own GAIT=1 switch: 0.8 cycles per second, each foot on the ground for 55 % of the cycle, the right foot half a cycle after the left. The policy sees sin and cos of the phase. Shown slower than real time. PRIOR uses the same kind of contact signal, plus reference joint angles.", "Phase ϕ", 0, 0.999, 0.26),
    "@@AMP@@": dyn("dyn-amp", r_amp(), "The reward curve, drawn from the formula in the paper with α = 1. Move the slider to change the judge's score D. The policy earns most when the judge takes its motion for human data.", "Score D of the judge", -2, 3, -1),
    "@@GEN@@": r_gen(),
    "@@GATE@@": dyn("dyn-gate", r_gate(), "Illustration, not measured data. The rule (± 0.01 per episode) is from the paper. The chance of a good episode is made up: it grows with the skill you set and falls as c grows. The coefficient settles where about half of the episodes are good. Raise the skill and c climbs to a new level.", "Skill of the policy", 0, 1, 0.6),
    "@@ACT@@": dyn("dyn-act", r_act(), "Drawn from the formula and the values in the paper (K₀ = 60, K* = 40, L from 0 to 1000). Move the slider: the longer the robots survive, the closer the stiffness is to the real value.", "Mean episode length", 0, 1000, 0),
    "@@VB@@": dyn("dyn-vb", r_vb(), "Illustration, not measured data. Move the slider to make more of the map wrong. The guess for the vision policy falls. When it is no longer above the guess for the blind policy, the blind policy takes over. The dashed line marks the blind guess. The numbers behind the bars are made up.", "Share of the map that is wrong", 0, 100, 0),
    "@@WMR@@": r_wmr(),
}.items():
    assert k in sec12, k
    sec12 = sec12.replace(k, v)

tech = """<style>
.eq{font-family:Georgia,"Times New Roman",serif;font-size:1.06rem;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--a);border-radius:6px;padding:10px 14px;margin:.9em 0;overflow-x:auto;line-height:1.9}
.eq i{font-style:italic} .sym{font-size:.93rem;margin:.3em 0 1em;padding-left:1.2em} .sym li{margin:.15em 0}
figure img{width:100%;height:auto;display:block;background:#fff;border-radius:6px}
.th{fill:var(--fg);font-size:15px;font-weight:600} .t1{fill:var(--fg);font-size:13.5px} .t2{fill:var(--mut);font-size:12.5px}
.bxb{fill:var(--bg);stroke:var(--b);stroke-width:2.5} .bxc{fill:var(--bg);stroke:var(--c);stroke-width:2.5}
.sc{stroke:var(--c);stroke-width:3;fill:none} .sb2{stroke:var(--b);stroke-width:3;fill:none}
.tag{display:inline-block;font-size:.78rem;font-weight:600;border-radius:10px;padding:1px 9px;margin-left:4px;border:1px solid var(--line);color:var(--mut)}
.toc{columns:2;font-size:.93rem;padding-left:1.2em} @media(max-width:560px){.toc{columns:1}}
.tw{overflow-x:auto}
</style>
<h1>Techniques: how the training works, and why</h1>
<p class="sub">Unitree G1 humanoid &middot; simulation only &middot; state of 12 December 2026</p>
<p>This page explains every method we use to train the G1 to walk stairs up and down, upright and facing forward. Each part says what the method is, why we use it, the math behind it, and what we found. Every symbol is explained where it first appears. The formulas are taken from our task file <code>stairs_goal_task_v5.py</code>. Nothing on this page was run on a real robot.</p>
<div class="box"><b>Words used on this page</b>
<ul class="sym"><li><b>Policy:</b> the small neural network that controls the robot. It reads sensor values and gives 29 joint targets.</li>
<li><b>Episode:</b> one try. It lasts 16 seconds or until the robot falls.</li>
<li><b>Iteration:</b> one round of training: all robots act for a short time, then the policy is updated once. Some charts call this a "training step".</li>
<li><b>Reward:</b> a number the robot gets every step. Training changes the policy so that the sum of rewards grows.</li>
<li><b>Seed:</b> the start value of the random numbers. Two runs with the same recipe and different seeds show if a result repeats.</li>
<li><b>Height grid:</b> a grid of ground heights around the robot. On a real robot it would come from a LiDAR or a camera.</li></ul></div>
<ol class="toc"><li><a href="#task">The task</a></li><li><a href="#ppo">PPO, the learning method</a></li><li><a href="#reward">The reward</a></li><li><a href="#term">When an episode ends early</a></li><li><a href="#curr">Terrain curriculum</a></li><li><a href="#strict">The strict check</a></li><li><a href="#results">Results so far</a></li><li><a href="#robust">Robustness and ADR</a></li><li><a href="#eng">Engineering</a></li><li><a href="#read">Further reading</a></li><li><a href="#recent">Recent papers 2025&ndash;2026</a></li><li><a href="#recent-tech">Techniques from recent papers</a></li></ol>

<h2 id="task">1. The task: reach a goal on the other side of a stair</h2>
<p><b>What.</b> Each robot stands on its own tile. It gets a goal point about 3.5 m away (<code>GOAL_R</code>), on the far side of the stair. It has 16 seconds. It counts as arrived when it is within 0.4 m of the goal (<code>ARRIVE</code>).</p>
<p><b>Why a goal and not only a speed command.</b> A stock task that only rewarded following a speed did not learn stairs (see <a href="scratch.html">Tests from scratch</a>). A goal gives a clear success signal: arrived or not.</p>
<p><b>The command.</b> The policy does not see the goal itself. It sees a command with two numbers: forward speed and turn rate. This is the same kind of command a path planner sends. With the switch <code>FACE=1</code> the command is:</p>
<div class="eq"><i>v</i><sub>x</sub> = <i>v</i><sub>goal</sub> · max(cos <i>e</i>, 0) · min(<i>d</i> / 0.5, 1) &nbsp;&nbsp;&nbsp; <i>ω</i> = clip(<i>e</i>, −1, 1)</div>
<ul class="sym"><li><i>v</i><sub>x</sub>: forward speed the robot is asked to walk, in m/s. Sideways speed is always zero.</li>
<li><i>v</i><sub>goal</sub>: the asked speed of this episode, drawn at random between 0.5 and 0.8 m/s (<code>SPEED_MIN</code>, <code>SPEED_MAX</code>).</li>
<li><i>e</i>: heading error, the angle between where the robot faces and where the goal is, in radians.</li>
<li><i>d</i>: distance to the goal in metres. The last factor slows the robot down in the last half metre.</li>
<li><i>ω</i>: asked turn rate in rad/s. clip(x, −1, 1) cuts x off at −1 and 1.</li>
<li>Inside 0.4 m of the goal the command is zero: stand still.</li></ul>
<p>So the robot is told: turn toward the goal, and walk forward only as far as you face it. It is never asked to walk backwards or sideways. Before this fix the robot climbed backwards (see the <a href="index.html">Summary</a>).</p>
<p><b>The ground.</b> Robots are spread over several kinds of tiles: flat ground, stairs down (<code>pyramid_stairs</code>), stairs up (<code>pyramid_stairs_inv</code>). With <code>ST_SHARE=0.5</code>, half of the robots stand on straight stairs shaped like real ones: narrow stairs with a drop or a kerb at the side, a short two-step stage stair, long flights of 9 to 17 steps, some with open risers (no vertical board between the steps). In the current recipe the steps are 2 to 24 cm high.</p>
<p><b>What the policy sees and does.</b> The figure shows the whole loop. One point matters for later: in the simulator the policy also gets the exact speed of its body. The real robot has no sensor for that.</p>
<figure>@@OVERVIEW@@<figcaption>The training loop. Blue box: the part that later runs on the robot. Orange dot: an input the real robot does not have. Green and orange boxes exist only in training. The reward and the critic are explained in parts 2 and 3.</figcaption></figure>

<h2 id="ppo">2. PPO, the learning method</h2>
<p><b>What.</b> PPO (Proximal Policy Optimization) is a standard method for this kind of training. We use the open library rsl_rl. It repeats two steps: let all 2048 robots act for a short time, then change the policy a little so that good actions become more likely.</p>
<p><b>Why "a little".</b> If the policy changes too much in one update, it can forget how to walk. PPO limits each change with a clip:</p>
<div class="eq"><i>L</i> = E[ min( <i>r</i><sub>t</sub> · <i>A</i><sub>t</sub> , clip(<i>r</i><sub>t</sub>, 1 − <i>ε</i>, 1 + <i>ε</i>) · <i>A</i><sub>t</sub> ) ]</div>
<ul class="sym"><li><i>L</i>: the number that the update makes as large as possible.</li>
<li>E[ ]: the average over all robots and time steps of the round.</li>
<li><i>r</i><sub>t</sub>: how much more likely the new policy makes the action taken at time t, compared with the old policy (new probability divided by old probability). It is 1 when nothing changed. It is not the reward.</li>
<li><i>A</i><sub>t</sub>: the advantage. It says how much better the action was than expected. Positive: better. Negative: worse.</li>
<li><i>ε</i>: a small number that sets how far <i>r</i><sub>t</sub> may move away from 1 in one update. We use the value of the stock setup.</li></ul>
<p><b>Where the advantage comes from.</b> A second network, the critic, guesses how much reward is still to come from a state. The advantage compares what really came with that guess (generalized advantage estimation, GAE):</p>
<div class="eq"><i>δ</i><sub>t</sub> = <i>R</i><sub>t</sub> + <i>γ</i> · <i>V</i>(<i>s</i><sub>t+1</sub>) − <i>V</i>(<i>s</i><sub>t</sub>) &nbsp;&nbsp;&nbsp; <i>A</i><sub>t</sub> = <i>δ</i><sub>t</sub> + (<i>γλ</i>) · <i>δ</i><sub>t+1</sub> + (<i>γλ</i>)² · <i>δ</i><sub>t+2</sub> + …</div>
<ul class="sym"><li><i>R</i><sub>t</sub>: the reward at step t.</li><li><i>V</i>(<i>s</i>): the critic's guess of the future reward from state <i>s</i>.</li>
<li><i>δ</i><sub>t</sub>: the surprise at step t: reward plus the next guess, minus the guess before.</li>
<li><i>γ</i>: the discount. Reward that comes later counts a little less. Our task file gives 0.99 as the default.</li>
<li><i>λ</i>: a number between 0 and 1 that sets how many later surprises are added. Value of the stock setup.</li></ul>
<p><b>Actor and critic may see different things.</b> The critic is used only in training. So it may see exact values that the robot will never have, for example the true body speed and a clean height grid. The policy (the actor) gets only what the robot can sense. This is called an asymmetric actor-critic. Our switches <code>NO_LINVEL=1</code> (the policy loses the body speed) and <code>OBS_HIST=5</code> (the policy gets its last 5 sensor readings instead) use this.</p>

<h2 id="reward">3. The reward: what we pay the robot for</h2>
<p><b>Unit.</b> The simulator multiplies every reward term by the step time, 0.02 s. So a term with weight <i>w</i> and value 1 pays <i>w</i> per second. All weights below are "per second", except the fall penalty.</p>
<h3>Goal terms</h3>
<div class="eq">progress = clip( min(<i>v</i> · <i>g</i>, <i>v</i><sub>goal</sub>), −0.5, ∞ ) · max(cos <i>e</i>, 0) <br>reached = 1 when <i>d</i> &lt; 0.4 m, else 0<br>weights: progress 4.0, reached 2.0</div>
<ul class="sym"><li><i>v</i> · <i>g</i>: the robot's speed toward the goal, in m/s. <i>v</i> is its speed over the ground, <i>g</i> is the direction to the goal.</li>
<li>min(…, <i>v</i><sub>goal</sub>): going faster than asked pays nothing extra.</li>
<li>max(cos <i>e</i>, 0): with <code>FACE=1</code>, progress is paid only as far as the robot faces the goal. This factor is used only when the progress is positive: moving away from the goal is always charged in full.</li>
<li>Progress stops when the robot is inside 0.4 m. From then on "reached" pays for standing there.</li></ul>
<p>At most, progress pays 4.0 × 0.8 = 3.2 per second.</p>
<h3>Following the command</h3>
<div class="eq">speed tracking = exp( − ‖<i>v</i><sub>cmd</sub> − <i>v</i>‖² / <i>σ</i>² ) <br>weight 2.0 (<code>W_TRACK</code>)</div>
<ul class="sym"><li><i>v</i><sub>cmd</sub>: the asked speed. <i>v</i>: the real speed of the body. ‖ ‖²: the squared size of the difference.</li>
<li><i>σ</i>: the width. It sets how big an error may be before the reward is nearly gone. Stock value: 0.5 m/s.</li>
<li>exp(−x²/σ²) is a bell curve: 1 when the error is zero, about 0.37 when the error equals <i>σ</i>, near 0 beyond 2<i>σ</i>.</li></ul>
<p><b>A fault we found.</b> The stock term also counts vertical speed as an error (it adds <i>v</i><sub>z</sub>²). On stairs the body has to move up or down, so the term punishes climbing. The switch <code>TRACK_XY=1</code> uses only forward and sideways speed. The stock turn term has the same kind of fault: it also punishes rolling and pitching of the body. The switch <code>YAW_W</code> adds a clean turn term, exp(−(<i>ω</i><sub>cmd</sub> − <i>ω</i>)² / 0.1), with <i>ω</i> measured around the vertical axis. <span class="tag">being tested</span></p>
<h3>Penalties</h3>
<div class="tw"><table><tr><th>Term</th><th>Formula</th><th>Weight</th><th>Meaning</th></tr>
<tr><td>Fall</td><td>1 in the step where the episode ends early (fall, torso contact or knee rule, see part 4)</td><td>−200</td><td>−200 × 0.02 = −4 per fall. That is only about 1.25 s of full progress pay. Falling is much cheaper than we meant.</td></tr>
<tr><td>Limb contact</td><td>number of limb groups touching the ground (left knee and shin, right knee and shin, left arm, right arm)</td><td>−1.0 per group (<code>LIMB_W</code>)</td><td>One shin on a step edge for one second costs 1.0.</td></tr>
<tr><td>Action rate</td><td>stock term: change of the action from one step to the next</td><td>stock</td><td>Keeps the motion smooth.</td></tr>
<tr><td>Joint load <span class="tag">being tested</span></td><td>Σ <i>τ</i>², the sum over all joints of the squared motor torque</td><td>−1e-4 (<code>TORQ_W</code>)</td><td>Measured early in training: about 10.6 Nm per joint (RMS). That gives roughly −1e-4 × 29 × 10.6² ≈ −0.33 per second.</td></tr>
<tr><td>Joint acceleration <span class="tag">being tested</span></td><td>Σ <i>q̈</i>², the sum of squared joint accelerations</td><td>−2.5e-7 (<code>ACC_W</code>)</td><td>Punishes jerky balancing moves.</td></tr></table></div>
<h3>Posture terms</h3>
<p><b>The stock pose term was dead.</b> It should keep the joints near a normal pose. Its form is exp(−mean(err² / <i>σ</i>²)) with a tight width (<i>σ</i> = 0.05 rad when standing). One bell over all joints together: as soon as the joints are a little off, the whole term is near zero. In our logs it paid about 0.003 per episode. So nothing in the reward asked for a normal posture.</p>
<p><b>New pose term</b> (<code>POSE_W=1.0</code>): one bell per joint, then the average.</p>
<div class="eq">normal pose = (1 / 29) · Σ<sub>j</sub> exp( − ((<i>q</i><sub>j</sub> − <i>q</i><sub>j</sub><sup>0</sup>) / <i>σ</i><sub>j</sub>)² )</div>
<ul class="sym"><li><i>q</i><sub>j</sub>: angle of joint j now. <i>q</i><sub>j</sub><sup>0</sup>: its angle in the normal standing pose. Σ<sub>j</sub>: sum over the 29 joints.</li>
<li><i>σ</i><sub>j</sub>: width for joint j, in radians. Loose where stairs need large moves: hip pitch 0.6, knee 0.7, ankle pitch 0.4. Tight where a normal walk moves little: hip roll, hip yaw and ankle roll 0.15, waist 0.1 to 0.2, arms 0.2 to 0.3, wrist 0.4.</li>
<li>When the command is "stand still", all widths are halved: stand normally at the goal.</li></ul>
<p>Because each joint has its own bell, one bent knee cannot switch the whole term off.</p>
@@KERNELS@@
<p><b>Stand tall</b> (<code>STAND_W=1.0</code>):</p>
<div class="eq">stand tall = exp( − ( max(<i>H</i> − <i>h</i>, 0) / <i>σ</i> )² ) <br><i>H</i> = 0.73 m, <i>σ</i> = 0.10 m</div>
<ul class="sym"><li><i>h</i>: height of the pelvis above the feet that stand on the ground.</li><li><i>H</i>: the height we measured for normal walking on flat ground.</li>
<li>max(…, 0): one-sided. Being taller than <i>H</i> is never punished.</li></ul>
@@STAND@@
<p>Status: the pose, stand-tall, joint-load and slow-command runs are training now. No results yet (see part 7).</p>

<h2 id="term">4. When an episode ends early</h2>
<p>An episode normally ends after 16 s. Some events end it at once. The robot then gets the fall penalty and loses all later reward.</p>
<div class="tw"><table><tr><th>Rule</th><th>When</th><th>Why</th></tr>
<tr><td>Fall</td><td>the body tilts more than 70 degrees</td><td>Stock rule.</td></tr>
<tr><td>Torso contact</td><td>the pelvis or the torso touches the ground</td><td>Sitting or lying on the stair is not walking.</td></tr>
<tr><td>Knee rule (<code>LIMB_TERM=1</code>)</td><td>a knee or shin touches the ground. In the current recipe: at the first touch, and only from iteration 1000 on.</td><td>Early policies crawled up on their shins. The rule starts late so the robot can first learn to climb at all.</td></tr>
<tr><td>Knee rule with a force limit (<code>KNEE_TERM_N=50</code>) <span class="tag">being tested</span></td><td>only when the contact force is above 50 N</td><td>The strict check allows light touches below 50 N. The plain rule is stricter than the check.</td></tr></table></div>
<p><b>What we found.</b> Late in training the knee rule caused about 24 % of all episode ends. So training is stricter than the test at the knee, and much softer for falls (only −4).</p>

<h2 id="curr">5. Terrain curriculum: stairs that grow with the robot</h2>
<p><b>What.</b> There are 10 levels of every stair kind, from very low steps to the highest. A robot starts low. After each episode it moves one level up or down. The idea is from Rudin et al. (see part 10).</p>
<figure>@@CURR@@<figcaption>Up: the robot ended the episode standing within 0.4 m of the goal, without a fall. Down: it covered less than half the way. Episodes that were cut short at random are not counted.</figcaption></figure>
<p><b>Why.</b> A new policy cannot climb a 22 cm step. If it only sees such steps, it never gets a reward and learns nothing. We saw this: a run with steps of 10 to 24 cm only reached 0 %. With low steps first, each robot always trains on stairs it can almost do.</p>
<p><b>Why the training log shows only 0.3 to 0.7 success on stairs.</b> This number looks bad but is normal. Every robot that succeeds is moved to a harder stair. So the curriculum keeps all robots at their limit, and the success rate stays in the middle. Flat ground has no harder level, so there the same number goes to about 0.9. To know how good a policy is, we have to test it on a fixed stair. That is the strict check.</p>

<h2 id="strict">6. The strict check: how we measure</h2>
<p><b>Why a separate check.</b> Our first success numbers were wrong twice. The first metric counted robots that finished a motion clip while stepping on the spot. The second (the "old check") only measured how far the pelvis rose. It counted a robot that climbed backwards. It also missed real climbs by robots that walk a few centimetres lower. So we wrote one fixed check and froze its limits.</p>
<figure>@@STRICT@@<figcaption>A robot passes only if all rules hold. The check removes all rewards and training-only rules. It uses fixed stairs, a fixed random seed, and the policy's best action without random noise.</figcaption></figure>
<div class="tw"><table><tr><th>Rule</th><th>Limit in <code>strict_eval.py</code></th></tr>
<tr><td>Reached the top (or the bottom)</td><td>both feet on the far landing, at least 5 cm past the last step edge, for 0.2 s</td></tr>
<tr><td>Never fell</td><td>no tilt above 70 degrees, no pelvis or torso contact, no collapse (pelvis below 0.40 m above the feet for 0.5 s)</td></tr>
<tr><td>Facing forward</td><td>in at least 90 % of the moving steps, the robot moves within 45 degrees of where it faces</td></tr>
<tr><td>Upright</td><td>torso lean below 20 degrees during the climb; middle pelvis height at least 0.61 m above the feet, lowest at least 0.50 m (going down: half a step lower is allowed), and at least 0.50 m at the end</td></tr>
<tr><td>No knock</td><td>no shin, knee or arm contact above 50 N</td></tr></table></div>
<p>Each test uses 512 robots on one stair height and one direction. The numbers in part 7 are the share of robots that pass all rules.</p>
<p><b>Limits of the check.</b> The 20 degree limit is our own choice, and it decides most failures going down (with 25 degrees, 85 to 93 % would pass). Robots that never start walking are counted as "not facing forward".</p>

<h2 id="results">7. Results so far</h2>
<p>All numbers are strict pass rates in simulation. Stairs are 17.9 cm high unless another height is named.</p>
@@RUNS@@
<div class="tw"><table><tr><th>Run</th><th>What changed</th><th>Result</th></tr>
<tr><td>V, three seeds</td><td>Reference recipe (goal task, face the goal; see the <a href="log.html">Log</a>)</td><td>Up 96, 98, 99 %. Down 85, 66, 74 %. Most down failures are "not upright", not falls.</td></tr>
<tr><td>X2</td><td>V plus the real stair shapes (narrow, open, long)</td><td>Up 100 % on 17.9 cm and on 22 cm. Down 73 %. Stage stair model: up 91 %, down 62 %. Long stair model: up 81 %.</td></tr>
<tr><td>X1</td><td>A few robot errors: no body speed input, 5 past readings instead, motor delay 0 to 20 ms</td><td>Up 84 %, down 75 %.</td></tr>
<tr><td>X3, X4</td><td>All robot errors at full strength from the first step</td><td>Up 6 %, flat ground 0 %. The task became too hard to learn.</td></tr>
<tr><td>F4</td><td>Three reward fixes together: <code>TRACK_XY</code>, <code>KNEE_TERM_N=50</code>, new turn term</td><td>0 %. It climbs, but in a deep crouch: pelvis at 0.40 m instead of about 0.68 m. We cannot say which fix caused it.</td></tr></table></div>
<p><b>Lesson.</b> Change one thing per run. Runs that changed several things at once taught us nothing, twice.</p>
<h3>Stress test: what breaks the reference policy</h3>
@@STRESS@@
<p>Also tested and tolerated: height-grid noise up to 4 cm, foot friction of 0.4 to 0.6, and a known stair shape placed with 2 cm and 2 degrees of error.</p>
<h3>Long training drifts into a squat</h3>
<p>Two runs of an older recipe trained for 12 000 iterations instead of 3 000. They kept reaching the goal in 99.5 to 100 % of the tests. But the posture got worse. On a 1.07 m high stair the pelvis rose 0.93 m at iteration 3 000 and only 0.58 m and 0.74 m at iteration 12 000. The largest torso lean grew from about 26 degrees to 32 to 35 degrees.</p>
<p><b>Why.</b> The reward pays for reaching the goal. It never asks for standing tall. A low, wide squat is safer against falls, so longer training slowly moves there. This is the reason for the posture terms in part 3.</p>
@@LONG@@
@@GIF@@
<h3>Posture runs <span class="tag">being tested</span></h3>
<p>These runs are training now. Each changes one thing on the X2 recipe. There are no results yet.</p>
<div class="tw"><table><tr><th>Run</th><th>One change</th></tr>
<tr><td>Pose</td><td>new pose term, <code>POSE_W=1.0</code></td></tr>
<tr><td>Joint load</td><td><code>TORQ_W=-1e-4</code> and <code>ACC_W=-2.5e-7</code></td></tr>
<tr><td>Slower command</td><td>asked speed 0.25 to 0.45 m/s instead of 0.5 to 0.8</td></tr>
<tr><td>Pelvis height</td><td>stand-tall term, <code>STAND_W=1.0</code></td></tr>
<tr><td>All four together</td><td>to see if they work in combination</td></tr>
<tr><td>Second seeds</td><td>to see if a result repeats</td></tr></table></div>

<h2 id="robust">8. Robustness: training with the errors of a real robot</h2>
<h3>Domain randomization</h3>
<p><b>What.</b> A simulator is too clean. A real robot has late motors, an old and noisy height grid, and no body-speed sensor. Domain randomization (Tobin et al. 2017) trains with random errors of this kind. If the policy has seen many versions of the world, the real world is just one more version.</p>
<p><b>Why the schedule matters.</b> Runs X3 and X4 got all errors at full strength from the first iteration. They reached 6 % up and 0 % on flat ground. A robot that cannot walk yet cannot learn to walk with late motors and a broken grid at the same time. So the errors have to grow while the robot learns. We built three ways to do that.</p>
@@SCHED@@
<h3>Stage a: linear ramp (<code>DR_RAMP_IT=a,b</code>)</h3>
<div class="eq"><i>s</i>(it) = clip( (it − <i>a</i>) / (<i>b</i> − <i>a</i>), 0, 1 )</div>
<ul class="sym"><li>it: the training iteration now. <i>a</i>: iteration where the errors start. <i>b</i>: iteration where they are full.</li>
<li><i>s</i>: the scale, from 0 (no error) to 1 (full error). Every error is multiplied by <i>s</i>.</li></ul>
<p>Simple, but blind: the ramp goes on even if the robot is not ready.</p>
<h3>Stage b: success gate (<code>DR_GATE=0.75,0.85,0.004</code>)</h3>
<p>Once per iteration we look at <i>f</i>, the share of robots that reach the goal on flat ground (a running average).</p>
<div class="eq"><i>f</i> ≥ 0.85: <i>s</i> ← <i>s</i> + Δ &nbsp;&nbsp;&nbsp; 0.75 ≤ <i>f</i> &lt; 0.85: <i>s</i> stays &nbsp;&nbsp;&nbsp; <i>f</i> &lt; 0.75: <i>s</i> ← <i>s</i> − Δ</div>
<ul class="sym"><li>Δ: the step, 0.004 per iteration. <i>s</i> can never be above the time ramp of stage a.</li>
<li>Flat-ground success is used because it is not held down by the stair curriculum (part 5).</li></ul>
<p>The errors now wait when the robot struggles. But all errors still share one scale.</p>
<h3>Stage c: automatic domain randomization (ADR)</h3>
<p><b>The idea</b> (OpenAI et al. 2019, "Solving Rubik's Cube with a Robot Hand", Algorithm 1). Give each error its own range. Test the policy again and again at the edge of each range. Widen a range when the policy does well there. Narrow it when the policy does badly.</p>
<p><b>The algorithm in the paper, step by step.</b></p>
<ol><li><i>φ</i> holds the ranges: for each error i a lower edge <i>φ</i><sub>i</sub><sup>L</sup> and an upper edge <i>φ</i><sub>i</sub><sup>H</sup>.</li>
<li>For a new episode, draw an environment <i>λ</i>: each error gets a random value inside its range.</li>
<li>Boundary sampling: pick one error i at random. Set it exactly to one of its two edges (each with chance one half). All other errors stay random.</li>
<li>Run the episode. Put the result (how well it went) into the buffer of that edge: <i>D</i><sub>i</sub><sup>L</sup> for the lower edge, <i>D</i><sub>i</sub><sup>H</sup> for the upper edge.</li>
<li>When a buffer holds <i>m</i> results, take their average and empty the buffer.</li>
<li>If the average is at least <i>t</i><sub>H</sub> (the high threshold), move that edge outward by Δ: the range gets wider. If it is at most <i>t</i><sub>L</sub> (the low threshold), move the edge inward by Δ: the range gets narrower.</li></ol>
<p><b>Our version</b> (<code>ADR=1</code>). All our errors start at zero and can only grow in one direction, so each has one edge.</p>
<div class="tw"><table><tr><th>Error i</th><th>Full strength</th></tr>
<tr><td>Motor command delay</td><td>0 to 40 ms</td></tr><tr><td>Age of the height grid</td><td>0 to 100 ms</td></tr>
<tr><td>Missing grid cells (they keep an old value)</td><td>0 to 30 %</td></tr><tr><td>Blind strip in front of the feet</td><td>0 to 0.3 m</td></tr>
<tr><td>Placement error of the grid</td><td>spread of 2 cm sideways and along, 2 degrees in turn, 1 cm in height</td></tr></table></div>
<div class="eq">error<sub>i</sub> ~ uniform[ 0, <i>φ</i><sub>i</sub> · full<sub>i</sub> ] &nbsp;&nbsp;&nbsp; <i>r</i><sub>i</sub> = (goal success of the testers of error i) / (goal success of normal robots)<br><i>r</i><sub>i</sub> ≥ 0.9: <i>φ</i><sub>i</sub> ← <i>φ</i><sub>i</sub> + 0.05 &nbsp;&nbsp;&nbsp; <i>r</i><sub>i</sub> ≤ 0.7: <i>φ</i><sub>i</sub> ← <i>φ</i><sub>i</sub> − 0.05</div>
<ul class="sym"><li><i>φ</i><sub>i</sub>: a number from 0 to 1. It says which share of the full error i is in use. It starts at 0.</li>
<li>Each episode, a normal robot draws every error at random between 0 and <i>φ</i><sub>i</sub> × full.</li>
<li>From iteration 1000 on, 10 % of the robots that start a new episode are edge testers: one random error sits exactly at <i>φ</i><sub>i</sub> × full.</li>
<li><i>m</i> = 40: after 40 tester episodes of error i, we compute <i>r</i><sub>i</sub> and empty the buffer.</li>
<li>Success of normal robots is a running average.</li></ul>
<figure>@@ADR@@<figcaption>One pass of the loop for one error. The five errors run through it side by side.</figcaption></figure>
@@RANGES@@
<p><b>Why relative success.</b> The paper compares the tester result with fixed thresholds. We cannot do that. The stair curriculum keeps the absolute success near the robot's limit (part 5), so it would never reach a fixed 0.9. We ask a different question: do the testers do nearly as well as the other robots on the same stairs? If yes (ratio 0.9 or more), this error is no longer the problem, and its range can grow.</p>
<p><b>Resume.</b> The five <i>φ</i> values are saved every 50 iterations and read back when training starts again.</p>
<p><b>Status.</b> <span class="tag">first result</span> The robustness run R (no body-speed input, 5 past readings, ADR, 6 000 iterations) was trained with two seeds on 13 December. It holds up much better under sensor errors than the runs without ADR, but scores lower on clean stairs. The numbers are on the recipe search page.</p>
<h3>Planned next, if needed: teacher and student <span class="tag">planned</span></h3>
<p>Lee et al. 2020. First train a teacher that gets perfect information from the simulator. Then train a student that gets only the inputs a real robot has. The student is trained to give the same actions as the teacher. This often works when learning directly from poor inputs fails.</p>
<figure>@@TEACH@@<figcaption>Teacher and student. Not built for this project yet.</figcaption></figure>
<h3>Problems that training cannot solve</h3>
<div class="tw"><table><tr><th>Problem</th><th>What we saw</th><th>Where the fix belongs</th></tr>
<tr><td>Narrow long stair</td><td>Reference policy: 0 % up. Filling the height map at the sides of the stair: 52 %. The same stair made wide: 92 %.</td><td>In the map that feeds the policy, not in the policy.</td></tr>
<tr><td>Blind strip in front of the feet</td><td>0 % up when the 30 cm in front of the feet are not seen.</td><td>A height map that remembers earlier scans. <span class="tag">planned</span></td></tr>
<tr><td>Motor delay</td><td>20 ms: 49 % up. 40 ms: 0 %.</td><td>The real delay must be measured on the robot. Until then we do not know which range to train.</td></tr></table></div>

<h2 id="eng">9. Engineering: three kinds of machines</h2>
<div class="flow">
<div><b>1. Own server</b>Used first. Runs train on its GPUs, one run per GPU. Then the strict check and the stress tests start by themselves.</div>
<div><b>2. Kaggle notebook</b>Used next. Two GPUs, so two runs train side by side, one per GPU.</div>
<div><b>3. Colab notebook</b>Used last. One GPU. It can disconnect at any time, so it needs the resume method below.</div>
</div>
<p>One script (<code>run_k7.sh</code>) does the same on all three: train, run the strict check on 14 fixed tests, run the stress tests listed in <code>key.cells</code>, print a table.</p>
<p><b>Resume.</b> Rented notebooks stopped early several times and we lost the runs. Now a run can continue:</p>
<figure>@@RESUME@@<figcaption>Only the newest checkpoint is kept, so the disk and the Drive folder do not fill up. The checkpoint holds the step counter, so rules that depend on the iteration (the knee rule from iteration 1000, the error ramp) keep their schedule.</figcaption></figure>
<ul><li>The stair level of each robot is not in the checkpoint. On resume the robots are spread over the levels so that their mean is near the last logged mean level.</li>
<li>The ADR ranges are saved in their own small file and restored.</li>
<li>The value of the success gate (stage b) is not saved. After a resume it climbs again from zero.</li>
<li>Tests that are already finished are skipped.</li></ul>

<h2 id="read">10. Further reading</h2>
<ul class="src">
<li>Rudin et al., "Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning", CoRL 2021 (printed 2022), <a href="https://arxiv.org/abs/2109.11978">arxiv.org/abs/2109.11978</a>. Thousands of robots in one simulator, and the terrain curriculum of part 5.</li>
<li>Lee et al., "Learning Quadrupedal Locomotion over Challenging Terrain", Science Robotics 2020, <a href="https://arxiv.org/abs/2010.11251">arxiv.org/abs/2010.11251</a>. Teacher and student.</li>
<li>Miki et al., "Learning Robust Perceptive Locomotion for Quadrupedal Robots in the Wild", Science Robotics 2022, <a href="https://arxiv.org/abs/2201.08117">arxiv.org/abs/2201.08117</a>. Walking with a height map that is sometimes wrong.</li>
<li>Ji et al., "Concurrent Training of a Control Policy and a State Estimator for Dynamic and Robust Legged Locomotion", RA-L 2022, <a href="https://arxiv.org/abs/2202.05481">arxiv.org/abs/2202.05481</a>. A small network that estimates the body speed the robot cannot measure.</li>
<li>OpenAI et al., "Solving Rubik's Cube with a Robot Hand", 2019, <a href="https://arxiv.org/abs/1910.07113">arxiv.org/abs/1910.07113</a>. Automatic domain randomization (ADR).</li>
<li>Tobin et al., "Domain Randomization for Transferring Deep Neural Networks from Simulation to the Real World", 2017, <a href="https://arxiv.org/abs/1703.06907">arxiv.org/abs/1703.06907</a>. The first clear statement of domain randomization.</li>
<li>Radosavovic et al., "Real-World Humanoid Locomotion with Reinforcement Learning", Science Robotics 2024, <a href="https://arxiv.org/abs/2303.03381">arxiv.org/abs/2303.03381</a>. A humanoid that walks outdoors from a history of its own sensor readings.</li>
<li>Long et al., "Learning Humanoid Locomotion with Perceptive Internal Model", 2024, <a href="https://arxiv.org/abs/2411.14386">arxiv.org/abs/2411.14386</a>. Humanoid stairs with a height map.</li>
<li>Zhuang et al., "Humanoid Parkour Learning", CoRL 2024, <a href="https://arxiv.org/abs/2406.10759">arxiv.org/abs/2406.10759</a>. A humanoid that jumps and climbs with a camera.</li>
<li>Schulman et al., "Proximal Policy Optimization Algorithms", 2017, <a href="https://arxiv.org/abs/1707.06347">arxiv.org/abs/1707.06347</a>. PPO, part 2.</li>
</ul>
<h2 id="recent">11. Recent papers 2025&ndash;2026</h2>
<p>Found with a web search on 12 Dec 2026; each paper was opened. What they say about our choices: removing the body-speed input from the policy is now standard. Gait priors split three ways (a clock or reference gait, a human-motion prior, or none), and several papers climb stairs well without one. We found no paper that studies per-error ADR for humanoid stairs as its main topic. None of these papers trains in MuJoCo; all use Isaac. The methods in these papers are explained one by one in <a href="#recent-tech">part 12</a>.</p>
<h3>Stairs and height maps on the G1</h3>
<ul class="src">
<li>Jiang et al., "Omnidirectional Humanoid Locomotion on Stairs via Unsafe Stepping Penalty and Sparse LiDAR Elevation Mapping", IROS 2026, <a href="https://arxiv.org/abs/2603.07928">arxiv.org/abs/2603.07928</a>. G1 with a LiDAR height map, no body-speed input, 5 maps of history, and a human-motion style prior (AMP). A penalty for stepping with the foot over a stair edge. The closest to our setup.</li>
<li>Heyrman et al., "Watch Your Step: Anticipated Perception for Humanoid Locomotion", Oct 2026, <a href="https://arxiv.org/abs/2610.29612">arxiv.org/abs/2610.29612</a>. Reads the map only around the next footholds and reaches the same stair level in about 3.5 times fewer iterations. Map noise: &plusmn;5 cm offset per episode, &plusmn;10 cm per point. An upward helper force on the torso that fades as the stair level rises.</li>
<li>Zhang et al., "Explicit Stair Geometry Conditioning for Robust Humanoid Locomotion", May 2026, <a href="https://arxiv.org/abs/2605.09944">arxiv.org/abs/2605.09944</a>. Gives the policy step height, step depth and direction instead of a full map: 93 % on rough outdoor stairs against 75 % for a height-map policy.</li>
<li>Fu et al., "GLAD: Global-Local Attention Decomposition for Terrain Encoding", May 2026, <a href="https://arxiv.org/abs/2606.00637">arxiv.org/abs/2606.00637</a>. G1, LiDAR map, no body-speed input. One branch reads the whole terrain, one picks footholds; trains with map drift.</li>
<li>Zhang et al., "RPL: Learning Robust Humanoid Perceptive Locomotion on Challenging Terrains", Feb 2026, <a href="https://arxiv.org/abs/2602.03002">arxiv.org/abs/2602.03002</a>. G1. Teacher with a perfect height map, student with cameras. Trains with 0&ndash;20 ms delay and 5 % missing pixels; real 20 cm stairs.</li>
<li>Song et al., "Gait-Adaptive Perceptive Humanoid Locomotion with Real-Time Under-Base Terrain Reconstruction", Dec 2025, <a href="https://arxiv.org/abs/2512.07464">arxiv.org/abs/2512.07464</a>. A camera under the body fills the blind spot at the feet; the policy sets its own step timing. Not a G1.</li>
<li>Liu et al., "FastStair: Learning to Run Up Stairs with Humanoid Robots", Jan 2026, <a href="https://arxiv.org/abs/2601.10365">arxiv.org/abs/2601.10365</a>. A foothold planner guides training; up to 1.65 m/s on stairs. Not a G1.</li>
</ul>
<h3>Gait and posture</h3>
<ul class="src">
<li>Han et al., "PRIOR: Perceptive Learning for Humanoid Locomotion with Reference Gait Priors", Mar 2026, <a href="https://arxiv.org/abs/2603.18979">arxiv.org/abs/2603.18979</a>. A clock-based reference gait from human motion, used only as a reward, and a small network that estimates body speed. Same idea as our GAIT switch. Robot tests appear to be simulation only.</li>
<li>Wu et al., "Multi-Gait Learning for Humanoid Robots Using RL with Selective Adversarial Motion Prior", Apr 2026, <a href="https://arxiv.org/abs/2604.19102">arxiv.org/abs/2604.19102</a>. A human-motion prior used only for walking and stairs, where it helps; dropped for running and jumping.</li>
<li>Zhang et al., "Learning Whole-Body Humanoid Locomotion via Motion Generation and Motion Tracking", Apr 2026, <a href="https://arxiv.org/abs/2604.17335">arxiv.org/abs/2604.17335</a>. Human-motion data generates upright stair motions online; a tracker follows them. On a G1.</li>
<li>Peng et al., "Gait-Conditioned Reinforcement Learning with Multi-Phase Curriculum for Humanoid Locomotion", May 2025, <a href="https://arxiv.org/abs/2505.20619">arxiv.org/abs/2505.20619</a>. G1 on flat ground. Posture rewards without motion data: straight knee in stance, arms swinging with the legs.</li>
</ul>
<h3>Switching errors on step by step</h3>
<ul class="src">
<li>Ai et al., "Towards Embodiment Scaling Laws in Robot Locomotion", May 2025 (appendix A.2), <a href="https://arxiv.org/abs/2505.05753">arxiv.org/abs/2505.05753</a>. One knob per robot scales all randomisation: up 0.01 after an episode without a fall and with good tracking, down otherwise. Our success gate is the same idea.</li>
<li>Chakraborty et al., "Actuator Dynamics Curricula for Narrow-Viability Tasks in Legged Robot Learning", CoRL 2026, <a href="https://arxiv.org/abs/2609.09492">arxiv.org/abs/2609.09492</a>. Starts with stiff joints and slowly moves to the real motor values; makes a stuck task learnable. Quadruped.</li>
</ul>
<h3>When the map is wrong, and body speed</h3>
<ul class="src">
<li>Ren et al., "VB-Com: Learning Vision-Blind Composite Humanoid Locomotion Against Deficient Perception", Feb 2025, <a href="https://arxiv.org/abs/2502.14814">arxiv.org/abs/2502.14814</a>. G1 and H1. A seeing policy and a blind policy side by side; switches to blind when the map looks wrong.</li>
<li>Sun et al., "Learning Humanoid Locomotion with World Model Reconstruction", Feb 2025, <a href="https://arxiv.org/abs/2502.16230">arxiv.org/abs/2502.16230</a>. Blind. Rebuilds the hidden state, including body speed, from a noisy history.</li>
</ul>
@@SEC12@@
<p class="sub">Charts marked "illustration" are drawn to explain a method. They are not measured data. The script that draws the charts is <a href="img/make_techniques_plots.py">img/make_techniques_plots.py</a>.</p>"""
for k, v in {
    "@@SEC12@@": sec12, "@@OVERVIEW@@": t_overview(), "@@CURR@@": t_curriculum(), "@@STRICT@@": t_strict(), "@@ADR@@": t_adr(), "@@TEACH@@": d2, "@@RESUME@@": t_resume,
    "@@KERNELS@@": img("tech_kernels.png", "Bell-shaped reward curves for the pose terms", "Left: the new pose term for one joint. A loose width (knee) still pays when the joint is far from its normal angle; a tight width (hip roll) does not. Right: the stock term with its tight width pays almost nothing as soon as the joints are 0.1 rad off. Curves drawn from the formulas."),
    "@@STAND@@": img("tech_stand_tall.png", "The stand-tall reward against pelvis height", "The stand-tall term, drawn from the formula. The two marked heights are measured values: run F4 in its crouch, and the normal height on stairs."),
    "@@RUNS@@": img("tech_runs.png", "Strict pass rate by run, up and down", "Strict pass rate on 17.9 cm stairs. Up repeats over three seeds; down does not. X3 shows what happens when all robot errors are switched on at once."),
    "@@STRESS@@": img("tech_stress.png", "Stress test of the reference policy, one change at a time", "Reference policy V, one change at a time. Motor delay, an old grid, a blind strip and the missing body speed each break the policy alone."),
    "@@LONG@@": img("long_training_12000.png", "Learning curves of two runs with 12 000 iterations", "Two runs with 12 000 iterations (older recipe, old check, 1024 robots per test). Reaching the top stays near 100 %. The pelvis rise falls and the torso lean grows."),
    "@@GIF@@": img("stairs_up_3000_vs_12000.gif", "Side view video: the policy after 3 000 and after 12 000 iterations climbing stairs", "The same run after 3 000 iterations (left) and after 12 000 (right). Left: it walks fairly upright. Right: it climbs in a deep squat with the arms forward. (7 MB animation.)"),
    "@@SCHED@@": img("tech_schedules.png", "Four schedules for switching robot errors on", "Illustration, not measured data. All at once failed in our runs. The ramp grows by the clock. The gate waits when the robot struggles. ADR gives every error its own pace."),
    "@@RANGES@@": img("tech_adr_ranges.png", "One ADR range per error", "Illustration, not measured data: how the five ranges could look in the middle of a run. An error the policy handles well is already at full strength; a hard one is still small."),
}.items():
    assert k in tech, k
    tech = tech.replace(k, v)
assert "@@" not in tech
page("techniques.html", "techniques, how and why", tech)


# ---------------- recipe search page (data: search_table.json + search_curves.json, copied from the search on the own server)
import json as _json
_t = _json.load(open("search_table.json"))
_cv = _json.load(open("search_curves.json"))
def _p(x): return "&ndash;" if x is None else f"{100 * x:.0f} %"
_c = [c for c in _t["means"]]
_s1 = {(r["recipe"], r["seed"]): r for r in _t["rows"] if r["stage"] == 1}
_ser = [[100 * (_s1.get((c, sd), {}).get("score") or 0) for c in _c] for sd in (1, 2)]
_PAL = ["#8a8f98", "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
def lines(title, runs, key, ymax, unit="", w=720, h=320, fmt="{:.0f}", scale=1.0):
    """runs: list of (run name in search_curves.json, legend label). One line per run over training iterations."""
    L, R, T, B = 46, 14, 52, 40
    pw, ph = w - L - R, h - T - B
    o = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title>']
    for i in range(5):
        v = ymax * i / 4; y = T + ph - ph * i / 4
        o.append(f'<line x1="{L}" x2="{w-R}" y1="{y:.1f}" y2="{y:.1f}" class="grid"/>')
        o.append(f'<text x="{L-6}" y="{y+4:.1f}" class="ax" text-anchor="end">{fmt.format(v)}{unit}</text>')
    for it in (0, 1000, 2000, 3000, 4000):
        x = L + pw * it / 4000
        o.append(f'<text x="{x:.1f}" y="{T+ph+16}" class="ax" text-anchor="middle">{it}</text>')
    o.append(f'<text x="{L+pw/2:.1f}" y="{h-6}" class="ax" text-anchor="middle">training iteration</text>')
    x0, y0 = L, 10
    for j, (run, lab) in enumerate(runs):
        pts = _cv["curves"].get(run, {}).get(key)
        if not pts: continue
        col = _PAL[j % len(_PAL)]
        d = " ".join(f"{L + pw * min(s, 4000) / 4000:.1f},{T + ph - ph * min(max(v * scale, 0), ymax) / ymax:.1f}" for s, v in pts)
        o.append(f'<polyline points="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"><title>{lab}: ends at {fmt.format(pts[-1][1] * scale)}{unit}</title></polyline>')
        if x0 + 24 + 7 * len(lab) > w - R: x0, y0 = L, y0 + 17
        o.append(f'<line x1="{x0}" x2="{x0+16}" y1="{y0+6}" y2="{y0+6}" stroke="{col}" stroke-width="3"/><text x="{x0+21}" y="{y0+10}" class="ax">{lab}</text>')
        x0 += 34 + 7 * len(lab)
    o.append('</svg>')
    return "\n".join(o)

_WORDS = {
  "X2": ("Baseline", "Nothing changed. The recipe all others are compared with.", "the starting point"),
  "P": ("Normal posture", "Extra reward for keeping all 29 joints near the normal standing pose. Loose for hips, knees and ankles (stairs need them), tight for waist and arms.", "stops the deep squat and the arms held forward"),
  "J": ("Calm joints", "Small penalty on motor torque and on jerky joint acceleration.", "a calmer, less shaky motion that the real motors can follow"),
  "SL": ("Slower", "The speed command in training is 0.25 to 0.45 m/s (baseline: 0.5 to 0.8 m/s).", "slow walking should be safer on stairs"),
  "S": ("Stand tall", "Reward for keeping the pelvis at walking height above the feet.", "stops crouching"),
  "G": ("Gait clock", "A clock tells the policy when the left and the right foot should be on the ground, and rewards following it.", "a regular left-right rhythm"),
  "F2": ("Softer knee rule", "The episode ends on a knee knock only above 50 N (baseline: any knee touch after iteration 1000).", "the hard rule may punish harmless light touches"),
  "F5": ("Stronger fail penalty", "Falling costs 1000 instead of 200.", "make the policy more careful"),
  "EDGE": ("Safe foot placement", "Penalty per landing when the toe sits against a riser or part of the sole hangs over a step edge.", "feet land fully on the tread"),
  "ASSIST": ("Helper force", "In training only, an upward force on the torso (half the robot's weight) that fades out as the robot reaches higher stair levels.", "easier first steps, as in a recent paper; the checks run without it"),
}
_VERD = {}
_base = _t["means"].get("X2")
for c in _c:
    m = _t["means"].get(c)
    sc = [(_s1.get((c, sd), {}) or {}).get("score") for sd in (1, 2)]
    if c == "X2": v = "baseline"
    elif m is None or None in sc: v = "not finished"
    elif c in (_t.get("winners") or []): v = "<b>winner</b>"
    elif abs(sc[0] - sc[1]) > 0.5: v = "one seed fails the test by squatting at the goal (see below)"
    elif m < _base - 0.02: v = "worse than the baseline"
    else: v = "no clear gain"
    _VERD[c] = v
_cand = "".join(f"<tr><td><b>{c}</b></td><td>{_WORDS[c][0]}</td><td>{_WORDS[c][1]}</td><td>{_WORDS[c][2]}</td><td><code>{_t['desc'][c] if c != 'X2' else '&ndash;'}</code></td></tr>" for c in _c)
_res = "".join(f"<tr><td><b>{c}</b> {_WORDS[c][0]}</td><td>{_p((_s1.get((c,1)) or {}).get('score'))}</td><td>{_p((_s1.get((c,2)) or {}).get('score'))}</td><td><b>{_p(_t['means'].get(c))}</b></td><td>{_p((_s1.get((c,1)) or {}).get('robust'))}</td><td>{_p((_s1.get((c,2)) or {}).get('robust'))}</td><td>{_VERD[c]}</td></tr>" for c in sorted(_c, key=lambda c: -(_t["means"].get(c) or -1)))
_CELLN = [("up0.179_goal", "pyramid up 17.9 cm"), ("up0.22_goal", "pyramid up 22 cm"), ("down0.179_goal", "pyramid down 17.9 cm"), ("down0.22_goal", "pyramid down 22 cm"),
          ("H22_solid_up", "2-step stage up 22 cm"), ("H22_solid_down", "2-step stage down 22 cm"), ("F_gallery_model_solid_up", "long stair up"), ("F_gallery_model_solid_down", "long stair down")]
def _cm(c, k):
    v = [_cv["cells"].get(_s1[(c, sd)]["run"], {}).get(k) for sd in (1, 2) if (c, sd) in _s1]
    v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None
_cellrows = "".join("<tr><td>" + n + "</td>" + "".join(f"<td>{_p(_cm(c, k))}</td>" for c in _c) + "</tr>" for k, n in _CELLN)
_later = [r for r in _t["rows"] if r["stage"] > 1]
_st2 = "".join(f"<tr><td>{r['stage']}</td><td>{r['recipe']}</td><td>{r['seed']}</td><td>{_p(r['score'])}</td><td>{_p(r['robust'])}</td><td>{r['status']}</td></tr>" for r in _later)
_mins = sorted(_cv["minutes"].values()); _min_med = _mins[len(_mins) // 2]
search = f"""<h1>Recipe search</h1>
<p><b>In one sentence:</b> we do not know in advance which additions to the training reward make the robot climb stairs better, so each idea is trained on its own, tested the same way, and only the ideas that measurably help are kept and combined.</p>
<p class="sub">Simulation only. Updated 14 December 2026, about 01:30. Numbers on this page are generated from the result files of the runs.</p>

<h2>What a "recipe" and a "run" are</h2>
<p>A <b>recipe</b> is one set of training settings: which rewards and penalties the robot gets, which stairs it sees, which rules end an episode. A <b>run</b> trains one policy (one small neural network) from zero with one recipe.</p>
<table><tr><th>Setting</th><th>Value</th><th>Meaning</th></tr>
<tr><td>Robots in parallel</td><td>2048</td><td>simulated copies of the G1 that train at the same time</td></tr>
<tr><td>Iterations</td><td>4000 (stage 3: 6000)</td><td>one iteration = collect experience, then improve the policy once</td></tr>
<tr><td>Steps per iteration</td><td>24 per robot (0.48 s)</td><td>the policy acts 50 times per second</td></tr>
<tr><td>Experience per run</td><td>197 million robot steps</td><td>2048 &times; 24 &times; 4000; about 45 days of robot time</td></tr>
<tr><td>Learning method</td><td>PPO</td><td>learning rate 0.001 (adaptive), 5 passes over each batch in 4 parts, discount 0.99, GAE 0.95, entropy bonus 0.01</td></tr>
<tr><td>Stairs in training</td><td>10 difficulty levels, steps 2 to 24 cm</td><td>a robot that reaches its goal moves up a level, one that fails moves down. Half the robots are on pyramid stairs and flat ground, half on straight stairs (narrow, long flights, a 2-step stage, open risers)</td></tr>
<tr><td>Seed</td><td>1 and 2</td><td>the random start. The same recipe with another seed gives a different policy, so every recipe is trained twice</td></tr>
<tr><td>Time per run</td><td>about {_min_med} minutes of training</td><td>on the own server (one 32 GB GPU), plus about 15 minutes of tests. On a rented notebook two runs side by side take 5 to 6 hours</td></tr></table>

<h2>The baseline recipe (X2)</h2>
<p>X2 is the best recipe from the work before the search (see the log page). In words: the robot gets a goal point behind the stairs; it is paid for getting closer, for reaching it, for following the speed command and for facing the goal. It pays for touching the stairs with shins, knees or arms, and from iteration 1000 on a knee touch ends the episode. Falling costs 200.</p>

<h2>The ten candidates</h2>
<p>Each candidate is the baseline plus <b>one</b> change, so a difference in the result can be blamed on that change.</p>
<table><tr><th></th><th>Name</th><th>What changes</th><th>Hoped effect</th><th>Switch</th></tr>{_cand}</table>

<h2>How a finished run is tested</h2>
<p>The trained policy runs 512 robots on each fixed test stair, one attempt of 16 seconds each. A robot <b>passes</b> only if it reaches the top (or bottom), walks forward facing the goal, stays upright (no crouch, torso tilt under 20&deg;), does not fall and does not knock a shin, knee or arm on the stairs.</p>
<ul><li><b>Score</b> = mean pass rate over 8 tests: pyramid stairs up and down at 17.9 cm and 22 cm, a 2-step stage stair of 22 cm up and down, and a long straight stair up and down.</li>
<li><b>Robust</b> = mean pass rate over 8 tests with one robot error switched on: the height map is 100 ms old, 30 % of its cells are missing, a blind strip in front of the feet, the motor command arrives 20 ms late; each up and down.</li></ul>

<h2>Three stages</h2><ol>
<li><b>Stage 1 (finished).</b> Every candidate alone, two seeds each: 20 runs.</li>
<li><b>Stage 2 (running).</b> Candidates whose mean score is at least {int(100 * _t['margin'])} points above the baseline are combined, two seeds each.</li>
<li><b>Stage 3 (not started).</b> The best recipe is trained with the inputs the real robot has (no body speed, 5 steps of history) and with six robot errors that grow automatically, 6000 iterations, two seeds.</li></ol>

<h2>Stage 1 results</h2>
@@BARS@@
<table><tr><th>Recipe</th><th>score seed 1</th><th>score seed 2</th><th>mean</th><th>robust seed 1</th><th>robust seed 2</th><th>verdict</th></tr>{_res}</table>
<p><b>Winners: {", ".join(_t.get("winners") or []) or "none yet"}.</b> The two seeds of one recipe differ by 5 to 12 points, so a gain of 1 or 2 points is noise. P is the only clear gain.</p>

<h3>Where the points are lost</h3>
<p>Pass rate per test stair, mean of both seeds.</p>
<div style="overflow-x:auto"><table><tr><th>Test stair</th>{"".join(f"<th>{c}</th>" for c in _c)}</tr>{_cellrows}</table></div>
<p>Going <b>up</b> is nearly solved for the good recipes. The points are lost going <b>down</b> the high steps and the long stair. Most of those failures are "not upright" (the robot leans or crouches), not falls.</p>

<h2>Training curves</h2>
<p>The curves show the mean stair level of the 2048 robots during training (0 = flat, 9 = highest steps). A robot moves up a level when it reaches its goal. Curves exist for the runs on the own server; the runs on rented notebooks were not exported.</p>
@@C1@@
@@C2@@
@@C3@@
<p class="sub">The training reward itself is not shown: every recipe adds different reward terms, so the reward totals cannot be compared between recipes.</p>

<h2>What the policies look like</h2>
<p>All nine recipes with a checkpoint on the own server, on the 17.9 cm pyramid stair. One robot each, 16 seconds. The percentage is the score of the run shown.</p>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/grid_up.mp4"></video><figcaption>Going up.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/grid_down.mp4"></video><figcaption>Going down. ASSIST is shown without its helper force, the way it is tested. F5 is missing: it was trained on a rented notebook and its checkpoint was not kept.</figcaption></figure>

<h2>What the score missed: the robot hops</h2>
<p>Watching the clips on 13 December showed two things the pass rule does not look at: the robots <b>hop</b>, and they <b>use the arms to balance</b>. Measured on 256 robots going up the 17.9 cm stair:</p>
<table><tr><th>Policy</th><th>both feet in the air</th><th>touchdowns per second</th></tr>
<tr><td>X2 baseline</td><td>28 % of the time</td><td>16</td></tr><tr><td>J calm joints</td><td>16 %</td><td>13</td></tr><tr><td>P normal posture</td><td>11 %</td><td>14</td></tr>
<tr><td><i>a normal walk</i></td><td><i>0 %</i></td><td><i>about 2</i></td></tr></table>
<p>Cause: nothing in the reward punished having both feet off the ground, the reward for real steps has weight 0 in the configuration we build on, and the arms are free joints. So a high score here does not yet mean a walk one would put on a real robot.</p>
<p>Three switches were added to the task file (all off by default, so the earlier runs are unchanged):</p>
<table><tr><th>Switch</th><th>What it does</th></tr>
<tr><td><code>FLIGHT_W=-5</code></td><td>No-jump penalty: every moment with neither foot on the ground costs reward (1 s in the air costs more than 1 s of full-speed progress pays).</td></tr>
<tr><td><code>ARM_LOCK=1</code></td><td>The policy cannot move shoulders, elbows or wrists; the motors hold the arms at the normal pose. Tested on an existing policy: arm movement fell from 0.32 to 0.05 rad.</td></tr>
<tr><td><code>AIR_W=1</code></td><td>Switches on the reward for real swing phases (0.05 to 0.5 s) instead of foot chatter.</td></tr></table>
<p>Runs with these switches, all on the P recipe, 4000 iterations:</p>
<table><tr><th>Run</th><th>Change</th><th>Where</th><th>Status (14 December, 00:15)</th></tr>
<tr><td>NJ</td><td>no-jump penalty only</td><td>rented notebook</td><td>trained; not yet on this page</td></tr>
<tr><td>AL</td><td>arm lock only</td><td>rented notebook</td><td>trained; has to be tested again (see the test error below)</td></tr>
<tr><td>NJAL</td><td>both</td><td>rented notebook; second seed on a second own computer</td><td><b>both seeds tested, results below</b></td></tr>
<tr><td>NJALS</td><td>both plus the step reward</td><td>rented notebook; second seed on a second own computer, finished on the own server</td><td><b>seed 1 tested, results below</b>; seed 2 in its tests</td></tr>
<tr><td>RS1</td><td>NJALS plus a small cost for putting a foot down again where it stood</td><td>own server</td><td><b>tested, results below</b></td></tr>
<tr><td>RS3</td><td>the same with a three times higher cost</td><td>own server</td><td>training</td></tr></table>
<p>From now on every result is reported with the share of time in the air and the arm movement next to the pass rate, and a clip is watched before a recipe is called a winner.</p>
@@NIGHT@@

<h2>Stage 2 and 3</h2>
<table><tr><th>stage</th><th>recipe</th><th>seed</th><th>score</th><th>robust</th><th>status</th></tr>{_st2 or "<tr><td colspan=6>not started</td></tr>"}</table>
<p>{"Best recipe for stage 3: " + " + ".join(_t["best"]) + "." if _t.get("best") else "The recipe for stage 3 is chosen when stage 2 is finished. If the no-jump and arm-lock runs work, they go into that recipe too."}</p>

<h2>Things to be careful with</h2><ul>
<li><b>Two seeds are few.</b> J scored 83 % and 76 %, P 80 % and 89 %. The ranking between recipes that are close together is not reliable.</li>
<li><b>ASSIST seed 2 scored 0 %, and that number is misleading.</b> Its robots do not fall over (0 % real falls) and 99.8 % reach the top at normal walking height. They fail because they sink into a deep squat once they stop at the goal: the pelvis drops below 0.40 m for more than half a second, which the test counts as a collapse. Seed 1 also squats at the goal, but less deeply (0.49 to 0.54 m), so it mostly passes. So ASSIST walks well and stands badly; the 0 % describes the stop, not the climb. A posture or stand-tall reward should remove it.</li>
<li><b>EDGE failed at this strength</b> (24 % and 0 %). The idea is from a recent paper and may work with a much weaker penalty; it also counts landings, and a hopping robot lands about 15 times per second, so it should be retried after the hopping is fixed.</li>
<li><b>The tests are single stairs in simulation.</b> Nothing here has run on the real robot.</li>
<li><b>One clip is one robot.</b> The percentages come from 512 robots per test.</li></ul>

<h2>Where the runs happen</h2>
<p>The own server (one 32 GB GPU) runs one training at a time and all tests. Rented notebooks with two 16 GB GPUs each run two trainings side by side. Only the stair task and the test scripts from this repository are used there.</p>
<p class="sub">Each change is explained in more detail on the techniques page.</p>"""
search = search.replace("@@BARS@@", fig(bars("Stage 1 score by candidate and seed", _c, _ser, ["seed 1", "seed 2"], 100, unit=" %", fmt="{:.0f}"), "Score of each candidate, two seeds. The baseline X2 is the first pair."))
search = search.replace("@@C1@@", fig(lines("Mean stair level during training: baseline and the candidates that train well", [("X2", "X2 baseline"), ("P", "P seed 1"), ("P2", "P seed 2"), ("J", "J"), ("SL", "SL"), ("S_s2", "S")], "level", 8, fmt="{:.0f}"), "Mean stair level (0 to 9). All of these climb at a similar pace and end near level 6. The level alone does not separate them; the strict tests do."))
search = search.replace("@@C2@@", fig(lines("Mean stair level during training: candidates with problems", [("X2", "X2 baseline"), ("G_s2", "G"), ("F2", "F2"), ("EDGE_s1", "EDGE seed 1"), ("EDGE_s2", "EDGE seed 2"), ("ASSIST_s1", "ASSIST seed 1"), ("ASSIST_s2", "ASSIST seed 2")], "level", 8, fmt="{:.0f}"), "The same for the candidates that scored worse or unstable, with the baseline in grey for comparison."))
search = search.replace("@@C3@@", fig(lines("Share of episodes that end in a fall during training", [("X2", "X2 baseline"), ("P", "P seed 1"), ("P2", "P seed 2"), ("J", "J"), ("SL", "SL"), ("S_s2", "S")], "fell", 100, unit=" %", fmt="{:.0f}", scale=100), "Share of training episodes that end in a fall. It stays high on purpose: the stair levels rise until the robot fails about as often as it succeeds."))
# ---- results of the night 13/14 December (data: night_cells.json = strict pass and fall share per test cell and run)
_nc = _json.load(open("night_cells.json"))
def _nv(run, cell):
    v = _nc.get(run, {}).get(cell)
    return None if v is None else 100 * v[0]
def _nm(runs, cell):
    v = [_nv(r, cell) for r in runs]; v = [x for x in v if x is not None]
    return sum(v) / len(v) if v else None
_NSC = ["up0.179_goal", "up0.22_goal", "down0.179_goal", "down0.22_goal", "H22_solid_up", "H22_solid_down", "F_gallery_model_solid_up", "F_gallery_model_solid_down"]
_NRB = ["B_lag100_up", "B_lag100_dn", "B_dropground0.3_up", "B_dropground0.3_dn", "B_blind0-0.3_up", "B_blind0-0.3_dn", "D_delay20_up", "D_delay20_dn"]
def _nscore(run, cells):
    v = [_nv(run, c) for c in cells]
    return None if None in v else sum(v) / len(v)
_NRUNS = [("v5_X2", "X2|baseline"), ("v5_P", "P|posture"), ("v5_R1", "R|seed 1"), ("v5_R2", "R|seed 2"), ("v7k_NJAL", "NJAL|seed 1")]
_NRUNS += [(r, n) for r, n in (("v7k_NJAL_s2", "NJAL|seed 2"), ("v7k_NJALS", "NJALS|seed 1"), ("v5_RS1", "RS1|place once")) if _nscore(r, _NSC) is not None and _nscore(r, _NRB) is not None]
_n1 = bars("Clean score and stress score by run", [n for _, n in _NRUNS],
           [[_nscore(r, _NSC) for r, _ in _NRUNS], [_nscore(r, _NRB) for r, _ in _NRUNS]],
           ["clean stairs (8 tests)", "with sensor and motor errors (8 tests)"], 100, unit=" %", fmt="{:.0f}")
_RB = [("B_lag100_up", "map 0.1 s|late, up"), ("B_lag100_dn", "map 0.1 s|late, down"), ("B_dropground0.3_up", "30 % holes|in map, up"), ("B_dropground0.3_dn", "30 % holes|in map, down"),
       ("B_blind0-0.3_up", "blind strip|at feet, up"), ("B_blind0-0.3_dn", "blind strip|at feet, down"), ("D_delay20_up", "motors 20 ms|late, up"), ("D_delay20_dn", "motors 20 ms|late, down")]
_n2 = bars("Stress tests one by one: baseline, posture recipe, robustness recipe R", [n for _, n in _RB],
           [[_nv("v5_X2", c) for c, _ in _RB], [_nv("v5_P", c) for c, _ in _RB], [_nm(["v5_R1", "v5_R2"], c) for c, _ in _RB]],
           ["X2 baseline", "P posture", "R (mean of 2 seeds)"], 100, unit=" %", fmt="{:.0f}", w=760)
_ST = [("up0.10_goal", "10 cm|up"), ("up0.179_goal", "17.9 cm|up"), ("up0.22_goal", "22 cm|up"), ("down0.10_goal", "10 cm|down"), ("down0.179_goal", "17.9 cm|down"), ("down0.22_goal", "22 cm|down"),
       ("F_gallery_model_solid_up", "long stair|up"), ("F_gallery_model_solid_down", "long stair|down")]
_n3 = bars("Clean stairs by height and direction", [n for _, n in _ST],
           [[_nv("v5_P", c) for c, _ in _ST], [_nv("v7k_NJAL", c) for c, _ in _ST], [_nv("v7k_NJALS", c) for c, _ in _ST]],
           ["P posture", "NJAL", "NJALS"], 100, unit=" %", fmt="{:.0f}", w=760)
_n4 = bars("Share of time with both feet in the air, going up the 17.9 cm stair", ["X2|baseline", "J|calm joints", "P|posture", "NJAL|no-jump + arm lock", "NJALS|+ real steps", "RS1|+ place once", "a normal|walk"],
           [[28, 16, 11, 2.2, 1.7, 2.4, 0]], ["both feet in the air"], 32, unit=" %", fmt="{:.0f}", w=620)
_SL = [("flat_p0.2", "flat,|0.2 m/s"), ("flat_p0.5", "flat,|0.5 m/s"), ("up0.179_p0.2", "17.9 cm up,|0.2 m/s"), ("up0.179_p0.5", "17.9 cm up,|0.5 m/s"), ("up0.179_p0.8", "17.9 cm up,|0.8 m/s")]
_n5 = bars("Pass rate by commanded speed", [n for _, n in _SL],
           [[_nv("v5_P", c) for c, _ in _SL], [_nv("v7k_NJAL", c) for c, _ in _SL], [_nv("v7k_NJALS", c) for c, _ in _SL], [_nv("v5_RS1", c) for c, _ in _SL]],
           ["P posture", "NJAL", "NJALS", "RS1 place once"], 100, unit=" %", fmt="{:.0f}", w=620)
_n6 = bars("How often one foot is put down on one step, going up the 17.9 cm stair", ["P|posture", "NJAL", "NJALS", "RS1|place once", "a person"],
           [[2.43, 2.72, 1.95, 1.80, 1.0], [0.0, 0.19, 0.0, 0.0, 0.0]], ["touchdowns per foot and step", "of these: foot lifted and placed again"], 3, fmt="{:.2f}", w=620)
_n7 = bars("Clean stairs by height and direction: NJALS and RS1", [n for _, n in _ST],
           [[_nv("v7k_NJALS", c) for c, _ in _ST], [_nv("v5_RS1", c) for c, _ in _ST]],
           ["NJALS", "RS1 place once"], 100, unit=" %", fmt="{:.0f}", w=760)
_n8 = bars("Stress tests one by one: NJALS and RS1", [n for _, n in _RB],
           [[_nv("v7k_NJALS", c) for c, _ in _RB], [_nv("v5_RS1", c) for c, _ in _RB]],
           ["NJALS", "RS1 place once"], 100, unit=" %", fmt="{:.0f}", w=760)
_n9 = bars("Pass rate by commanded speed: NJALS and RS1", [n for _, n in _SL],
           [[_nv("v7k_NJALS", c) for c, _ in _SL], [_nv("v5_RS1", c) for c, _ in _SL]],
           ["NJALS", "RS1 place once"], 100, unit=" %", fmt="{:.0f}", w=620)
_n10 = bars("Swing time of one foot and time for the six steps, 17.9 cm stair", ["typical swing|of one foot", "six steps|up", "six steps|down"],
           [[0.01, 3.1, 3.0], [0.20, 3.4, 2.6]], ["NJALS", "RS1 place once"], 4, unit=" s", fmt="{:.2f}", w=520)
def _pc(x): return "&ndash;" if x is None else f"{x:.0f} %"
_night = f"""
<h2>Results of the night 13/14 December</h2>
<p class="sub">Three new things were tested: the walking-style runs NJAL (no-jump penalty and locked arms) and NJALS (the same plus a reward for real steps), and the robustness recipe R. <b>NJALS is the best policy so far.</b> Simulation only, 512 robots per test, strict pass rule.</p>
<h3>The picture in one chart</h3>
{fig(_n1, "Blue: mean pass rate on eight clean stair tests. Orange: mean pass rate on eight tests with one error switched on (late or patchy height map, blind strip in front of the feet, late motors). A policy for the real robot needs both bars high. R trades clean-stair score for robustness. NJAL keeps the clean score of P and is a little more robust. NJALS is the highest on both.")}
<table><tr><th>Run</th><th>What it is</th><th>Clean stairs</th><th>With errors</th></tr>
<tr><td>X2</td><td>baseline</td><td class="n">{_pc(_nscore("v5_X2", _NSC))}</td><td class="n">{_pc(_nscore("v5_X2", _NRB))}</td></tr>
<tr><td>P</td><td>baseline + normal posture</td><td class="n">{_pc(_nscore("v5_P", _NSC))}</td><td class="n">{_pc(_nscore("v5_P", _NRB))}</td></tr>
<tr><td>R seed 1</td><td rowspan="2">P + calm joints (J), without body-speed input, with 5 past readings, trained with growing sensor and motor errors (ADR), 6000 iterations</td><td class="n">{_pc(_nscore("v5_R1", _NSC))}</td><td class="n">{_pc(_nscore("v5_R1", _NRB))}</td></tr>
<tr><td>R seed 2</td><td class="n">{_pc(_nscore("v5_R2", _NSC))}</td><td class="n">{_pc(_nscore("v5_R2", _NRB))}</td></tr>
<tr><td>NJAL seed 1</td><td>P + no-jump penalty + locked arms</td><td class="n">{_pc(_nscore("v7k_NJAL", _NSC))}</td><td class="n">{_pc(_nscore("v7k_NJAL", _NRB))}</td></tr>
<tr><td>NJAL seed 2</td><td>the same, second seed, trained on a second own computer</td><td class="n">{_pc(_nscore("v7k_NJAL_s2", _NSC))}</td><td class="n">{_pc(_nscore("v7k_NJAL_s2", _NRB))}</td></tr>
<tr><td><b>NJALS seed 1</b></td><td>NJAL + reward for real swing phases</td><td class="n"><b>{_pc(_nscore("v7k_NJALS", _NSC))}</b></td><td class="n"><b>{_pc(_nscore("v7k_NJALS", _NRB))}</b></td></tr></table>

<h3>NJAL: does it stop hopping?</h3>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/P_vs_NJAL_up.mp4"></video><figcaption>Going up the 17.9 cm stair. Left: P, the recipe before. Right: NJAL. One robot each. The arms of NJAL stay at the sides; P holds them forward.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/P_vs_NJAL_down.mp4"></video><figcaption>Going down the same stair.</figcaption></figure>
{fig(_n4, "Measured on 256 robots going up the 17.9 cm stair. With the no-jump penalty the time with both feet in the air falls from 11 % (P) to 2 %.")}
<table><tr><th>Measured going up 17.9 cm</th><th>P</th><th>NJAL</th><th>NJALS</th><th>a normal walk</th></tr>
<tr><td>Both feet in the air</td><td class="n">11 %</td><td class="n">2 %</td><td class="n">2 %</td><td class="n">0 %</td></tr>
<tr><td>Touchdowns per second</td><td class="n">14</td><td class="n">14</td><td class="n">11</td><td class="n">about 2</td></tr>
<tr><td>Arm joints away from the normal pose</td><td class="n">not measured</td><td class="n">0.03 rad</td><td class="n">0.03 rad</td><td></td></tr></table>
<ul><li><b>The hopping is mostly gone, and the arms are still.</b></li>
<li><b>The feet still patter.</b> 14 touchdowns per second is seven times a normal walk. The robot no longer leaves the ground, but it still taps its feet very fast instead of taking long steps. The run NJALS adds a reward for real swing phases against exactly this (next part).</li>
<li><b>The second seed agrees</b>: 2 % of the time in the air, arms still (0.04 rad), 15 touchdowns per second; {_pc(_nscore("v7k_NJAL_s2", _NSC))} on clean stairs and {_pc(_nscore("v7k_NJAL_s2", _NRB))} with errors.</li>
<li><b>It costs little on clean stairs</b> (next chart): NJAL is close to P on most stairs and worse on the highest step going up (73 % against 86 %).</li></ul>
{fig(_n3, "Pass rate on clean stairs. NJAL stays close to P. NJALS is at or above both on every stair, and far above them going down the 22 cm step and the long stair.")}

<h3>NJALS: a reward for real steps makes it the best policy so far</h3>
<p>NJALS is NJAL plus one switch: a reward for swing phases of 0.05 to 0.5 s, so a foot that really travels is paid and a foot that only taps is not. One run, one seed.</p>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJAL_vs_NJALS_up.mp4"></video><figcaption>Going up the 17.9 cm stair. Left: NJAL. Right: NJALS. One robot each.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJAL_vs_NJALS_down.mp4"></video><figcaption>Going down the same stair.</figcaption></figure>
<ul><li><b>Clean stairs: {_pc(_nscore("v7k_NJALS", _NSC))}</b> (P {_pc(_nscore("v5_P", _NSC))}, NJAL {_pc(_nscore("v7k_NJAL", _NSC))}). Going down 22 cm it passes {_pc(_nv("v7k_NJALS", "down0.22_goal"))} where P and NJAL pass about 72 %; on the long stair down {_pc(_nv("v7k_NJALS", "F_gallery_model_solid_down"))} against {_pc(_nv("v5_P", "F_gallery_model_solid_down"))} and {_pc(_nv("v7k_NJAL", "F_gallery_model_solid_down"))}.</li>
<li><b>With errors: {_pc(_nscore("v7k_NJALS", _NRB))}</b>, above recipe R ({_pc(_nscore("v5_R2", _NRB))} for its better seed), although NJALS was not trained with these errors. With motors 20 ms late it still passes {_pc(_nv("v7k_NJALS", "D_delay20_up"))} going up (P {_pc(_nv("v5_P", "D_delay20_up"))}).</li>
<li><b>Still open:</b> a blind strip in front of the feet going up ({_pc(_nv("v7k_NJALS", "B_blind0-0.3_up"))}), motors 40 ms late ({_pc(_nv("v7k_NJALS", "D_delay40_up"))}), and slow commands (below).</li></ul>

<h3>Does the foot stay where it is put?</h3>
<p>Watching the clips showed one more thing the scores do not see: the robot often puts a foot down on a step and then puts it down again on the same step to keep its balance. A person places the foot once and holds. Counted on 256 robots:</p>
{fig(_n6, "Blue: how often one foot touches down on one step. Orange: the part of these where the foot was really lifted (more than 0.06 s and 3 cm) and placed again. The rest are short bounces: the foot loses contact for a few milliseconds and comes back down.")}
<ul><li><b>All three bounce on the foot</b>: 2 to 2.7 touchdowns per foot and step where a person has one.</li>
<li><b>NJAL also really re-steps</b> on about one step in five. The no-jump penalty stopped the hopping, and the robot found another way to correct its balance.</li>
<li><b>NJALS is the closest to a person</b> (1.95, no real re-steps), but it still bounces about once per step.</li>
<li><b>Next:</b> a new switch, <code>RESTEP_W</code>, makes every touchdown cost reward when the foot comes down within 6 cm of where it last stood. A normal step moves the foot much further, so walking is not punished. Two runs on top of NJALS (cost 0.1 and 0.3 per re-step): RS1 is tested (next part), RS3 is training. The risk is a robot that prefers to stand still.</li></ul>

<h3>RS1: a cost for putting the foot down again</h3>
<p>RS1 is NJALS plus the new switch at the small cost (0.1 per re-step), trained from the start for 4000 iterations. One run, one seed.</p>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJALS_vs_RS1_up.mp4"></video><figcaption>Going up the 17.9 cm stair. Left: NJALS. Right: RS1. One robot each.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJALS_vs_RS1_down.mp4"></video><figcaption>Going down the same stair.</figcaption></figure>
{fig(_n9, "At a command of 0.2 m/s NJALS steps in place and does not arrive. RS1 walks: 99 % on flat ground and 28 % up the stair. At 0.5 and 0.8 m/s both pass.")}
{fig(_n10, "Left: how long one foot is in the air per step. NJALS only taps (0.01 s); RS1 takes a real step (0.20 s). Right: time for the six steps of the stair. RS1 is a little slower going up and faster going down.")}
{fig(_n7, "Going up, RS1 is as good as NJALS. Going down the 22 cm step and the long stair it is clearly worse.")}
{fig(_n8, "With one error switched on, on the 17.9 cm stair. RS1 is a little better going up and worse going down (blind strip, late motors). Neither survives a blind strip in front of the feet going up.")}
<table><tr><th>Going up 17.9 cm, unless noted</th><th>NJALS</th><th>RS1</th><th>a person</th></tr>
<tr><td>Touchdowns per foot and step</td><td class="n">1.95</td><td class="n">1.80</td><td class="n">1.0</td></tr>
<tr><td>Foot lifted and placed again on the same step</td><td class="n">0</td><td class="n">0</td><td class="n">0</td></tr>
<tr><td>Typical swing time of one foot</td><td class="n">0.01 s</td><td class="n">0.20 s</td><td></td></tr>
<tr><td>Both feet in the air</td><td class="n">1.7 %</td><td class="n">2.4 %</td><td class="n">0 %</td></tr>
<tr><td>Speed on the stair, up / down</td><td class="n">0.60 / 0.65 m/s</td><td class="n">0.55 / 0.76 m/s</td><td></td></tr>
<tr><td>Clean stairs (8 tests)</td><td class="n">{_pc(_nscore("v7k_NJALS", _NSC))}</td><td class="n">{_pc(_nscore("v5_RS1", _NSC))}</td><td></td></tr>
<tr><td>With errors (8 tests)</td><td class="n">{_pc(_nscore("v7k_NJALS", _NRB))}</td><td class="n">{_pc(_nscore("v5_RS1", _NRB))}</td><td></td></tr>
<tr><td>0.2 m/s command, flat / stair up</td><td class="n">{_pc(_nv("v7k_NJALS", "flat_p0.2"))} / {_pc(_nv("v7k_NJALS", "up0.179_p0.2"))}</td><td class="n">{_pc(_nv("v5_RS1", "flat_p0.2"))} / {_pc(_nv("v5_RS1", "up0.179_p0.2"))}</td><td></td></tr></table>
<ul><li><b>The steps become real steps.</b> The typical swing of a foot grows from a tap of 0.01 s to 0.20 s. The bouncing goes down a little (1.95 to 1.80 touchdowns per foot and step) but does not go away.</li>
<li><b>Slow walking suddenly works</b>: {_pc(_nv("v5_RS1", "flat_p0.2"))} on flat ground at 0.2 m/s, where NJALS passes {_pc(_nv("v7k_NJALS", "flat_p0.2"))}. With the foot no longer bouncing, the robot can take slow steps. It walks 0.24 m/s for a 0.2 m/s command. Up the stair at 0.2 m/s it passes {_pc(_nv("v5_RS1", "up0.179_p0.2"))}; a quarter of the robots touch a step edge with a shin there.</li>
<li><b>It costs some reliability, mostly going down</b>: {_pc(_nv("v5_RS1", "down0.22_goal"))} going down 22 cm (NJALS {_pc(_nv("v7k_NJALS", "down0.22_goal"))}) and {_pc(_nv("v5_RS1", "F_gallery_model_solid_down"))} on the long stair down (NJALS {_pc(_nv("v7k_NJALS", "F_gallery_model_solid_down"))}). Going up it is as good as NJALS.</li>
<li><b>For the real robot RS1 may be the better choice</b>, because a planner sends slow commands near obstacles and NJALS cannot follow them. One seed only; the stronger cost (RS3) is training.</li></ul>
<h3>A new weak spot: slow commands</h3>
{fig(_n5, "The same policies at different commanded speeds. At 0.2 m/s NJAL and NJALS pass 12 % and 3 % on flat ground and 0 % on the stair. The robots do not fall; they do not arrive. RS1 (the place-once cost) passes 99 % on flat ground at 0.2 m/s.")}
<p>The policies are trained with commands of 0.5 to 0.8 m/s, so 0.2 m/s is outside what they have seen. P is already weak there on the stair (10 %); NJAL and NJALS are also weak on flat ground, so the new rewards make slow walking harder. A planner on the real robot will send slow commands near obstacles, so the training range has to reach down to them. RS1 shows that the bouncing feet are part of the problem: without them the same training range already walks slowly on flat ground. The automatic recipe search that starts next trains on 0.2 to 0.8 m/s.</p>

<h3>Recipe R: robust, but it does not climb well yet</h3>
{fig(_n2, "Each group is one error switched on, on a stair of 17.9 cm. R is trained with these errors and keeps 80 to 93 % going down where X2 and P drop to about 50 %. Going up, R helps with a late map; holes in the map stay hard for all three, and a blind strip in front of the feet stays near zero.")}
<ul><li><b>Going down with errors, R is clearly better</b>: 80 to 93 % against 44 to 76 % for X2 and P.</li>
<li><b>Going up on clean stairs, R is clearly worse</b>: {_pc(_nm(["v5_R1", "v5_R2"], "up0.179_goal"))} on 17.9 cm (P: {_pc(_nv("v5_P", "up0.179_goal"))}) and {_pc(_nm(["v5_R1", "v5_R2"], "up0.22_goal"))} on 22 cm (P: {_pc(_nv("v5_P", "up0.22_goal"))}). Without the body speed as an input the policy has to work its speed out itself, and nothing in the training checks that it does (see the techniques page).</li>
<li><b>The two seeds differ</b> ({_pc(_nscore("v5_R1", _NSC))} and {_pc(_nscore("v5_R2", _NSC))} on clean stairs), so single differences of a few points mean little.</li>
<li><b>Nothing survives a blind strip going up.</b> This matters for the real robot, whose laser scanner does not see the floor directly in front of the feet.</li></ul>

<h3>A test error that was found and fixed</h3>
<p>The first test of NJAL and NJALS on the rented notebook showed 100 % falls in every test. The policies were not at fault. The arm lock is built into the task as a reward term, and both test scripts remove all reward terms before they run. So the tests ran with free arm motors that the policy had never controlled. The tests now keep the arm lock, and the numbers above are from the repeated test. A second error in the stress test (a crash with the 5-reading memory of recipe R) was fixed the same evening; the R numbers above include the repeated tests.</p>
"""
search = search.replace("@@NIGHT@@", _night)
page("search.html", "recipe search", search)


# ---------------- next page: what to train next (a plan, written 13 Dec 2026)
_nx_css = """<style>
.q3{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:12px;margin:1em 0}
.q3>div{background:var(--card);border:2px solid var(--line);border-radius:10px;padding:12px 14px}
.q3 h3{margin:0 0 2px;font-size:1.05rem} .q3 .q{color:var(--mut);font-size:.88rem;font-style:italic;margin:0 0 8px}
.q3 .arm{border:1px solid var(--line);border-radius:7px;padding:6px 9px;margin:6px 0;font-size:.9rem;background:var(--bg)}
.tg{display:inline-block;border-radius:4px;font-size:.7rem;padding:0 5px;margin-left:5px;border:1px solid var(--mut);color:var(--mut)}
.flow{text-align:center;color:var(--mut);margin:.3em 0}
.note{background:var(--card);border:1px dashed var(--a);border-radius:10px;padding:10px 14px;margin:1em 0}
</style>"""
nextp = _nx_css + """<h1>What to train next: a plan for a large run</h1>
<p><b>This page is a plan, not a result.</b> It was written on 13 December 2026 after stage 1 of the recipe search, after watching the clips, and after reading the techniques page again. It answers one question: if a lot of computing power were available (a university cluster), what would be the most useful things to train? Nothing on this page has been run unless it says so.</p>

<h2>1. Where we stand</h2>
<p>Stage 1 of the recipe search trained ten ideas, each alone on the baseline recipe, two seeds each (see the recipe search page). In short:</p>
<ul>
<li><b>Normal posture (P)</b> is the only clear gain: 85 % mean score against 75 % for the baseline. <b>Calm joints (J)</b> is second with 79 %.</li>
<li>Slower commands, stand tall and the softer knee rule give no clear gain. The fixed gait clock and the stronger fail penalty make it worse.</li>
<li>Two ideas taken from recent papers, the <b>helper force (ASSIST)</b> and <b>safe foot placement (EDGE)</b>, scored badly or unstably. This page argues that both were tested in a weaker form than in the papers.</li>
<li>Going up is nearly solved. The points are lost going <b>down</b> 22 cm steps and the long stair.</li>
</ul>

<h2>2. Five things we learned on 13 December</h2>
<h3>2.1 The robots hop</h3>
<p>The strict test checks: reached the top, facing forward, upright, no fall, no knock. It does not check <i>how</i> the robot walks. Watching the clips showed hopping and arms used as balance weights. Measured on 256 robots going up the 17.9 cm stair:</p>
<table><tr><th>Policy</th><th>both feet in the air</th><th>touchdowns per second</th></tr>
<tr><td>Baseline X2</td><td>28 % of the time</td><td>16</td></tr>
<tr><td>Calm joints J</td><td>16 %</td><td>13</td></tr>
<tr><td>Safe foot placement EDGE (two seeds)</td><td>12 %, 10 %</td><td>15, 11</td></tr>
<tr><td>Normal posture P</td><td>11 %</td><td>14</td></tr>
<tr><td><b>Helper force ASSIST (two seeds)</b></td><td><b>2 %, 6 %</b></td><td>15, 16</td></tr>
<tr><td><i>a normal walk</i></td><td><i>0 %</i></td><td><i>about 2</i></td></tr></table>
<p>Why it happens: no reward term punishes having both feet off the ground, and the reward for real steps has weight 0 in the configuration we build on. A fast patter of tiny hops is a cheap way to follow a speed command, so the training finds it.</p>
<h3>2.2 The helper force gives the calmest walk</h3>
<p>ASSIST has by far the least time in the air. A likely reason: early in training the force carries half the weight, so the robot can take slow, full steps onto high stairs without falling, and it keeps that habit.</p>
<h3>2.3 ASSIST's score of 0 % on seed 2 is misleading</h3>
<p>Its robots do not fall over (0 % real falls) and 99.8 % reach the top at normal walking height. They fail because they sink into a deep squat once they stop at the goal: the pelvis drops below 0.40 m for more than half a second, which the test counts as a collapse. Seed 1 squats too, less deeply. So ASSIST walks well and stands badly.</p>
<h3>2.4 EDGE had not finished learning</h3>
<p>The mean stair level of the EDGE runs was 4.7 at iteration 2000, 5.0 at 3000 and 5.5 at 4000, still rising. The baseline was flat at 5.5, 5.6, 5.7. EDGE was judged at a point where it was still improving.</p>
<h3>2.5 Two seeds are not enough to rank close recipes</h3>
<p>The same recipe differs by 5 to 12 points between two seeds. A difference of 2 or 3 points between two recipes means nothing with two seeds.</p>

<h2>3. What reading the techniques page again showed</h2>
<p>The techniques page explains fourteen methods from recent papers. Comparing them with what we actually ran gives five points.</p>
<h3>3.1 Our EDGE is not the paper's penalty</h3>
<table><tr><th></th><th>Paper (Jiang et al., technique 12.1)</th><th>Ours (EDGE)</th></tr>
<tr><td>When it acts</td><td>at every moment of the swing</td><td>once, at the moment the foot lands</td></tr>
<tr><td>Riser part</td><td>grows with how fast the foot moves toward the riser and how close it is</td><td>yes or no: is the ground 5 cm ahead of the toe more than 3 cm above the sole</td></tr>
<tr><td>Edge part</td><td>edge under the front half of the foot, only when the foot is low</td><td>yes or no: ground more than 3 cm below the sole under the front or the heel</td></tr>
<tr><td>Result</td><td>top stair level at about iteration 3000, against level 6 at 4000 without it</td><td>slower than the baseline, 24 % and 0 %</td></tr></table>
<p>A penalty that acts all the time tells the policy during the swing that the foot is heading for a bad place, so it can correct. A penalty at landing only says "that was bad" afterwards, about 15 times a second, with no hint what to change. That explains slow learning. The paper also used a human-motion prior (see 3.3), so its robot took normal steps to begin with.</p>
<h3>3.2 Our ASSIST is not the paper's helper force</h3>
<p>In the paper (Heyrman et al., technique 12.2) the force depends on the <b>mean stair level of all robots</b>: when the whole population has learned, the help ends for everyone. In our version it depends on <b>each robot's own level</b>. Robots on easy levels, including flat ground, keep getting half their weight carried for the whole training. That may be why both ASSIST seeds stand badly at the goal: on the easy ground where they learned to stop, they never carried their full weight.</p>
<h3>3.3 The closest papers get a normal walk from human motion, not from penalties</h3>
<p>Two of the papers closest to our setup use an adversarial motion prior (AMP, technique 12.9). A second network, the judge, sees short pieces of motion and learns to tell recorded human walking from the robot's motion. The policy is rewarded when the judge cannot tell the difference. This gives the rhythm of the legs and the swing of the arms in one term, without writing a rule for each. Our no-jump penalty and arm lock are the cheap substitute. The techniques page already said: if the hand-written terms fail, AMP is next.</p>
<h3>3.4 Long training drifts into a squat</h3>
<p>Two earlier runs trained for 12 000 iterations kept reaching the top in 99.5 to 100 % of the tests, but the pelvis rise on a 1.07 m stair fell from 0.93 m to 0.58 m and 0.74 m. A squat is safer against falls, so long training moves there unless something pays for standing tall. Any plan with long runs needs a guard for this.</p>
<h3>3.5 The policy looks at too much</h3>
<p>Our policy reads 693 height cells around the robot. The narrow long stair failed (0 to 4 %) because of the cells at the sides of the stair. In the paper of technique 12.2 the policy reads only two small patches of 7 &times; 7 cells around the next two footholds, and reaches the same stair level in about 3.5 times fewer iterations.</p>

<h2>4. The plan: three questions</h2>
<p>A first draft of this plan tested every on/off combination of eight small switches (256 recipes). That would mostly have re-tested ideas that already gave no clear gain. The plan below asks three separate questions. Inside each question a few alternatives ("arms") are compared with each other.</p>
<div class="q3">
<div><h3>A. How do we get a real walk?</h3><p class="q">Today: 10 to 28 % of the time in the air, arms used for balance.</p>
<div class="arm"><b>A1 Hand-written rules</b><span class="tg">running</span><br>no-jump penalty, arm lock, step reward</div>
<div class="arm"><b>A2 Human walking as teacher (AMP)</b><span class="tg">new</span><br>a judge network rewards motion that looks like recorded walking</div>
<div class="arm"><b>A3 A clock whose rhythm the policy chooses</b><span class="tg">new</span><br>the fixed clock scored 59 %</div>
<div class="arm"><b>A4 Posture rules without data</b><span class="tg">new</span><br>straight knee in stance, arms swing with the legs</div></div>
<div><h3>B. How do we teach foot placement?</h3><p class="q">Today: EDGE acts once per landing and learned slowly.</p>
<div class="arm"><b>B1 EDGE as in the paper</b><span class="tg">new</span><br>a penalty at every moment of the swing</div>
<div class="arm"><b>B2 ASSIST as in the paper</b><span class="tg">new</span><br>help tied to the mean level of all robots</div>
<div class="arm"><b>B3 ASSIST + EDGE as they are</b><span class="tg">queued</span><br>8000 iterations, then B1 + B2 together</div>
<div class="arm"><b>B4 Double share of descents</b><span class="tg">new</span><br>going down is where points are lost</div></div>
<div><h3>C. What should the policy look at?</h3><p class="q">Today: 693 map cells and the true body speed.</p>
<div class="arm"><b>C1 Only the next two footholds</b><span class="tg">new</span><br>two small map patches instead of the whole map</div>
<div class="arm"><b>C2 Real-robot inputs with a speed estimator</b><span class="tg">new</span><br>no body speed, 5 steps of history, a small estimating network</div>
<div class="arm"><b>C3 Teacher and student</b><span class="tg">new</span><br>the best clean policy teaches one with poor inputs</div></div>
</div>
<p class="flow">&#9660; each arm: 5 seeds, 8000 iterations, compared inside its own question &#9660; the winners are combined &#9660; robot errors are added &#9660; final check</p>

<h2>5. Question A in detail: how do we get a real walk?</h2>
<h3>A1 Hand-written rules (running now)</h3>
<p><b>What.</b> Three switches added to the task file on 13 December. No-jump: every moment with neither foot on the ground costs reward (weight &minus;5, so one second in the air costs more than one second of full-speed progress pays). Arm lock: the policy's commands to shoulders, elbows and wrists are multiplied by zero, so the motors hold the arms in the normal pose. Step reward: the stock term that pays for swing phases of 0.05 to 0.5 s is switched on.</p>
<p><b>Why first.</b> They are a few lines each and already written. Four runs with them are training (no-jump alone, arm lock alone, both, both plus step reward).</p>
<p><b>Risk.</b> A penalty forbids one bad habit and the training may find the next one: shuffling without lifting the feet, or standing still. A locked arm also cannot swing naturally, and a robot that cannot use its arms may fall more often when pushed.</p>
<p><b>It worked if</b> air time is under 2 %, touchdowns are near 2 per second, and the strict score does not drop by more than a few points.</p>
<h3>A2 Human walking as the teacher (AMP)</h3>
<p><b>What.</b> Recorded human walking and stair climbing, fitted to the G1's joints, plus a judge network that trains next to the policy. The policy gets a style reward when the judge takes its motion for human. The task rewards (reach the goal, follow the command) stay.</p>
<p><b>Why.</b> It is how the two closest papers get a walk that looks normal on stairs. It replaces a growing list of hand rules with one learned term.</p>
<p><b>What it needs.</b> Motion clips: walking on flat ground, and if possible going up and down stairs. Whether we have usable clips is the first thing to check. A judge network, a second loss, and a mix weight between task reward and style reward that has to be tuned.</p>
<p><b>Risk.</b> If the clips contain only flat walking, the style reward pulls against the high knee lift that 22 cm steps need. One of the papers therefore uses the prior only where it helps. AMP trainings can also be unstable.</p>
<p><b>Cost.</b> Large: new data handling and a second network. Several days of work before the first run.</p>
<h3>A3 A clock whose rhythm the policy chooses</h3>
<p><b>What.</b> Our gait clock ticks at a fixed 0.8 Hz and the policy is paid for putting its feet down in time with it. It scored 59 %, worse than no clock. On stairs the step length is fixed by the stair, so at a given speed the step rhythm is fixed too, and a clock with the wrong rhythm fights the stairs. In the paper of technique 12.6 the policy has one more output that speeds the clock up or slows it down.</p>
<p><b>Cost.</b> Small: one more action and the clock update.</p>
<p><b>Risk.</b> The policy may learn to run the clock very fast, which is hopping again. It needs a limit on the frequency.</p>
<h3>A4 Posture rules without data</h3>
<p><b>What.</b> Two rules from a paper on G1 walking (Peng et al.): the knee of the standing leg should be nearly straight, and each arm should swing with the opposite leg. Unlike the arm lock, the arms move, but in the normal way.</p>
<p><b>Cost.</b> Small: two reward terms.</p>

<h2>6. Question B in detail: how do we teach foot placement?</h2>
<h3>B1 EDGE as in the paper</h3>
<p><b>What.</b> Rewrite the penalty so it acts during the swing. Riser part: (speed of the foot toward the nearest riser in front of it) &times; (how close it is, from 0 far to 1 touching). Edge part: (how far a step edge lies under the front half of the foot) &times; (how low the foot is). Both are zero when the foot is high or far from a riser.</p>
<p><b>What it needs.</b> The height of the ground in a small grid under and in front of each foot (we already have rays under each foot for the present version) and the foot's velocity.</p>
<p><b>Unknowns.</b> The paper does not state the distance thresholds or the two weights. They have to be found by a small sweep.</p>
<p><b>It worked if</b> the stair level rises at least as fast as the baseline and shin and toe knocks go down.</p>
<h3>B2 ASSIST as in the paper</h3>
<p><b>What.</b> One line: the force uses the mean stair level of all robots instead of each robot's own level. When the population passes level 4, nobody is helped any more, on any ground.</p>
<p><b>It worked if</b> the calm walk stays (air time near 2 %) and the squat at the goal disappears, on both seeds.</p>
<h3>B3 ASSIST + EDGE as they are (queued)</h3>
<p>The combination in its present form, trained for 8000 iterations instead of 4000, because EDGE was still rising. It tests the idea directly and cheaply. If it works, B1 and B2 should work better; if it fails, we know the present forms are not enough.</p>
<h3>B4 Double share of descents</h3>
<p><b>What.</b> Half of the straight stairs in training go up and half go down. Going down 22 cm is where the good recipes lose their points (51 to 74 % against 92 to 99 % going up). Giving descents twice the share spends more of the training where it is weak.</p>
<p><b>Risk.</b> Going up may get worse. The per-test table shows both.</p>

<h2>7. Question C in detail: what should the policy look at?</h2>
<h3>C1 Only the next two footholds</h3>
<p><b>What.</b> A small network guesses where the next two footsteps will land. The policy gets the height map only in two patches of 7 &times; 7 cells around these points: 102 numbers instead of 693. The guessing network is trained on where the feet really landed in the last rollouts.</p>
<p><b>Why.</b> Faster learning in the paper, and the policy can no longer be confused by cells far from its feet, which is what broke the narrow long stair.</p>
<p><b>Risk.</b> The paper's foothold network uses the body speed, which the real robot does not have. It has to be tested together with C2.</p>
<p><b>Cost.</b> Medium: a new network and a new policy input.</p>
<h3>C2 Real-robot inputs with a speed estimator</h3>
<p><b>What.</b> The policy loses the true body speed and gets its last 5 sensor readings. A small extra network is trained to estimate the body speed from this history, with the simulator's true speed as its target; the policy gets the estimate.</p>
<p><b>Why.</b> The real G1 has no direct measurement of its body speed, and our stress test showed the reference policy breaks without it. Stage 3 of the recipe search removes the speed without an estimator; this arm tests whether the estimator is worth its cost.</p>
<h3>C3 Teacher and student</h3>
<p><b>What.</b> First train a teacher with perfect information (we have such policies). Then train a student that gets only what the real robot has: old, incomplete, shifted maps, no body speed, delayed motors. The student is trained to give the same action as the teacher in the same situation.</p>
<p><b>Why.</b> Our earlier runs that learned directly with all robot errors switched on reached only 6 % going up. Copying a teacher is a much easier learning problem than finding the behaviour from poor inputs.</p>
<p><b>Cost.</b> Large: a second training stage.</p>

<h2>8. How the arms are compared</h2>
<table><tr><th>Setting</th><th>Now</th><th>In the large run</th><th>Why</th></tr>
<tr><td>Seeds per arm</td><td>2</td><td>5, later 10</td><td>seeds differ by 5 to 12 points</td></tr>
<tr><td>Iterations</td><td>4000</td><td>8000</td><td>EDGE was still improving at 4000</td></tr>
<tr><td>Robots</td><td>2048</td><td>2048; 8192 for the finalists</td><td>the papers use 4096 to 8192</td></tr>
<tr><td>What is reported</td><td>score, robust</td><td>score, robust, air time, touchdowns per second, arm motion, pelvis height over training</td><td>the score alone missed the hopping and would miss the squat</td></tr>
<tr><td>Clips</td><td>after the fact</td><td>the best runs of every arm are rendered and watched before they move on</td><td>a person saw in one minute what the numbers had missed</td></tr></table>
<div class="note"><b>Walking rule.</b> A run only counts as good if it passes the strict stair tests <b>and</b> walks: under 2 % of the time with both feet in the air, about 2 touchdowns per second, arms still or swinging normally. <b>Squat guard.</b> Long training (20 000 iterations and more) is only used for recipes with a posture term, the pelvis height is logged, and the run is judged at the point before the pelvis starts to sink.</div>

<h2>9. After the three questions</h2><ol>
<li><b>Tune the strengths</b> of the winning arms (penalty weights, thresholds, when the helper force ends): about 4 values each, 5 seeds.</li>
<li><b>Combine the winners:</b> the best arm of A with the best of B and the best of C, with normal posture (P) and calm joints (J) on or off. About 12 recipes, 10 seeds each.</li>
<li><b>Add the robot errors:</b> the best 3 recipes with errors that grow by themselves (motor delay, old map, missing cells, blind strip, map offset, noise) and with pushes. 10 seeds, 20 000 iterations, with the squat guard.</li>
<li><b>Final check</b> of one or two winners: every stair shape up and down with 2000 robots each, all stress tests, a replay in a second physics engine, and driven by a path planner's commands. Only then is a policy a candidate for a test on the real robot, in a safety harness and started by a person.</li></ol>

<h2>10. How much computing it needs</h2>
<table><tr><th>Part</th><th>Runs</th><th>GPU-hours (estimate)</th></tr>
<tr><td>Three questions: 11 arms &times; 5 seeds, 8000 iterations</td><td>55</td><td>about 200</td></tr>
<tr><td>Tune the strengths</td><td>about 60</td><td>about 150</td></tr>
<tr><td>Combine the winners: 12 recipes &times; 10 seeds</td><td>120</td><td>about 300</td></tr>
<tr><td>Robot errors: 3 recipes &times; 10 seeds, 20 000 iterations</td><td>30</td><td>about 200</td></tr>
<tr><td>Finalists with 8192 robots, 20 000 iterations, 5 seeds</td><td>15</td><td>about 300</td></tr>
<tr><td><b>Total</b></td><td><b>about 280</b></td><td><b>about 1150</b></td></tr></table>
<p>These are estimates from today's speed: 4000 iterations with 2048 robots take 57 minutes of training on one 32 GB GPU, plus about 15 minutes of tests. Arms with a second network (AMP, foothold patches, teacher and student) will be slower by an unknown factor, and a cluster GPU may be faster or slower than ours. On one GPU the whole plan would take about 7 weeks; on 50 GPUs about one day of running time, plus the time to write the new arms.</p>

<h2>11. What computing power cannot answer</h2><ul>
<li><b>The real motor delay.</b> In our tests 20 ms of delay halves the success and 40 ms ends it. Which range to train for has to be measured on the real robot.</li>
<li><b>The blind strip in front of the feet.</b> A head-mounted sensor cannot see the ground at the feet. Training can make the policy tolerate it; fixing it belongs in the mapping software or a second sensor.</li>
<li><b>Motion data for AMP.</b> Without usable human walking and stair clips fitted to the G1, arm A2 cannot start.</li>
<li><b>Simulation is not the robot.</b> Nothing on this site has run on the real robot.</li></ul>

<h2>12. Order of work</h2>
<table><tr><th>Step</th><th>What</th><th>Size</th><th>Status</th></tr>
<tr><td>1</td><td>A1: no-jump, arm lock, step reward</td><td>written</td><td>4 runs training</td></tr>
<tr><td>2</td><td>B3: ASSIST + EDGE as they are, 8000 iterations</td><td>no new code</td><td>queued</td></tr>
<tr><td>3</td><td>B2: helper force by mean level</td><td>one line</td><td>not started</td></tr>
<tr><td>4</td><td>B1: EDGE acting during the swing</td><td>about a day, plus a sweep</td><td>not started</td></tr>
<tr><td>5</td><td>A4 and A3: posture rules, free clock rhythm</td><td>small</td><td>not started</td></tr>
<tr><td>6</td><td>Check which motion clips exist for A2</td><td>a look, then days</td><td>not started</td></tr>
<tr><td>7</td><td>C1, C2, C3</td><td>medium to large</td><td>not started</td></tr></table>
<p class="sub">The methods named here are explained with formulas and pictures on the techniques page (part 12). Numbers from papers were read from the web versions and should be checked against the papers before they are cited.</p>"""
page("next.html", "what to train next", nextp)


# ---------------- ideas page: creative ideas from an agent team (13 Dec 2026)
def _md(s):
    import re as _r
    out=[]; depth=0
    def inl(x):
        x=H.escape(x); x=_r.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", x); x=_r.sub(r"`(.+?)`", r"<code>\1</code>", x); return x
    def close(to):
        nonlocal depth
        while depth>to: out.append("</ul>"); depth-=1
    for l in s.split("\n"):
        m=_r.match(r"^(\s*)- (.*)", l)
        if m:
            d=len(m.group(1))//2+1
            while depth<d: out.append("<ul>"); depth+=1
            close(d); out.append("<li>"+inl(m.group(2))+"</li>"); continue
        close(0)
        if l.startswith("### "): out.append("<h3>"+inl(l[4:])+"</h3>")
        elif l.startswith("## "): out.append("<h2>"+inl(l[3:])+"</h2>")
        elif l.strip(): out.append("<p>"+inl(l)+"</p>")
    close(0); return "\n".join(out)
_ia = _json.load(open("ideas_all.json"))
_lens = {"body":"how people and animals learn it","assets":"what only we have","curriculum":"where and in which order robots practise","signal":"the learning signal","perception":"what the policy sees","contrarian":"questioning the premises"}
_rows = "".join(f"<tr><td>{x['mean']}</td><td>{_lens.get(x['lens'],x['lens'])}</td><td><b>{H.escape(x['title'])}</b><br><span class='sub'>{H.escape(x['idea'])}</span></td></tr>" for x in _ia)
ideasp = """<h1>Creative ideas: what an agent team proposed</h1>
<p><b>This page is a list of ideas, not results.</b> On 13 December 2026 the plan on the "Next" page was judged too safe: it follows the textbook route (a teacher with perfect inputs, then a student with real sensors) and adds penalties against hopping. The papers on the techniques page each had one idea of their own. So a team of ten language-model agents was asked for ideas of that kind.</p>
<h2>How the team worked</h2><ol>
<li><b>Six thinkers</b> worked alone, each from a different angle: how people and animals learn stairs; what can be built only with the things we already have; where and in which order robots practise; the learning signal; what the policy sees; and one that questions the premises. They read the recipe search, the techniques page and the "Next" page. Together they gave 42 ideas.</li>
<li><b>Three critics</b> scored every idea from 1 to 5: one against our own measurements and whether a cheap test exists, one for novelty against the papers, one for whether it would really move the walking numbers (time in the air, touchdowns per second, going down 22 cm).</li>
<li><b>An editor</b> merged the 16 best-scored ideas into the shortlist below.</li></ol>
<p><b>What to keep in mind.</b> Nothing here has been run. The papers named as prior work were found by the agents and have not been checked by a person. Numbers about our own runs were taken by the agents from the other pages of this site; check them there before using them. Scores are opinions of language models, not measurements.</p>
<h2>The main idea in short: the walk is given, not discovered</h2>
<p>Today a network has to invent walking joint by joint, and it invents hopping. The proposal turns this around. A pretrained whole-body policy that already walks like a person on flat ground stays frozen and keeps the rhythm, the arms and the pelvis height. The new policy only edits the steps: once per step it reads the height map and sets a few numbers (how high and how far the swing foot goes, pelvis offset, speed). Hopping cannot be expressed in those numbers. Around it: motors with delay and lag from the first iteration, stopping on a tread as part of the task, and practice that starts in the middle of a stair.</p>
<p>The two ideas with the highest scores question the measurements instead of adding training: whether the "hopping" is partly the foot flickering on the ground (the helper-force policy has 2 to 6 % time in the air but still 15 touchdowns per second), and whether going up and going down simply want different speeds (slower commands raise "down 22 cm" from 51 to 72 % and drop "up 22 cm" from 99 to 73 %).</p>
<h2>The editor's shortlist</h2>
<p class="sub">Numbers with # refer to the table of all ideas at the end. B2, A2, P, J, X1, X2, ASSIST and EDGE are the names used on the recipe search and "Next" pages.</p>
""" + _md(open("ideas_shortlist.md").read()) + """
<h2>All 42 ideas with their scores</h2>
<p>Mean of the three critics, 1 (drop) to 5 (strong). The text is the thinker's own, shortened by nobody.</p>
<p class="sub">"The owner" is the person running this project. The thinkers refer to things that already exist here by letter: (a) a pretrained whole-body policy that walks like a person on flat ground and can follow motion clips; (b) an adapter on top of it that climbs stairs without seeing them; (c) a 3D scan of a real hall with its stairs; (d) recordings of the robot's real LiDAR and depth camera in that hall; (e) a second physics engine for cross-checks; (f) a university cluster; (g) the real robot, used only in a safety harness and only for measurements.</p>
<table><tr><th>Score</th><th>Angle</th><th>Idea</th></tr>""" + "".join(f"<tr><td>{x['mean']}</td><td>#{x['n']} {_lens.get(x['lens'],x['lens'])}</td><td><b>{H.escape(x['title'])}</b><br><span class='sub'>{H.escape(x['idea'])}</span></td></tr>" for x in _ia) + "</table>"
page("ideas.html", "creative ideas", ideasp)


# ---------------- grail page: ready-made motion data (13 Dec 2026)
grailp = """<h1>Ready-made motion data: GRAIL and HUMOTO</h1>
<p><b>Status of this page: 13 December 2026.</b> Parts 2, 3, 5 and 6 are done; 6.1 (stairs in SuperMimic) is set up and its training is queued. The training in part 4.1 has no result yet.</p>

<h2>1. What these are</h2>
<h3>GRAIL (NVIDIA, CoRL 2026)</h3>
<p>A set of motions made without any robot and without teleoperation. A video model generates a robot-sized character doing a task in a known 3D scene; the 3D motion is recovered from the video, fitted to the Unitree G1, and then played by a simulated G1 so that only physically possible motions remain. The released files are G1 joint trajectories (29 body joints plus hand joints, 25 frames per second) with the object or stair they belong to.</p>
<table><tr><th>Kind of motion</th><th>Motions</th></tr>
<tr><td>Stairs, up and down, on 6,952 different stairs</td><td>24,700</td></tr>
<tr><td>Sitting down on chairs</td><td>1,748</td></tr>
<tr><td>Picking up from a table</td><td>2,991</td></tr>
<tr><td>Picking up from the ground</td><td>1,736</td></tr>
<tr><td>Moving larger objects (table and ground)</td><td>1,273</td></tr>
<tr><td>Curbs and slopes</td><td>3,649</td></tr></table>
<p>The numbers are from the dataset card. The data may be used for non-commercial work only (CC BY-NC 4.0); the released policies are under NVIDIA's open model licence. GRAIL also released "tracking" policies: a whole-body policy that follows such a motion while it reads a height map of the ground (for stairs, curbs, slopes, sitting), and an add-on for objects. They are built on the same pretrained whole-body policy we use. The paper reports stair climbing and picking up objects on a real G1 from its own camera picture.</p>
<p>Links: <a href="https://research.nvidia.com/labs/dair/grail/">project page</a>, <a href="https://arxiv.org/abs/2606.05160">paper</a>, <a href="https://github.com/NVlabs/GRAIL">code</a>, <a href="https://huggingface.co/datasets/nvidia/PhysicalAI-Robotics-Locomanipulation-GRAIL">dataset</a>.</p>
<h3>HUMOTO (Adobe and UT Austin, ICCV 2025)</h3>
<p>735 motion-capture recordings of real people handling objects (7,875 seconds). Very clean, but it is a human skeleton, not a robot: it has to be fitted to the G1 first, and the full set is given out on request. For us GRAIL is the direct route; HUMOTO would add variety later. <a href="https://jiaxin-lu.github.io/humoto/">Project page</a>.</p>

<h2>2. How GRAIL's stair clips walk (measured)</h2>
<p>We downloaded 1,476 stair clips from the first part of the set and measured the 1,363 that loaded, with the G1 model's kinematics. For comparison: our own from-scratch policies on the recipe search page.</p>
<table><tr><th></th><th>GRAIL stair clips (median)</th><th>Our from-scratch policies</th></tr>
<tr><td>Foot touchdowns per second</td><td>1.5</td><td>about 15</td></tr>
<tr><td>Pelvis above the standing foot</td><td>0.73 m, steady</td><td>some runs squat</td></tr>
<tr><td>Arm joints, spread over a clip</td><td>0.07 rad</td><td>arm deviation 0.3 to 0.6 rad</td></tr>
<tr><td>Forward speed</td><td>0.13 m/s</td><td>0.5 to 0.8 m/s commanded</td></tr></table>
<ul><li><b>They walk, slowly.</b> About 10 seconds per stair.</li>
<li><b>Few high steps.</b> Estimated step height: 12 to 18 cm for most clips; 24 of 1,363 clips have steps of 20 cm or more. Our hard case is 22 cm.</li>
<li><b>The parts are sorted.</b> Part 1 holds descents, part 2 ascents, parts 3 and 4 are mixed (from 400 clips of each).</li></ul>
<p class="sub">Limits of this measurement: the files have 25 frames per second and no contact forces, so true time in the air cannot be measured; "walks" means step rate and posture. The step height is our own estimate from the heights at which the feet rest, in 3 cm bins. The arm numbers are not the same quantity on both sides (spread within a clip against deviation from the default pose).</p>

<h2>3. GRAIL's stair tracker on our own stair clips (test of 15 November)</h2>
<p>An earlier test ran GRAIL's released stair tracker on our 95 held-out stair clips (generated from text, flattened, the reference lifted onto simulated stairs), 3 seeds, next to our own variants of the same pretrained policy.</p>
<table><tr><th>Stair</th><th>GRAIL tracker</th><th>GRAIL tracker, randomisation off</th><th>Our fine-tuned policy</th><th>Our adapter</th></tr>
<tr><td>Up 10 cm</td><td>48 %</td><td>65 %</td><td>89 %</td><td>89 %</td></tr>
<tr><td>Up 15 cm</td><td>44 %</td><td>60 %</td><td>88 %</td><td>79 %</td></tr>
<tr><td>Up 20 cm</td><td>27 %</td><td>57 %</td><td>78 %</td><td>62 %</td></tr>
<tr><td>Down 15 cm</td><td>46 %</td><td>54 %</td><td>72 %</td><td>75 %</td></tr></table>
<p>Success here means the clip was followed to its end without a termination; it is a tracking test, not the strict stair test of the other pages. <b>Reading:</b> on our clips GRAIL's tracker is clearly worse than what we had. This is not a fair test of GRAIL: it was fed our reference motions on our stairs, not its own motions on the stairs they were made for. What it does show is that the tracker is not something we can simply take; the value for us is the motion data.</p>

<h2>4. What is queued now</h2>
<h3>4.1 Our policy trained on GRAIL's stair clips</h3>
<table><tr><th>Setting</th><th>Value</th></tr>
<tr><td>Start</td><td>GRAIL's released tracker (changed on 13 December after the joint measurements of part 5: it keeps the body much closer to the clip than our walker). Its value network takes other inputs than our setup gives, so the run starts with the value network of our walker's fine-tune, which was trained in this same setup. Our walker's run was cancelled before it started.</td></tr>
<tr><td>Clips</td><td>300 GRAIL clips going up, 300 going down, the 149 walking clips</td></tr>
<tr><td>Preparation</td><td>as for our own stair clips: the slow rise or fall of the pelvis (1 s average) is replaced by a constant standing height; during training the reference is lifted onto the simulated stair under the robot</td></tr>
<tr><td>Trained parts</td><td>the part that turns the plan into joint commands (action decoder) and the value network; the parts that read the clip and the height map stay frozen</td></tr>
<tr><td>Length</td><td>2000 iterations, 4096 robots (about 5 hours on our GPU by the last run)</td></tr>
<tr><td>Test afterwards</td><td>the twin-stair and 22 cm runs of part 5, with steps gone and joint distance from the clip</td></tr></table>
<p>A 3-iteration trial with 64 robots ran through. One thing this run cannot separate: a gain could come from the stair clips or simply from 2000 more iterations. If the result is close, a control run with walking clips only is needed.</p>
<h3>4.2 GRAIL's tracker and our policy on our stair heights</h3>
<p>Simulated stairs with the step heights of the real stairs we care about, 17.9 cm and 22 cm, up and down. Reference motions: 200 GRAIL clips going up and 200 going down that neither policy has trained on in our runs. Both GRAIL's released tracker and our fine-tuned policy are run. This is closer to a fair test of GRAIL's tracker than part 3, because the motions are its own kind; the stairs are still ours, not the ones each clip was made for.</p>
<h3>4.3 Not set up yet</h3><ul>
<li>The scanned stair of our hall model as the ground, instead of a generated stair of the same step height.</li>
<li>GRAIL's tracker on its own clips with the stair each clip was made for (its home test).</li>
<li>Measuring time in the air and touchdowns of the trained policy with contact forces, as on the recipe search page.</li></ul>

<h2>5. Filming a person instead of generating a video</h2>
<p>GRAIL's own guide says there is no tested route from a real video to a G1 motion with an object. It lists what a fixed-camera recording would need. Most of it we can supply:</p>
<table><tr><th>Needed</th><th>What it is</th><th>Do we have it?</th></tr>
<tr><td>Lens data</td><td>focal length and picture size, so a pixel can be turned into a direction</td><td>yes, from the camera</td></tr>
<tr><td>Camera position</td><td>where the camera stands and looks, relative to the floor</td><td>yes, if it is measured against the hall scan</td></tr>
<tr><td>Depth of the background</td><td>distance of the empty scene in the first frame, to fix the true scale</td><td>yes, with a depth camera</td></tr>
<tr><td>A true-size 3D model of the object or stair</td><td>the thing the person touches, as a mesh in metres</td><td>stairs and furniture yes (hall scan); small objects must be scanned or modelled</td></tr>
<tr><td>Masks</td><td>for every frame, a black-and-white picture that marks which pixels are the person and which are the object</td><td>can be made with a segmentation model from one click or one word per video</td></tr></table>
<p><b>Why masks are needed.</b> The reconstruction has to know which pixels belong to the person, which to the object and which to the fixed background. The person's pixels go to the body-pose estimate, the object's pixels to the object tracker, and only background pixels may be used to fix the scale with the depth picture. Without masks, a moving arm in front of a wall would be taken for part of the wall.</p>
<p>Body motion alone (walking, sitting down, climbing steps, no object tracking) is simpler and needs none of this except the video: tools that turn a video of a person into a G1 motion already exist.</p>

<h2>6. What this changes in the plan</h2><ul>
<li>The idea "the walk is given, not discovered" (ideas page) needed walking stair motions for the G1. They exist now.</li>
<li>The open question of the "Next" page, whether usable motion clips exist for a human-motion prior, is answered for stairs.</li>
<li>Objects and sitting come in the same format, so one body policy that follows motions could cover stairs, chairs and picking things up.</li>
<li>Still open: a tracker follows a clip, but a path planner sends a speed. Something has to turn "go up this stair" into a motion for that stair.</li></ul>"""
_gt = _json.load(open("grail_twin_summary.json"))
_gtask = {"twinup": "Twin stair, up", "twindown": "Twin stair, down", "up": "22 cm steps, up", "down": "22 cm steps, down"}
_gpol = {"v1r": "our fine-tuned walker", "grail": "GRAIL tracker"}
_grows = "".join(
    f"<tr><td>{_gtask[r['task']]}</td><td>{_gpol[r['policy']]}</td><td>{r['success']:.0f} %</td><td>{r['steps_median']:.1f}</td><td>{r['three_plus']:.0f} %</td></tr>"
    for r in _gt)
def _gv(task, pol):
    r = [x for x in _gt if x["task"] == task and x["policy"] == pol][0]; s = r["video_steps"]
    return (f'<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/grail/{task}_{pol}.mp4"></video>'
            f'<figcaption>{_gtask[task]}, {_gpol[pol]}. Left: the clip that got furthest ({s[0]:.1f} steps), middle: a typical clip ({s[1]:.1f}), right: the clip that did worst ({s[2]:.1f}).</figcaption></figure>')
grailp = grailp.replace("<h2>5. Filming a person", """<h2>5. Test on the twin stair (13 December)</h2>
<h3>What is being followed</h3>
<p>Both policies here are <b>trackers</b>: they are given a motion clip and try to copy it with the simulated robot, frame by frame. A clip is a recorded motion: for every frame the 29 joint angles and the path and turn of the pelvis. Here the clips are GRAIL stair clips (200 going up, 200 going down, none used in our training). The robot does not see the clip as a picture; it gets the next part of the clip as numbers, plus a height scan of the ground around it.</p>
<p>The test stops a robot early when one of these happens:</p>
<table><tr><th>Stop reason</th><th>Meaning</th></tr>
<tr><td>body tilted too far</td><td>the upper body leans further from the clip's lean than allowed</td></tr>
<tr><td>body too far from the clip</td><td>the pelvis is too far from where the clip has it</td></tr>
<tr><td>foot too far from the clip</td><td>a foot is placed too far from where the clip puts it, measured sideways from the pelvis</td></tr>
<tr><td>hand too far from the clip</td><td>a wrist is too far from where the clip has it</td></tr>
<tr><td>time out</td><td>the clip ran to its end without any of the stops above</td></tr></table>
<p>"Success" in the tracking tests is the share of clips that end with time out. <b>This number does not check that the robot went up or down the stair.</b> The clip is laid onto the ground under the robot, so a robot that marches on the spot at the top keeps its pelvis at the right height and its feet in the right place under it, and passes. The videos below show exactly that. So next to the success rate the table gives the number of steps the robot actually went up or down (change of pelvis height divided by the step height) and the share of clips with at least 3 steps.</p>
<h3>The scene</h3>
<p>The stair of the hall model: a straight flight of 17 steps, 17.9 cm high and 31.2 cm deep, 1.08 m wide, open on both sides, from the floor to a landing 3.05 m up. Going up, the robot starts on the floor 0.5 m before the first step; going down, on the landing 0.5 m before the edge. For comparison: the earlier generated stair (steps on all four sides, 30 cm deep), with our hardest step height of 22 cm. One seed, 200 clips per run, 9 to 11 seconds per clip. The videos are a replay of the recorded simulation, drawn with a second renderer; the physics is the original run's.</p>
<table><tr><th>Scene</th><th>Policy</th><th>Tracking "success"</th><th>Steps gone, median</th><th>At least 3 steps</th></tr>""" + _grows + """</table>
<h3>What it shows</h3><ul>
<li><b>Going down, our walker does not go down.</b> On the twin stair it scores 91 % "success" but goes down a median of 0 steps and never 3: it stays on the landing and steps on the spot while the clip walks away. GRAIL's tracker scores only 37 % but goes down 3 steps in the median, and half of its clips go 3 steps or more; its best clip walks down almost the whole flight.</li>
<li><b>Going up, both are weak.</b> A median of 1 to 1.5 steps; about a quarter to a third of the clips get 3 steps or more. Most clips end with "body tilted too far" or "foot too far from the clip" after the first one or two steps.</li>
<li><b>The success rates of part 3 and of earlier pages are not climbs either.</b> The same flaw applies there for going down. Only the "up" rows of part 3 had a tread count next to them.</li>
<li>GRAIL's tracker going down is the first policy here that walks down a long stair while following a clip. Its weakness is staying on the clip, not the stair.</li></ul>
<p class="sub">Limits: one seed; GRAIL clips are slower (about 10 seconds per stair) than the clip time allows here, so no run can reach the top of the 17-step flight within one clip; the scene has no railing or walls; nobody can see the clip itself in these videos (only the robot).</p>
""" + _gv("twindown", "v1r") + _gv("twindown", "grail") + _gv("twinup", "v1r") + _gv("twinup", "grail") + _gv("down", "v1r") + _gv("down", "grail") + _gv("up", "v1r") + _gv("up", "grail") + """
<h2>6. Filming a person""")
for a, b in (("<h2>6. What this changes in the plan</h2>", "<h2>7. What this changes in the plan</h2>"),
             ("<h3>4.3 Not set up yet</h3><ul>\n<li>The scanned stair of our hall model as the ground, instead of a generated stair of the same step height.</li>\n", "<h3>4.3 Not set up yet</h3><ul>\n"),
             ("<h3>4.2 GRAIL's tracker and our policy on our stair heights</h3>", "<h3>4.2 GRAIL's tracker and our policy on our stair heights (done, see part 5)</h3>")):
    assert a in grailp, a; grailp = grailp.replace(a, b)
grailp = grailp.replace("<h2>6. Filming a person", """<h2>6. A tracker without SONIC: SuperMimic (13 December)</h2>
<p>Every policy so far sits on the same pretrained whole-body policy (SONIC), including GRAIL's tracker. SuperMimic (UC Berkeley, CoRL 2026, <a href="https://supermimic.github.io/">project page</a>) is a different way to train a whole-body tracker from scratch: alongside the policy it learns a small differentiable model of the robot (a "world model") and trains the policy through that model's gradients, instead of only by trial and error in the simulator. The paper reports beating SONIC's score after 3 hours on one H100, against 7 days on 128 GPUs for SONIC, and runs on a real G1. It uses MuJoCo, not Isaac.</p>
<h3>What we already had</h3>
<p>A reproduction from October: on 2,000 motions of the paper's motion set it reached a normalised return of 0.93 (the paper gives 0.90 for SONIC's released checkpoint), with the variant that tells the policy where the robot is relative to the clip. The paper's own observation set lets the robot drift off course on long clips (6 m and 82° on average in our test). A 3-hour run on our own GPU reached a training return of 0.77. It only knows flat ground.</p>
<h3>The flat test</h3>
<table><tr><th>Setting</th><th>Value</th></tr>
<tr><td>Question</td><td>Does a tracker without SONIC copy GRAIL's calm body motion as closely as GRAIL's own tracker?</td></tr>
<tr><td>Clips</td><td>the same 600 GRAIL stair clips as the fine-tunes of part 4, flattened (slow rise or fall of the pelvis removed), on flat ground; test on the 400 held-out clips</td></tr>
<tr><td>Training</td><td>from scratch, 4096 robots, 3 hours on one rented cloud H100 (29,000 iterations)</td></tr>
<tr><td>Test</td><td>every held-out clip once from its start, no noise or randomisation; falls, return, and per joint group (legs, waist, arms) the distance from the clip and the joint speed, as in the joint table of part 5</td></tr></table>
<p><b>Limit:</b> flattening stair clips leaves the feet slightly off: in the median frame the lower sole is on the floor, but in about 8 % of frames a sole dips up to 5 cm below it. The tracker cannot follow those frames exactly.</p>
<p><b>If it holds the body as calmly as GRAIL's tracker,</b> the next step is stairs in SuperMimic: stairs in the MuJoCo scene and a height map for both the policy and the world model. The open question there is whether a learned world model can predict a foot landing on a step edge well enough to learn from it. GRAIL ships each clip's own stair as a 3D file, so clips could be trained on the stair they were made for.</p>
<h3>Result</h3>
<p>Training ran the full 3 hours without problems and ended with a training return of 0.89. The test on the 400 held-out clips:</p>
<table><tr><th>Measure</th><th>Held-out clips (400)</th><th>Training clips (600)</th></tr>
<tr><td>Falls</td><td class="n">0</td><td class="n">0</td></tr>
<tr><td>Normalised return (1.0 = perfect copy)</td><td class="n">0.96</td><td class="n">&nbsp;</td></tr>
<tr><td>Off the clip, legs (rad)</td><td class="n">0.089</td><td class="n">&nbsp;</td></tr>
<tr><td>Off the clip, waist (rad)</td><td class="n">0.052</td><td class="n">&nbsp;</td></tr>
<tr><td>Off the clip, arms (rad)</td><td class="n">0.082</td><td class="n">0.080</td></tr></table>
<p>Next to the two SONIC-based trackers of part 5 (their numbers are from the twin stair, so the scene differs: see the limits below):</p>
<table><tr><th>Joint group</th><th>SuperMimic, flat</th><th>GRAIL's tracker, twin stair</th><th>Our fine-tuned walker, twin stair</th></tr>
<tr><td>Legs: off the clip (rad)</td><td class="n">0.089</td><td class="n">0.087 to 0.099</td><td class="n">0.17 to 0.18</td></tr>
<tr><td>Waist: off the clip (rad)</td><td class="n">0.052</td><td class="n">0.045 to 0.048</td><td class="n">0.11 to 0.12</td></tr>
<tr><td>Arms: off the clip (rad)</td><td class="n">0.082</td><td class="n">0.054</td><td class="n">0.25 to 0.30</td></tr>
<tr><td>Legs: joint speed, robot / clip (rad/s)</td><td class="n">0.57 / 0.60</td><td class="n">0.90 / 0.57</td><td class="n">0.61 to 1.04 / 0.57</td></tr>
<tr><td>Arms: joint speed, robot / clip (rad/s)</td><td class="n">0.28 / 0.24</td><td class="n">0.40 / 0.23 to 0.25</td><td class="n">0.46 to 0.78 / 0.23 to 0.25</td></tr></table>
<h3>What it shows</h3><ul>
<li><b>A tracker without SONIC copies the clips about as closely as GRAIL's tracker.</b> Legs and waist are within a few hundredths of a radian of GRAIL's; the arms are a little further off (0.082 against 0.054), and far closer than our fine-tuned walker (0.25 to 0.30).</li>
<li><b>It moves as calmly as the clip.</b> Its legs turn at the clip's own speed (0.57 against 0.60 rad/s); GRAIL's tracker moves its legs about 1.5 times faster than its clips, our walker up to 1.8 times.</li>
<li>No falls on 400 clips it never saw, after 3 hours on one GPU, from scratch.</li>
<li>This answers the flat question with yes, so stairs in SuperMimic are worth setting up: a stair in the MuJoCo scene and a height map for the policy and the world model.</li></ul>
<p class="sub">Limits: SuperMimic was tested on flat ground with flattened clips, the other two on the twin stair with the real clips, so the comparison is about how closely the body follows the clip, not about stairs. One run, one seed. The arm and leg distances are averages over all frames and joints of a group. The clip feet dip up to 5 cm below the floor in about 8 % of frames (see above), which this test cannot follow exactly.</p>
<h3>6.1 Stairs in SuperMimic (set up 13 December, training queued)</h3>
<p>The real, unflattened clips now walk on their own stair:</p><ul>
<li><b>The stair comes from the clip itself.</b> GRAIL's stair files say where the stair stands, but not its shape in a form the simulator can use directly. So each clip's stair is read from its feet: where a foot stands still, and at what height, gives the step levels; the walking line gives their direction. Each level becomes a box. Clips where the boxes do not fit the feet within about 3 cm, or whose levels do not rise or fall steadily, are left out.</li>
<li><b>Every simulated robot gets its own clip's stair</b> (up to 20 boxes), moved into place whenever it starts a new clip.</li>
<li><b>The policy and the world model both see a height map</b> around the pelvis: 13 × 5 points, from 0.5 m behind to 0.7 m ahead, 0.3 m to each side. The world model needs it too, so it can predict a foot landing on a step.</li>
<li><b>A stairs test that counts steps</b>, not only "did not fall": the robot's height change in steps against the clip's, and the share of time with both feet in the air (see the hopping finding on the recipe search page). The flat-ground policy from above is tested on the same stairs as a baseline.</li></ul>
<table><tr><th></th><th>Clips</th><th>Staircases</th></tr>
<tr><td>Downloaded (first 1000 of the stair set)</td><td class="n">1000</td><td></td></tr>
<tr><td>Stair read cleanly from the feet</td><td class="n">405</td><td class="n">234</td></tr>
<tr><td>Training</td><td class="n">240</td><td class="n">138</td></tr>
<tr><td>Test: staircases never seen in training</td><td class="n">165</td><td class="n">96</td></tr></table>
<p>The kept clips have a median step height of 17 cm; 208 go up and 197 go down. 595 clips were left out: 388 because the boxes did not fit the feet, 207 because the levels did not rise or fall steadily (landings, turns on the stair).</p>
<p><b>Status:</b> 12 hours of training on one H100 on a university cluster, then the stairs test. Queued on 13 December; results are expected on 14 December.</p>
<h2>7. Filming a person""")
for a, b in (("<h2>7. What this changes in the plan</h2>", "<h2>8. What this changes in the plan</h2>"),):
    assert a in grailp, a; grailp = grailp.replace(a, b)
page("grail.html", "motion data", grailp)


# ---------------- brain page: architecture idea (a plan, not results)
def t_brain():
    b = ['<text x="20" y="24" class="th">One brain from the parts we have</text>']
    A = 'class="ar" marker-end="url(#tm)"'
    A2 = 'class="ar" marker-start="url(#tm)" marker-end="url(#tm)"'
    b.append(_box(20, 44, 170, 60, ["speaks, listens"], "bx", "Person", tc="t2"))
    b.append(_box(290, 44, 240, 60, ["speech in and out, small language", "model: words to a skill request"], "bx", "Mouth and ears", tc="t2", lh=16))
    b.append(f'<line x1="196" y1="74" x2="284" y2="74" {A2}/>')
    b.append('<text x="560" y="70" class="t2">own server, one GPU,</text><text x="560" y="88" class="t2">by day</text>')
    b.append(_box(20, 140, 240, 84, ["measured pass rate per skill", "and situation, for example", "22 cm stairs down: 63 %"], "bxc", "Skill cards", tc="t2", lh=17))
    b.append(_box(290, 140, 240, 84, ["picks the next skill, only if", "the cards and the imagination", "both say it will work"], "bxa", "Decider", tc="t2", lh=17))
    b.append(_box(560, 140, 240, 84, ["tries the plan in the hall twin:", "thousands of physics runs", "in a few seconds"], "bxb", "Imagination", tc="t2", lh=17))
    b.append(f'<line x1="410" y1="104" x2="410" y2="134" {A}/>')
    b.append(f'<line x1="266" y1="182" x2="284" y2="182" {A2}/><line x1="536" y1="182" x2="554" y2="182" {A2}/>')
    b.append(_box(290, 260, 240, 70, ["fixed code, not the language model:", "speed caps, stop zones, a person's", "yes for stairs and sitting"], "bx", "Safety rules", tc="t2", lh=15))
    b.append(_box(560, 260, 240, 70, ["the twin kept current: moved", "chairs, who was where and when"], "bxb", "Living memory", tc="t2", lh=16))
    b.append(f'<line x1="410" y1="224" x2="410" y2="254" {A}/><line x1="680" y1="260" x2="680" y2="230" {A}/>')
    b.append(_box(20, 366, 780, 62, ["walk to a place  ·  climb stairs  ·  find an object  ·  recognise a person  ·  speak"], "bx", "Skills", tc="t2"))
    b.append(f'<line x1="410" y1="330" x2="410" y2="360" {A}/><line x1="680" y1="366" x2="680" y2="336" {A}/>')
    b.append('<text x="692" y="355" class="t2">what it sees</text>')
    b.append(_box(20, 464, 780, 62, ["balance and walking 50 times a second  ·  watchdog: stop and stand when commands stop arriving"], "bxa", "On the robot (its small computer)", tc="t2"))
    b.append(f'<line x1="410" y1="428" x2="410" y2="458" {A}/>')
    b.append(_box(20, 572, 780, 62, ["the day's failures  →  training in the twin  →  strict check  →  better skills and new skill cards"], "bxc", "At night: sleep (the same GPU)", tc="t2"))
    b.append('<line x1="200" y1="526" x2="200" y2="566" class="da" marker-end="url(#tm)"/><text x="212" y="552" class="t2">log of the day</text>')
    b.append('<path d="M20,603 H8 V182 H14" class="da" marker-end="url(#tm)"/>')
    return _svg(820, 648, "Architecture idea: mouth and ears, decider with skill cards and imagination, safety rules, skills, the robot's own computer, and sleep at night", "".join(b))

brain = f"""<style>.bxb{{fill:var(--bg);stroke:var(--b);stroke-width:2.5}} .bxc{{fill:var(--bg);stroke:var(--c);stroke-width:2.5}} .t1{{fill:var(--fg);font-size:13.5px}} .t2{{fill:var(--mut);font-size:12.5px}} .th{{fill:var(--fg);font-size:15px;font-weight:600}}</style><h1>Brain: architecture idea</h1>
<p><b>This page is a plan, not a result.</b> Nothing on it has been built as one system yet. It shows how the parts from this project could become one "brain" for the G1, with one GPU on the own server plus the small computer on the robot as all the computing power.</p>
<h2>The idea in one picture</h2>
{fig(t_brain(), "Solid arrows: what happens by day. Dashed arrows: what the night changes. The language model is only the mouth and ears; it never commands the motors.")}
<h2>The five ideas</h2>
<ol>
<li><b>Imagination.</b> The simulator runs thousands of robots at once in a copy of the hall. Before the robot acts, the brain tries the plan there and acts only if the tries succeed. This is a world model made of physics, not a learned video model.</li>
<li><b>Skill cards.</b> The strict check already gives every policy a table of pass rates. The brain reads that table. It can then say "I can climb this stair but I will not go down it" from measured numbers.</li>
<li><b>Sleep.</b> By day the robot logs where it struggled. At night the GPU is free, so the <a href="search.html">recipe search</a> trains on those cases. A new policy replaces the old one only if it passes the <a href="method.html">strict check</a>, and a person approves anything that goes onto the real robot.</li>
<li><b>Living memory.</b> What the camera sees is written into the hall copy: a chair moved, a person stood at a table. The imagination then plans in the hall as it is today.</li>
<li><b>Curiosity.</b> Places where the skill cards are weak become the next night's training.</li>
</ol>
<h2>What exists and what is missing</h2>
<table><tr><th>part</th><th>today</th><th>missing</th></tr>
<tr><td>Skills</td><td>walking on the real robot; stairs in training in simulation; path planner; find an object; recognise a person; speak</td><td>one common format for all skills; hands (no grasping yet)</td></tr>
<tr><td>Skill cards</td><td>pass rates from the strict check and the recipe search</td><td>a function the decider can ask (the first thing to build)</td></tr>
<tr><td>Imagination</td><td>simulator with 2048 robots; a copy of the hall</td><td>running a plan in the hall copy on request, fast enough to wait for</td></tr>
<tr><td>Decider and safety rules</td><td>none as one system</td><td>the decider; fixed safety rules outside the language model</td></tr>
<tr><td>On the robot</td><td>the walking policy runs at 50 Hz</td><td>a watchdog that stops the robot when commands stop arriving</td></tr>
<tr><td>Sleep</td><td>the recipe search runs unattended</td><td>the day's log as its input</td></tr></table>
<h2>Does it fit on one GPU?</h2>
<p>By estimate, yes for seeing, talking and deciding: about 25 of the 32 GB. <b>This is an estimate from published figures; the parts have not been measured running together on this card.</b></p>
<table><tr><th>part</th><th>memory (estimate)</th></tr>
<tr><td>language model, 8 to 14 billion parameters, compressed</td><td>10&ndash;11 GB</td></tr>
<tr><td>speech recognition</td><td>2.5 GB</td></tr><tr><td>speech output</td><td>3.5 GB</td></tr>
<tr><td>finding objects in the camera image</td><td>about 5 GB</td></tr><tr><td>recognising people</td><td>0.5 GB</td></tr><tr><td>reserve</td><td>3 GB</td></tr></table>
<p>Training and thinking share the same GPU, so the plan is to think by day and train at night. Training a large robot model of our own does not fit on this GPU.</p>
<h2>Known weak points</h2>
<ul>
<li><b>Reliability multiplies.</b> Five steps in a row at 90 % each succeed about 59 % of the time. Each skill needs its own measured pass rate before skills are chained.</li>
<li><b>Language models can be talked into unsafe actions.</b> Published work shows this on a robot dog (<a href="https://arxiv.org/abs/2410.13691">RoboPAIR</a>). So the safety rules are fixed code.</li>
<li><b>No hands.</b> Without grasping this is a brain for moving, seeing and talking.</li>
<li><b>Not searched yet:</b> whether this combination of imagination, skill cards and sleep already exists in published work.</li>
</ul>
<h2>First step</h2>
<p>The skill-card function: asked about a stair (height, up or down), it answers with the measured pass rate and how many runs stand behind it. It will be built when the recipe search has finished.</p>"""
brain += """
<h2>Thinking before acting: the AMP1 comparison (added 13 December)</h2>
<p>Source: <a href="https://arxiv.org/abs/2611.09892">On Agentic Manipulation Policies</a> (Apple, arXiv 2611.09892, <a href="https://apple-aiml-research.github.io/ml-amp/">project page</a>). This section explains its real-robot table (Table 1) and what the paper means for the brain idea of this page.</p>
<h3>What AMP1 is</h3>
<p>An "agentic manipulation policy": a general frontier language-and-vision model stays in the control loop and commands the robot arm directly. The harness (AMP1) gives it the camera pictures, the ability to run code, and direct motion commands for the arm. It gives it <b>no</b> grasping, pushing or placing skills; the model writes those itself, anew in every episode, and changes its plan as the task unfolds. In the real-robot trials the model was a large frontier model at high reasoning effort. Nothing was trained for these tasks and no demonstrations were used.</p>
<h3>What is compared in Table 1</h3>
<ul><li><b>π0.5</b>: a vision-language-action model (VLA), trained on robot demonstrations, outputs arm motions directly.</li>
<li><b>FLUX</b> (FLUX 3 Action): a world-action model (WAM), also a learned specialist policy.</li>
<li><b>AMP1</b>: the agent described above.</li></ul>
<p>Robot: one 7-joint arm with a two-finger gripper and three cameras (two shoulder views, one on the wrist). 12 tasks, 9 tries each per system, 108 tries per system.</p>
<h3>How to read the columns</h3>
<table><tr><th>Column</th><th>Meaning</th></tr>
<tr><td>Manipulation</td><td>grasping the object (prehensile) or moving it without a grasp, e.g. pushing (non-prehensile)</td></tr>
<tr><td>Horizon</td><td>one step, or two or more sub-tasks in a row</td></tr>
<tr><td>Reasoning</td><td>what has to be thought out: spatial relations and left/right; recognising by colour or category; leaving something out ("all tools except the hammer"); putting things in order ("nest the cups"); an enabling action before a grasp is possible; memory of something no longer visible ("uncover the yellow cube" after the cubes were covered)</td></tr>
<tr><td>Success</td><td>successful tries out of 9</td></tr>
<tr><td>Average time to success</td><td>seconds from the start to task completion, averaged over the successful tries only; for AMP1 split into executing and reasoning</td></tr></table>
<h3>The totals</h3>
<table><tr><th></th><th>π0.5</th><th>FLUX</th><th>AMP1</th></tr>
<tr><td>Success over all tasks</td><td>27.8 % (30 of 108)</td><td>45.4 % (49 of 108)</td><td>96.3 % (104 of 108)</td></tr>
<tr><td>Average time to success</td><td>62 s</td><td>44 s</td><td>280 s (69 s executing, 211 s reasoning)</td></tr></table>
<h3>What it shows</h3>
<ul><li><b>The agent almost always succeeds.</b> The gap is largest where the task needs thought: memory, exclusion, an enabling action, pushing with a tool. There the two learned policies mostly manage 0 to 3 of 9 tries. The paper reports the learned policies often grasp the wrong object, including the one the instruction excludes.</li>
<li><b>It is slow, and the slowness is the reasoning.</b> About three quarters of its time is reasoning; its executing time alone is close to the others. The paper itself says agentic policies are "not yet practical" for this reason.</li>
<li><b>Two caveats on fairness.</b> (1) The time columns are not a race: a dash means no try worked, and the fast times of the learned policies come from their few successes. (2) AMP1 was allowed to recover from arm controller errors (for example after a collision reflex); the baselines' tries ended at such an error. Without that recovery AMP1 succeeds in 94 of 108 tries (87.0 %), still far ahead.</li>
<li><b>AMP1's own failures</b> are mostly collisions with the table, the bin walls or itself, caused by camera calibration errors and a simplified robot model in its motion planning.</li></ul>
<h3>Other findings of the paper that matter here</h3>
<ul><li><b>The model choice matters most.</b> On the RoboLab-120 simulation benchmark AMP1 succeeds in 82.8 % with a large frontier model and 51.6 % with a small, fast model of the same family. Without depth and camera calibration, the large model still reaches 75.8 % (it triangulates and calibrates itself), the small model falls to 10.7 %.</li>
<li><b>Pictures, not text.</b> Replacing the camera pictures by text descriptions cuts the success from 82.8 % to 36.8 %.</li>
<li><b>Helper skills help weak models only.</b> Weaker models do better with ready-made grasp and place routines; stronger models do best without them.</li>
<li><b>Memory makes it learn without training.</b> With a folder of notes and code that it keeps between episodes (AMP1+), practising a task raises the success on new layouts of a two-arm benchmark from 26.4 % to 84.1 %, and it then needs about 35 % fewer model calls. No weights change.</li>
<li><b>Ways to make it faster</b> named by the authors: reuse the code it wrote, run feedback loops locally, plan the next motion while the current one runs, or distil the agent's experience into a small fast policy.</li></ul>
<h3>What it means for the G1 brain</h3>
<ul><li><b>It supports the layered idea of this page</b>: a deciding layer that reasons and fast parts that execute. Reliability on tasks that need thought comes from the reasoning layer, not from a faster motor policy.</li>
<li><b>It also warns against the "everything on one 32 GB GPU" version.</b> The results depend on a frontier model; a small model that fits on our GPU would be closer to the small model's numbers or below. A realistic split is a large remote model for slow decisions and small local models for speech, perception and motion.</li>
<li><b>The difference to a walking robot.</b> AMP1 controls a fixed arm that may stop and wait. A G1 must keep its balance and avoid people while the deciding layer thinks, so for us the fast layers (walking, stairs, collision avoidance) must be safe on their own, and the deciding layer can only give goals, never raw joint commands.</li>
<li><b>Two ideas to take over directly</b>: the memory folder of notes and code that grows with experience, and using a failed motion as a measurement (the paper's agent finds a hidden shelf from where its arm got blocked).</li></ul>
"""
brain += """
<h2>Spatial cognition: the core of the brain (added 13 December)</h2>
<p>Sources: the AMP1 paper above and a talk by its last author, Vladlen Koltun, <a href="https://www.youtube.com/watch?v=xk--yOMrV0g">On Spatial Cognition in Frontier Models</a> (ETH Zurich, 2026).</p>
<h3>What the talk says</h3>
<ul><li>Models that understand jokes in pictures could still not find the bathtub in a simulated apartment. The missing piece is <b>spatial cognition</b>: knowing where you are, where things are and how to get there. In animals there is no higher thinking without it.</li>
<li>His lab's test battery, as of the talk: turning a shape in your head, little progress; "standing at X, facing Y, where is Z?", now better than humans, but solved like a geometer (the model measures positions, draws lines, writes code for the angles); mazes, from about 10 % to above 30 % (humans 100 %); finding a shortcut after a winding walk, first real successes.</li>
<li>What helps: training on solved examples, and letting the model think in pictures (a visual scratchpad next to its text reasoning).</li>
<li>His prediction: the first useful robots will navigate everyday spaces from free spoken instructions; manipulation comes later.</li></ul>
<h3>Why AMP1 supports it</h3>
<ul><li>AMP1's strengths are spatial: it measures a container before placing (66 % of episodes), aligns its grasp with the object's axes (61 %), rebuilds 3D from several views when depth is missing, recalibrates its cameras from where its gripper appears, and finds a hidden shelf from where its arm was blocked.</li>
<li>Replacing pictures by text descriptions cuts its success from 82.8 % to 36.8 %; a weaker model without depth and calibration collapses because it cannot rebuild the space itself.</li></ul>
<h3>Decision for the G1 brain</h3>
<p>Spatial cognition becomes its own layer between perception and the deciding layer. The language model does not have to imagine the space: it gets a real spatial memory and exact geometry tools, and reasons over them, like the best models in the talk solve perspective tasks with geometry and code.</p>
<table><tr><th>Step</th><th>What</th><th>Built from</th></tr>
<tr><td>1. Spatial memory interface</td><td>questions the deciding layer can call: where am I, where is a thing, what is around me or a place, path to a place, can I reach it</td><td>localiser, hall map and twin, open-vocabulary map, scene query, face recognition, path planner</td></tr>
<tr><td>2. Map picture as scratchpad</td><td>a top-down picture of the hall with the robot, found objects and the planned path, which the model looks at and marks</td><td>hall map, step 1</td></tr>
<tr><td>3. Spatial test in the twin</td><td>perspective questions in the hall, search for hidden objects, the shortcut back after a winding walk; each with and without the spatial layer</td><td>twin, step 1 and 2</td></tr></table>
<p class="sub">Status 13 December: step 1 is built: six tools (where am I, where is, what is around, path to, can reach, perspective), 7 named places, 204 objects from the hall scan (people are never stored), paths on the permanent floor map in 2 to 40 ms, 33 of 33 geometry checks passed. Step 2 is built the same day: a map picture the model can look at (a robot view with the heading up so picture-left is the robot's left, and a whole-hall view with a 1 m grid), objects tagged C1, T2, ... with a legend, a planned path drawn in, and the model's own marks and lines that stay on every later picture; 41 of 41 checks passed. Neither step is yet connected to the live position of the robot or to the deciding layer.</p>
<p>Step 3, the spatial test, is built: 68 questions about the hall with true answers from the twin's geometry, in five families (perspective taking, directions from a given pose, shorter walk around walls, the way straight back after a winding walk, and which object is closest to a place). Each model answers three ways: from a text list of coordinates only, with the spatial tools, and with tools plus map pictures. A perfect answerer scores 100 %, random guessing 23.5 %. Model results follow.</p>
<p><img src="img/spatial/ex_ego_team.png" alt="robot view" style="max-width:48%"> <img src="img/spatial/ex_hall.png" alt="hall view" style="max-width:50%"></p>
<p class="sub">Left: robot view at the team table facing the stage, with a note the model wrote ("sat here"). Right: hall view with a planned path to the gallery stair (green), a route idea and a search note drawn by the model (purple).</p>
"""
page("brain.html", "brain, architecture idea", brain)
# ---------------- camera-only page: can pictures replace the depth camera on stairs? (13 Dec)
camp = """<h1>Camera only: can pictures replace the depth camera?</h1>
<p class="sub">13 December. Two checks on the real stair of the hall, no training.</p>
<h2>The question</h2>
<p>Cars that drive on cameras alone build a 3D picture of the road from plain images. If a model can do that for the G1, the robot would not need a depth camera: it could learn from, and be simulated with, pictures only. Stairs are the hard case: a foot needs to know a step's height and edge to about 2 cm, a car only needs metres.</p>
<h2>Data and model</h2>
<ul><li><b>Photos:</b> 40 photos of the hall's gallery stair from the hall scan. Each has a colour picture, a depth picture from an active stereo depth camera (the same principle as the G1's head camera) and the exact camera position.</li>
<li><b>The stair:</b> steel grating, 17 steps, rise 17.9 cm according to the hall model.</li>
<li><b>Picture-only model:</b> MoGe-2 (ViT-L, <a href="https://github.com/microsoft/MoGe">code</a>; weights CC BY-NC-SA 4.0). It turns one colour picture into depth in metres. Run once with the lens data given, once guessing the lens too.</li>
<li>All points are placed in the hall with the known camera positions, so only the depth differs between the methods.</li></ul>
<h2>Check 1: picture-only depth on its own</h2>
<img src="img/mono/side_views.png" alt="side views of the stair" style="max-width:100%">
<p class="sub">The stair from the side, all 40 photos together. Top: depth camera. Middle: picture only, lens known. Bottom: the same with the distance corrected per photo.</p>
<table><tr><th></th><th>Distance off against the depth camera</th><th>Point distance from the depth camera, 0.5 to 1.5 m away (median)</th><th>Same, all distances</th></tr>
<tr><td>Picture only, lens known</td><td>about 1 % in the median photo, but −9 % to +6 % between photos</td><td>14 cm</td><td>24 cm</td></tr>
<tr><td>Same, distance corrected per photo</td><td>(corrected)</td><td>8 cm</td><td>15 cm</td></tr>
<tr><td>Picture only, lens guessed</td><td>8 % too close in the median photo, −18 % to +2 %</td><td>20 cm</td><td>32 cm</td></tr></table>
<ul><li><b>Shape is good:</b> the picture-only model draws clean steps and the side beam; the depth camera is blurred by the grating.</li>
<li><b>Distance is the weak point:</b> up to about 7 % per photo, about 10 cm at 1.5 m. Because every photo is off by a different amount, the pooled view shows the stair lines doubled.</li>
<li><b>Lens data matters:</b> without it all errors grow.</li></ul>
<h2>Check 2: distance fixed from the floor, no depth camera</h2>
<p>A robot knows its camera's height and tilt above the floor (from its legs and its IMU). So each photo's picture-only depth was scaled so that the visible floor lands where it must. The depth camera was used only to judge the result.</p>
<table><tr><th>Measure</th><th>Result</th></tr>
<tr><td>Floor-based scale against the depth camera's scale</td><td>1.9 % apart in the median photo; more than 5 % apart in 10 of 40 photos (worst 26 %), mostly where little bare floor is visible</td></tr></table>
<h3>Step height from one photo (what one look of the robot gives)</h3>
<table><tr><th></th><th>Median rise</th><th>Middle 80 % of photos</th><th>Photos within 2 cm of 17.9 cm</th></tr>
<tr><td>Picture only, floor-corrected</td><td>17.5 cm</td><td>12 to 19.7 cm</td><td>54 %</td></tr>
<tr><td>Depth camera</td><td>19.5 cm</td><td>13.8 to 24.5 cm</td><td>24 %</td></tr></table>
<ul><li>On this grating stair, one picture-only look gives the step height better than one depth-camera look.</li>
<li>Neither is footstep-accurate from one look: single step heights are off by several centimetres, and some photos miss steps.</li>
<li>Points of the two methods stay 15 to 20 cm apart even where the scale agrees. Part of that is the depth camera's own blur on the grating, so it overstates the picture model's error.</li></ul>
<h2>What it means</h2>
<ul><li><b>Camera only is plausible for stairs</b> if the robot does what walking robots already do: combine many looks into a height map while walking, with the scale fixed from its own known camera height. One look alone is not enough, from either sensor.</li>
<li>The depth camera and the LiDAR then become teachers during training and a safety check, not the main input.</li>
<li>For simulation: learned pictures can be laid on top of the physics engine; the contact of the foot with the step still comes from physics.</li></ul>
<h2>Limits</h2>
<ul><li>Photos come from a hand-held scan camera standing still, not from the G1's head camera while walking.</li>
<li>No exact measurement of each step; 17.9 cm comes from the hall model, the depth camera itself gives about 19 cm when all photos are pooled.</li>
<li>One stair, one model, one day's light.</li></ul>
<h2>Next test</h2>
<p>Run the same on the G1's own head camera while it walks towards the stair, fuse the looks into a height map, and compare step heights and edges with the LiDAR map.</p>
"""
page("camera.html", "camera only", camp)

# ---------- speech and face: architecture, software, comparisons (added 13 Dec) ----------
_SF_CSS = "<style>.bxb{fill:var(--bg);stroke:var(--b);stroke-width:2.5} .bxc{fill:var(--bg);stroke:var(--c);stroke-width:2.5} .t1{fill:var(--fg);font-size:13.5px} .t2{fill:var(--mut);font-size:12.5px} .th{fill:var(--fg);font-size:15px;font-weight:600} .grp{fill:var(--card);stroke:var(--line);stroke-width:1.5} .pick{background:var(--card);font-weight:600}</style>"

def sf_speech():
    b = ['<text x="14" y="24" class="th">One turn of the conversation</text>']
    b.append('<rect x="10" y="40" width="200" height="330" rx="9" class="grp"/><text x="24" y="62" class="th">Robot</text>')
    b.append(_box(24, 76, 172, 62, ["4-mic array in the head,", "or a wireless microphone"], "bx", "Microphone", tc="t2"))
    b.append(_box(24, 186, 172, 62, ["plays the answer"], "bx", "Loudspeaker", tc="t2"))
    b.append(_box(24, 286, 172, 62, ["wave, handshake"], "bx", "Arms", tc="t2"))
    b.append('<rect x="250" y="40" width="230" height="330" rx="9" class="grp"/><text x="264" y="62" class="th">Client (no graphics card)</text>')
    b.append(_box(264, 76, 202, 56, ["Silero VAD cuts out sentences"], "bxa", "Speech detector", tc="t2"))
    b.append(_box(264, 146, 202, 56, ["has the person finished?"], "bx", "End-of-turn check", tc="t2"))
    b.append(_box(264, 216, 202, 56, ["asleep, listening, speaking"], "bx", "State machine", tc="t2"))
    b.append(_box(264, 286, 202, 62, ["plays the answer; microphone", "ignored while the robot speaks"], "bx", "Playback with echo guard", tc="t2"))
    b.append('<rect x="520" y="40" width="330" height="330" rx="9" class="grp"/><text x="534" y="62" class="th">Server (one graphics card)</text>')
    b.append(_box(534, 76, 302, 44, ["Whisper large-v3-turbo"], "bxa", "Speech to text", tc="t2"))
    b.append(_box(534, 132, 146, 56, ["Nemotron", "Content Safety"], "bxb", "Safety check", tc="t2"))
    b.append(_box(690, 132, 146, 56, ["e5 embeddings,", "2 best passages"], "bxc", "Retrieval", tc="t2"))
    b.append(_box(534, 200, 302, 56, ["Gemma 3 12B through Ollama, answer as JSON:", "meant for me? what to say? what next?"], "bxa", "Language model", tc="t2"))
    b.append(_box(534, 268, 146, 44, ["on the answer"], "bxb", "Safety check", tc="t2"))
    b.append(_box(690, 268, 146, 44, ["Piper, German"], "bxa", "Text to speech", tc="t2"))
    b.append(_box(534, 322, 146, 40, ["Sortformer + TitaNet"], "bx", "Who speaks", tc="t2", lh=16))
    b.append(_box(690, 322, 146, 40, ["InsightFace"], "bx", "Who is seen", tc="t2", lh=16))
    b.append('<line x1="196" y1="104" x2="258" y2="104" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="466" y1="100" x2="528" y2="100" class="ar" marker-end="url(#tm)"/><text x="497" y="92" class="t2" text-anchor="middle">sound</text>')
    b.append('<path d="M836,290 H844 V378 H365 V354" class="ar" marker-end="url(#tm)"/><text x="560" y="394" class="t2" text-anchor="middle">answer as sound, plus the next step (listen, say goodbye, sleep)</text>')
    b.append('<path d="M264,300 H240 V217 H202" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M264,244 H226 V332 H202" class="da" marker-end="url(#tm)"/>')
    return _svg(860, 404, "Speech architecture: robot, client and server, and the models on the server", "".join(b))

def sf_face():
    b = ['<text x="14" y="24" class="th">From a camera picture to a greeting by name</text>']
    b.append('<rect x="10" y="40" width="210" height="310" rx="9" class="grp"/><text x="24" y="62" class="th">Robot</text>')
    b.append(_box(24, 76, 182, 56, ["colour picture"], "bx", "Head camera", tc="t2"))
    b.append(_box(24, 152, 182, 70, ["sends pictures, keeps", "2 of the last 3 answers"], "bxa", "Face client", tc="t2"))
    b.append(_box(24, 252, 182, 70, ["wakes up, greets,", "asks for consent"], "bx", "Speech client", tc="t2"))
    b.append('<rect x="260" y="40" width="590" height="310" rx="9" class="grp"/><text x="274" y="62" class="th">Server (one graphics card)</text>')
    b.append(_box(274, 76, 130, 70, ["SCRFD finds", "faces and 5 points"], "bxa", "Detect", tc="t2"))
    b.append(_box(418, 76, 130, 70, ["turn and crop", "to 112 x 112"], "bx", "Straighten", tc="t2"))
    b.append(_box(562, 76, 130, 70, ["ArcFace R50:", "512 numbers"], "bxa", "Face print", tc="t2"))
    b.append(_box(706, 76, 130, 70, ["compare with", "stored prints"], "bxc", "Match", tc="t2"))
    b.append(_box(562, 170, 274, 60, ["big enough, sure, similar enough,", "clearly ahead of the second-best person"], "bxb", "Naming rule", tc="t2"))
    b.append(_box(274, 170, 274, 60, ["name, date, consent note, face prints.", "No pictures are stored"], "bx", "Stored people", tc="t2"))
    b.append(_box(274, 252, 562, 84, ["known face while the robot sleeps: greet by name", "stranger who gave a name: ask once, enrol only after a spoken yes", "&#8220;forget my face&#8221;: delete at once"], "bx", "Speech server", tc="t2"))
    b.append('<line x1="115" y1="132" x2="115" y2="146" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M206,180 H240 V111 H268" class="ar" marker-end="url(#tm)"/>')
    for x in (404, 548, 692):
        b.append(f'<line x1="{x}" y1="111" x2="{x+8}" y2="111" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="771" y1="146" x2="771" y2="164" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M562,214 H556 V240 H232 V200 H212" class="ar" marker-end="url(#tm)"/>')
    b.append('<line x1="115" y1="222" x2="115" y2="246" class="ar" marker-end="url(#tm)"/>')
    b.append('<path d="M212,290 H268" class="ar" marker-end="url(#tm)" marker-start="url(#tm)"/>')
    return _svg(860, 362, "Face recognition architecture: camera, face client, face service, naming rule and the link to speech", "".join(b))

speechp = _SF_CSS + """<p class="sub">Unitree G1 humanoid &middot; real robot and server &middot; state of 13 December 2026</p>
<h1>Speech: architecture, software and comparisons</h1>
<p>The G1 holds a short spoken conversation in German: it wakes up when called by name, answers questions about the place it stands in, and says goodbye. This page shows how the parts fit together, which software does each job, and which alternatives were compared before a part was chosen.</p>
<div class="box"><b>Status</b>
<ul><li><span class="ok">Built and shown to visitors</span> several times in November and December.</li>
<li>Switched off at the moment, to leave the graphics card to the stair training.</li>
<li>It only talks. A spoken instruction does not make the robot walk. The conversation can trigger a wave and a handshake, nothing else.</li></ul></div>
<p>The step-by-step setup with commands and gotchas is on the setup site: <a href="https://wookkim1031.github.io/g1-setup/voice.html">Voice</a>.</p>

<h2>Architecture</h2>
<figure>""" + sf_speech() + """<figcaption>Three parts. The robot only has ears, a mouth and arms. The client is a small program next to the microphone. The server keeps all models loaded on one graphics card. Blue: the models every turn needs. Orange: safety. Green: retrieval. The dashed arrow is the gesture command.</figcaption></figure>
<ul><li><b>Why three parts:</b> the heavy models can move to a stronger computer without changing anything on the robot.</li>
<li><b>One request per turn:</b> the client sends one sentence as sound and gets back the answer as sound, plus what to do next.</li>
<li><b>The language model decides the flow:</b> it answers in a fixed form with five fields: was this meant for me, what do I say, what comes next (listen, say goodbye, sleep), did the person give a name, did the person agree to face enrolment.</li>
<li><b>If a side service is missing</b> (who speaks, who is seen), speech works as before without it.</li></ul>

<h2>Software, part by part</h2>
<table><tr><th>Job</th><th>Software</th><th>What it does here</th><th>Measured</th></tr>
<tr><td>Sound in</td><td>The robot's own 4-microphone array (network stream), or a wireless microphone with two channels</td><td>16,000 samples per second. With the wireless set, each channel is one person</td><td>&ndash;</td></tr>
<tr><td>Speech detection</td><td><b>Silero VAD</b> (ONNX Runtime). The first version used loudness only</td><td>Cuts sentences out of the sound stream</td><td>Sentence ends after 0.5 s of quiet</td></tr>
<tr><td>Wake word</td><td>No model of its own: text match on the speech-to-text output</td><td>The robot's name, or a greeting, wakes it. Words at least 75 % similar to the name count</td><td>Miss rate not measured</td></tr>
<tr><td>End of turn</td><td>A text rule, no model</td><td>If a sentence stops on "and", "because" or trails off, the client listens on and sends the joined sound again</td><td>Written from 618 sentences heard at one event</td></tr>
<tr><td>Speech to text</td><td><b>Whisper large-v3-turbo</b></td><td>Writes down one sentence</td><td>0.06 to 0.1 s per sentence; 5 % word errors in quiet</td></tr>
<tr><td>Safety check</td><td><b>Nemotron Content Safety</b> (4 billion parameters)</td><td>Judges the question while the answer is written, then the answer before it is spoken</td><td>19 of 19 German test cases right; about 0.2 s per check</td></tr>
<tr><td>Retrieval</td><td><b>multilingual-e5-base</b> embeddings over about 170 web pages and a hand-written fact file</td><td>Hands the two best-fitting passages and today's date to the language model</td><td>0.03 to 0.06 s</td></tr>
<tr><td>Language model</td><td><b>Gemma 3</b>, 12 billion parameters, served by <b>Ollama</b>, answer forced into a JSON form</td><td>Writes the answer in at most two sentences and decides the next step</td><td>0.6 to 0.9 s for the answer</td></tr>
<tr><td>Text to speech</td><td><b>Piper</b> with a German voice, sound packed with Opus</td><td>Reads the answer aloud</td><td>0.1 to 0.6 s</td></tr>
<tr><td>Sound out</td><td>Unitree SDK, <code>AudioClient.PlayStream</code></td><td>Plays the answer on the robot's loudspeaker</td><td>&ndash;</td></tr>
<tr><td>Gestures</td><td>Unitree's arm-action service</td><td>Wave on wake-up and goodbye, handshake when it learns a name. The end of the handshake is felt through the arm's motor forces</td><td>&ndash;</td></tr>
<tr><td>Who speaks</td><td><b>Streaming Sortformer v2</b> and <b>TitaNet-large</b> (NVIDIA NeMo)</td><td>Splits a clip by speaker and makes a voice print per speaker. Experimental</td><td>30 to 50 ms per clip</td></tr>
<tr><td>Who is seen</td><td>InsightFace, see the <a href="face.html">face page</a></td><td>Greets a known face by name</td><td>Not yet on the robot</td></tr>
<tr><td>Link robot to server</td><td>SSH tunnel over a private network (WireGuard-based)</td><td>The client on the robot's onboard computer reaches the server without a cable</td><td>&ndash;</td></tr></table>

<h2>Time for one turn</h2>
<table><tr><th>Stage</th><th class="n">Time</th></tr>
<tr><td>Waiting for the end of the sentence (client)</td><td class="n">about 0.5 s</td></tr>
<tr><td>Speech to text</td><td class="n">0.06 to 0.1 s</td></tr>
<tr><td>Retrieval</td><td class="n">0.03 to 0.06 s</td></tr>
<tr><td>Language model reads the prompt</td><td class="n">0.24 to 0.58 s</td></tr>
<tr><td>Language model writes the answer</td><td class="n">0.6 to 0.9 s (1.7 s when long)</td></tr>
<tr><td>Safety check of the answer</td><td class="n">about 0.2 s</td></tr>
<tr><td>Text to speech and packing</td><td class="n">0.1 to 0.6 s</td></tr>
<tr><td><b>One turn on the server</b></td><td class="n"><b>about 1.5 to 2 s</b></td></tr></table>
<p>Measured on 2 December on a server with one 32 GB graphics card. The wireless link to the robot is not included.</p>

<h2>Comparisons</h2>
<p>The row with the grey background is the one in use.</p>
<h3>1. Speech to text</h3>
<p>150 German sentences from the public FLEURS test set (34 minutes), once clean and twice with real room noise mixed in. The numbers are word error rates: lower is better.</p>
<table><tr><th>Model</th><th class="n">Quiet</th><th class="n">Noise at 10 dB</th><th class="n">Noise at 5 dB</th><th class="n">Time per sentence</th></tr>
<tr class="pick"><td>Whisper large-v3-turbo</td><td class="n">5.0 %</td><td class="n">11.5 %</td><td class="n">24.9 %</td><td class="n">0.33 s</td></tr>
<tr><td>Parakeet TDT 0.6B v3</td><td class="n">5.0 %</td><td class="n">12.1 %</td><td class="n">21.5 %</td><td class="n">0.10 s</td></tr></table>
<ul><li>Parakeet is three times faster and equally accurate on this test.</li>
<li><b>Whisper stayed:</b> Parakeet detects the language itself and answered real German recordings from the robot's microphone in English.</li>
<li>The robot's built-in speech recognition could not be used from our code: its interface returned an error.</li></ul>
<h3>2. Embedding model for retrieval</h3>
<p>22 test questions over the same text collection (472 passages).</p>
<table><tr><th>Model</th><th class="n">Right passage first</th><th class="n">Right passage in the top 3</th><th class="n">Time per question</th></tr>
<tr class="pick"><td>multilingual-e5-base</td><td class="n">19 of 22</td><td class="n">21 of 22</td><td class="n">6 ms</td></tr>
<tr><td>llama-nemotron-embed-1b-v2</td><td class="n">19 of 22</td><td class="n">21 of 22</td><td class="n">14 ms</td></tr></table>
<p>Same score, so the faster and smaller model stayed.</p>
<h3>3. Additions to retrieval</h3>
<table><tr><th>Addition</th><th>Result on 56 test questions</th></tr>
<tr><td>Cleaning the page text (footers, duplicate pages, event dates in the passage head)</td><td>Right passage first: 36 to 41 of 43. Right answer after the whole chain: 45 to 49 of 50</td></tr>
<tr><td>Keyword search next to the embeddings (BM25 hybrid)</td><td>Not worth it</td></tr>
<tr><td>A reranking model</td><td>Not worth it</td></tr>
<tr><td>A score threshold for off-topic questions</td><td>Not worth it</td></tr></table>
<h3>4. Language model</h3>
<table><tr><th>Model</th><th>Result</th></tr>
<tr class="pick"><td>Gemma 3, 12 billion parameters</td><td>Short German answers, follows the JSON form</td></tr>
<tr><td>Qwen 3, 30 billion parameters</td><td>Its thinking text leaked into the spoken answer with the Ollama version we ran. Not used for speech</td></tr>
<tr><td>One speech-to-speech model in the cloud (Gemini Live)</td><td>A variant was written and never run. It needs internet, and the chain above runs fully on our own server</td></tr></table>
<p>This is a choice from trying, not a scored test.</p>
<h3>5. Where the models run</h3>
<table><tr><th>Computer</th><th class="n">Time per answer, whole chain</th></tr>
<tr class="pick"><td>Server with one 32 GB graphics card</td><td class="n">1.0 to 1.6 s</td></tr>
<tr><td>Small desktop AI computer</td><td class="n">2.5 to 3.4 s</td></tr></table>
<p>Under two seconds feels like a slow person. Over three feels broken.</p>
<h3>6. Voice prints: who is speaking</h3>
<table><tr><th>Model</th><th class="n">Right person</th><th class="n">Similarity, same person</th><th class="n">Similarity, other person</th></tr>
<tr><td>ECAPA</td><td class="n">3 of 3</td><td class="n" colspan="2">smaller gap between the two</td></tr>
<tr class="pick"><td>TitaNet-large</td><td class="n">3 of 3</td><td class="n">0.45</td><td class="n">0.25</td></tr></table>
<p>Both were right on the few labelled turns we have. TitaNet keeps the two people further apart, so it was chosen. Three turns is a very small sample.</p>
<p>How the logic around the voice print changed, replayed on one recorded demo with two people:</p>
<table><tr><th>Version</th><th class="n">Turns given to the right person</th></tr>
<tr><td>Short clip counts as the current partner (live demo)</td><td class="n">2 of 4</td></tr>
<tr><td>Memory of the last 60 s, voices linked across clips</td><td class="n">3 of 4</td></tr>
<tr class="pick"><td>Same, and the voice print grows with each linked turn</td><td class="n">4 of 4</td></tr></table>
<h3>7. Speech detection</h3>
<table><tr><th>Method</th><th>Notes</th></tr>
<tr><td>Loudness against the room's own noise (first version)</td><td>Simple, but every loud sound went to the server</td></tr>
<tr class="pick"><td>Silero VAD (second version)</td><td>Reacts to speech, not to loudness. The two were not measured side by side</td></tr></table>

<h2>Limits</h2>
<ul><li><b>No error rate on the robot's own microphone.</b> The numbers above are test sentences with noise added. Real recordings from the robot have no written reference.</li>
<li><b>Wake word reliability is not measured:</b> how often it misses, and how often it wakes by mistake.</li>
<li><b>Voice prints rest on a handful of turns.</b> A test set with several people at two distances is planned, not recorded.</li>
<li><b>Short questions are misheard more often</b> than full sentences.</li></ul>
"""
page("speech.html", "speech, architecture and comparisons", speechp)

facep = _SF_CSS + """<p class="sub">Unitree G1 humanoid &middot; server only so far &middot; state of 13 December 2026</p>
<h1>Face recognition: architecture, software and comparisons</h1>
<p>The goal: the G1 greets a person by name before they speak. This page shows how the parts fit together, which software was chosen, and what it was compared with.</p>
<div class="box"><b>Status</b>
<ul><li><span class="ok">Built on 8 December</span> and wired into the speech system the same day.</li>
<li><span class="bad">Never run with the robot's camera.</span> All tests used a public sample picture. Nobody is enrolled.</li>
<li>Switched off at the moment.</li></ul></div>

<h2>Architecture</h2>
<figure>""" + sf_face() + """<figcaption>The robot only sends pictures and receives names. Detection and matching run on the server's graphics card. Blue: the models. Orange: the rule that decides whether a name is said. Green: the comparison with the stored people.</figcaption></figure>
<ul><li><b>One tunnel:</b> the pictures travel through the speech server's address, so the robot needs no second connection.</li>
<li><b>Speech keeps working</b> when there is no camera or no face service.</li>
<li><b>No picture is stored anywhere.</b> Only the face print, a list of 512 numbers, is kept.</li></ul>

<h2>Software</h2>
<table><tr><th>Job</th><th>Software</th><th>Notes</th></tr>
<tr><td>Find faces</td><td><b>SCRFD</b>, from the InsightFace model pack <code>buffalo_l</code></td><td>Gives a box and five face points (eyes, nose, mouth corners)</td></tr>
<tr><td>Face print</td><td><b>ArcFace</b> with a ResNet-50, same pack</td><td>Turns a straightened face into 512 numbers; similar faces get similar numbers</td></tr>
<tr><td>Running the models</td><td>ONNX Runtime on the graphics card</td><td>21 ms per 1280 x 720 picture, 0.7 GB of graphics memory, 0.9 GB of RAM</td></tr>
<tr><td>Service</td><td>A small web service in Python: recognise, enrol, list people, delete a person</td><td>Listens on the server itself only</td></tr>
<tr><td>Client on the robot</td><td>Python with OpenCV; picture sources: RealSense, Unitree's video service, webcam, or a file</td><td>The Unitree source is untested on this robot</td></tr>
<tr><td>Link to speech</td><td>Events to the speech client, questions to the speech server</td><td>See the <a href="speech.html">speech page</a></td></tr></table>
<p><b>Licence:</b> the InsightFace models are for non-commercial research only. That fits a lab and a thesis, not a product.</p>

<h2>When a name is said</h2>
<table><tr><th>Check</th><th>Value</th></tr>
<tr><td>Face width in the picture</td><td>at least 40 pixels</td></tr>
<tr><td>The detector is sure it is a face</td><td>at least 0.6</td></tr>
<tr><td>Similarity to the best-matching person</td><td>at least 0.45</td></tr>
<tr><td>Lead over the second-best person</td><td>at least 0.05</td></tr>
<tr><td>Same name in the last three pictures</td><td>2 of 3</td></tr>
<tr><td>Same person greeted again</td><td>at most once per 10 minutes</td></tr></table>
<p>The value 0.45 is the starting value. It has not been checked on our own recordings.</p>

<h2>Consent</h2>
<ul><li>A face is biometric data under the GDPR. Only people who agreed are enrolled.</li>
<li>The robot asks a stranger once per conversation, and only after the person gave a name: may I remember your face? I store no photo, only a pattern of numbers.</li>
<li>Only a clear spoken yes enrols. The stored entry carries the date and what the person said.</li>
<li>"Forget my face" deletes the entry at once.</li>
<li>Known limit: whoever says yes is assumed to be the face in front of the robot.</li></ul>

<h2>Comparisons</h2>
<p>The options below were compared by reading papers and repositories on 5 December. <b>None of the other models was run by us.</b> The accuracy numbers are the authors' own, on public benchmarks.</p>
<h3>1. Recognition models</h3>
<table><tr><th>Model</th><th>Year</th><th>Reported by its authors</th><th>Licence of the weights</th></tr>
<tr class="pick"><td>ArcFace in InsightFace's <code>buffalo_l</code></td><td>2019 line</td><td>not read</td><td>non-commercial research only</td></tr>
<tr><td>AdaFace IR101</td><td>2022</td><td>IJB-C 97.66</td><td>commercial use needs a licence from the university</td></tr>
<tr><td>AdaFace ViT with KP-RPE</td><td>2024</td><td>IJB-C 97.82; TinyFace rank-1 76.10</td><td>no licence stated</td></tr>
<tr><td>TopoFR R100 / R200</td><td>2024</td><td>IJB-C 97.60 / 97.84</td><td>no licence stated; repository archived</td></tr></table>
<ul><li>All report about 97 to 98 % on the same benchmark. The models have changed little since 2022.</li>
<li><b>TinyFace is the closest to our case</b> (faces 55 to 110 pixels wide at 1.5 to 4 m). KP-RPE leads there, so it is the candidate to test next.</li>
<li>General picture models (DINOv2, CLIP) with small add-ons are not better for faces yet.</li></ul>
<h3>2. Toolkits</h3>
<table><tr><th>Toolkit</th><th>What it gives</th><th>Why chosen or not</th></tr>
<tr class="pick"><td>InsightFace</td><td>Detect, straighten, face print, in one Python package</td><td>Quickest working route; we keep our own small table of names</td></tr>
<tr><td>DeepFace</td><td>Many detectors and recognisers behind one interface</td><td>Not needed for one model</td></tr>
<tr><td>CompreFace</td><td>Docker service with a web interface</td><td>More than this use needs</td></tr>
<tr><td>ROS4HRI</td><td>The ROS 2 standard for people around a robot</td><td>Older face model; gives anonymous ids, not names, at run time</td></tr>
<tr><td>Frigate</td><td>Camera recorder with a face library</td><td>Built for fixed cameras</td></tr></table>
<h3>3. Face detectors</h3>
<table><tr><th>Detector</th><th class="n">WIDER FACE easy / medium / hard</th><th>Licence</th></tr>
<tr class="pick"><td>SCRFD (10G model)</td><td class="n">95.4 / 94.0 / 82.8</td><td>non-commercial research only</td></tr>
<tr><td>YuNet (OpenCV)</td><td class="n">88.4 / 86.6 / 75.0</td><td>MIT</td></tr></table>

<h2>Self-test</h2>
<p>One public sample picture with six people. Three were enrolled from one crop each, three stayed strangers. The picture was then shrunk and blurred.</p>
<table><tr><th>Face width</th><th class="n">Right name</th><th class="n">Wrong name</th><th class="n">Strangers left unnamed</th><th class="n">Similarity of the enrolled people</th></tr>
<tr><td>about 100 px (original)</td><td class="n">3 of 3</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.98</td></tr>
<tr><td>about 80 px, blurred</td><td class="n">3 of 3</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.95 to 0.98</td></tr>
<tr><td>about 60 px, blurred</td><td class="n">3 of 3</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.89 to 0.96</td></tr>
<tr><td>about 48 px, blurred</td><td class="n">3 of 3</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.82 to 0.93</td></tr>
<tr><td>about 40 px, blurred</td><td class="n">2 of 3</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.70 to 0.88</td></tr>
<tr><td>about 32 px and 24 px</td><td class="n">0, below the size limit</td><td class="n">0</td><td class="n">3 of 3</td><td class="n">0.40 to 0.82</td></tr></table>
<ul><li>Different people scored at most 0.22 against each other (15 pairs).</li>
<li><b>This test is easy.</b> The enrolled print and the test faces come from the same photo. On another day, in other light and from another angle, similarities are typically 0.5 to 0.8.</li>
<li>The conversation flow was tested with made-up names on the same picture: ask, yes, enrolled, greeted later, forget; no, nothing stored; no face, no question. All passed.</li></ul>

<h2>How far away it can work</h2>
<p>Worked out from the head camera's colour lens (69 degrees wide) and a face about 15 cm wide. Not measured.</p>
<table><tr><th>Colour resolution</th><th class="n">Face is 40 px wide (the limit) at</th><th class="n">60 px wide at</th></tr>
<tr><td>1280 x 720</td><td class="n">about 3.5 m</td><td class="n">about 2.3 m</td></tr>
<tr><td>640 x 480</td><td class="n">about 1.7 m</td><td class="n">about 1.2 m</td></tr></table>
<p>The camera is tilted down for walking. A standing adult's face enters the colour picture only from about 2 to 3 m, so the usable window is about 2 to 3.5 m at the higher resolution.</p>

<h2>Limits and next steps</h2>
<ul><li><b>No real camera pictures, no real voices, no robot.</b> That is the next test: enrol one person with consent and see whether the robot greets them by name.</li>
<li><b>The threshold needs our own recordings</b> with people who are not enrolled. Published tests say that telling "known" from "unknown" is where such systems are still weak.</li>
<li>Blur while the robot walks is not measured.</li>
<li>A weak face match could be confirmed by the voice print. Not built.</li></ul>
<h2>Sources</h2>
<ul class="src"><li><a href="https://github.com/deepinsight/insightface">InsightFace</a> (SCRFD, ArcFace, the <code>buffalo_l</code> pack)</li>
<li><a href="https://github.com/mk-minchul/AdaFace">AdaFace</a>, <a href="https://arxiv.org/abs/2403.14852">KP-RPE</a>, <a href="https://arxiv.org/html/2410.10587v2">TopoFR</a></li>
<li><a href="https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet">YuNet</a>, <a href="https://github.com/serengil/deepface">DeepFace</a>, <a href="https://github.com/ros4hri/hri_face_identification">ROS4HRI</a>, <a href="https://docs.frigate.video/configuration/face_recognition">Frigate</a></li>
<li><a href="https://arxiv.org/abs/2409.07220">Watchlist Challenge</a> (known against unknown faces)</li></ul>
"""
page("face.html", "face recognition, architecture and comparisons", facep)
selfp = '<h1>Self view</h1>\n<p class="sub">14 December 2026. The aim: see the robot live inside a current picture of its surroundings, the way a car shows itself and the road on its screen. This page describes the first version. It has run with made-up data only, not with the robot.</p>\n<h2>In short</h2>\n<ul>\n<li>A browser page shows the G1 at its position in the hall model, with its planned path, its goal, people nearby and a rendered view from its head camera.</li>\n<li>A bridge reads the robot\'s pose and joint angles and passes them on. It only listens and cannot move the robot.</li>\n<li>A pipeline turns a phone video of a changed area into a 3D picture (a Gaussian splat) placed in the robot\'s map, and lists what changed.</li>\n<li>Not done: the run with the real robot, people from the cameras, and the splat inside the page (the page still shows the hand-built hall model).</li>\n</ul>\n<h2>How the parts fit</h2>\n<figure><svg viewBox="0 0 760 250" role="img" aria-label="Data flow of the self view" style="width:100%;max-width:760px;font:13px system-ui,sans-serif">\n<defs><marker id="sva" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0L10,5L0,10z" fill="currentColor"/></marker></defs>\n<g fill="none" stroke="currentColor" stroke-width="1.2">\n<rect x="10" y="20" width="170" height="54" rx="8"/><rect x="10" y="98" width="170" height="54" rx="8"/><rect x="10" y="176" width="170" height="54" rx="8"/>\n<rect x="250" y="59" width="150" height="54" rx="8"/><rect x="470" y="59" width="130" height="54" rx="8"/><rect x="250" y="176" width="150" height="54" rx="8"/><rect x="620" y="20" width="130" height="210" rx="8"/>\n<path d="M180,47 L250,78" marker-end="url(#sva)"/><path d="M180,125 L250,96" marker-end="url(#sva)"/><path d="M400,86 L470,86" marker-end="url(#sva)"/><path d="M600,86 L620,86" marker-end="url(#sva)"/>\n<path d="M180,203 L250,203" marker-end="url(#sva)"/><path d="M400,203 L620,203" marker-end="url(#sva)"/></g>\n<g fill="currentColor" text-anchor="middle">\n<text x="95" y="43">Navigation stack</text><text x="95" y="61" opacity=".7">pose, plan, goal</text>\n<text x="95" y="121">Robot low-level state</text><text x="95" y="139" opacity=".7">29 joint angles</text>\n<text x="95" y="199">Phone video</text><text x="95" y="217" opacity=".7">of a changed area</text>\n<text x="325" y="82">Bridge</text><text x="325" y="100" opacity=".7">listens only</text>\n<text x="535" y="82">State server</text><text x="535" y="100" opacity=".7">merges, 20 Hz</text>\n<text x="325" y="199">Splat pipeline</text><text x="325" y="217" opacity=".7">one command</text>\n<text x="685" y="110">Self view</text><text x="685" y="128" opacity=".7">page in the</text><text x="685" y="146" opacity=".7">browser</text></g></svg><figcaption>Top row: live data. The bridge has two senders, one for the pose and one for the joints; the server merges them. Bottom row: the surroundings. Today the page shows the hall model; the splat from the pipeline is the planned replacement.</figcaption></figure>\n<h2>The page</h2>\n<table><tr><th style="width:26%">Part</th><th>What it shows</th></tr>\n<tr><td>Robot</td><td>The G1 model at its map position and heading. With joint data the body takes the measured pose; without it the legs are animated from the speed, and the page says which of the two it is.</td></tr>\n<tr><td>Camera modes</td><td>Behind the robot, top-down, and free.</td></tr>\n<tr><td>Overlays</td><td>Planned path, goal ring, people as markers with the distance to the nearest one.</td></tr>\n<tr><td>Head camera</td><td>A small window with the view from the head camera, rendered from the model. The lens values are defaults, not the calibrated ones.</td></tr>\n<tr><td>Status line</td><td>Where the data comes from (made-up, replay of a recording, or the bridge) and how old it is. Joint angles older than one second are not shown as measured.</td></tr></table>\n<h2>The bridge</h2>\n<p>The bridge runs next to the navigation stack. It creates no publisher and no command client, so it has no way to send anything to the robot.</p>\n<table><tr><th style="width:26%">Sender</th><th>Reads</th><th>Needs</th></tr>\n<tr><td>Pose</td><td>the transform from the map to the robot, the current plan, and its last point as the goal</td><td>ROS 2 and the navigation stack running</td></tr>\n<tr><td>Joints</td><td>the 29 motor angles from the robot\'s low-level state</td><td>the robot switched on and the cable</td></tr>\n<tr><td>Self-test</td><td>nothing; sends a made-up pose and joint angles</td><td>no robot</td></tr></table>\n<p>State format, one JSON object: <code>t, x, y, yaw</code> in the map frame, and optionally <code>joints</code> (by joint name) or <code>q</code> (29 angles in motor order), <code>people</code>, <code>path</code>, <code>goal</code>, <code>note</code>.</p>\n<h2>The splat pipeline</h2>\n<p>Furniture in the hall moves, so a model built once goes out of date. The pipeline rebuilds the picture of one area from a phone video with one command.</p>\n<table><tr><th style="width:5%">#</th><th style="width:22%">Step</th><th>What happens</th></tr>\n<tr><td>1</td><td>Frames</td><td>Up to 400 sharp frames are picked from the video.</td></tr>\n<tr><td>2</td><td>Camera poses</td><td>Structure from motion finds where the camera was for each frame. The scale comes from the height the camera was held at.</td></tr>\n<tr><td>3</td><td>Placement</td><td>The result is fitted into the robot\'s map frame against the building only (walls, columns, railing, roof), not against furniture. If too few points fit, the pipeline stops and says so.</td></tr>\n<tr><td>4</td><td>Splat</td><td>A Gaussian splat is trained, already in the map frame.</td></tr>\n<tr><td>5</td><td>Change list</td><td>New: surfaces that several cameras agree on and that are not in the map. Gone: map points that the cameras look through.</td></tr>\n<tr><td>6</td><td>Views</td><td>A replay (photo next to render) and the view of a robot camera moving along a given path.</td></tr></table>\n<h3>Test on one video</h3>\n<p>One phone video of the upper floor, 307 frames, for which a careful hand fit existed to compare with.</p>\n<table><tr><th>Measure</th><th>First version</th><th>After the fixes</th></tr>\n<tr><td>Placement</td><td>needed the floor level and a rough position as a hint</td><td>found without a hint</td></tr>\n<tr><td>Scale against the hand fit (1.0095)</td><td>about 5 % too large</td><td>1.005</td></tr>\n<tr><td>Partition walls against the model</td><td>10 to 30 cm off</td><td>within 10 cm</td></tr>\n<tr><td>Held-out photos (PSNR)</td><td>27.2 dB</td><td>28.5 dB</td></tr>\n<tr><td>Change list</td><td>one "new object" 20 m wide, made of splat noise</td><td>9 new and 12 gone groups of furniture size</td></tr></table>\n<p>Training took 12 minutes for 15,000 steps and 3.2 million Gaussians.</p>\n<h3>What went wrong on the way</h3>\n<ul>\n<li><span class="bad">Scale cannot be found from the geometry alone.</span> Several scales between 0.97 and 1.10 fitted the walls about equally well, because the long back wall fits at any scale. The pipeline now trusts the camera height and searches only within 4 % of it. So the scale is only as good as the stated camera height.</li>\n<li><span class="bad">The first change list counted single splat points.</span> Noise streaks near the camera path became objects. Requiring agreement between several cameras removed them.</li>\n<li><span class="bad">An old recording was refused, correctly.</span> For a ground-floor recording only 157 of 797 images had found a camera pose. The placement step reported that too few points fit and stopped.</li>\n</ul>\n<h3>Second test: a recording from the robot\'s camera (failed)</h3><p>399 images from an older recording made with a camera on the robot, which looks down at the floor.</p><table><tr><th style=\"width:30%\">Step</th><th>Result</th></tr><tr><td>Camera poses</td><td>382 of 399 images found a pose. An earlier attempt on the same recording reached 157 of 797.</td></tr><tr><td>Placement against the building</td><td><span class=\"bad\">Refused.</span> 9 % of the wall-height points within 10 cm (40 % needed), median miss 1.2 m. A camera that looks down sees few walls.</td></tr><tr><td>Placement from the robot\'s own path</td><td><span class=\"bad\">Refused.</span> Camera positions and the robot\'s logged path disagree by 0.7 m in the median. The middle of the recording fits to 0.4 to 0.8 m, the first fifth is 6 to 12 m off.</td></tr></table><p>So the reconstruction of this recording is bent in itself, and no placement can repair that. In both cases the pipeline stopped before training instead of producing a wrongly placed result. For robot recordings the robot\'s known poses would have to guide the reconstruction from the start; that is not built.</p><h2>Limits</h2>\n<ul>\n<li>It works on one handheld video and failed on one recording from the robot\'s own camera (see below). That is the whole test base.</li>\n<li>The change list compares against a hand-built model whose upper-floor furniture was placed only roughly. So most groups are differences between model and reality, not changes over time. They were not checked one by one.</li>\n<li>The self view has never received data from the robot. The two real senders follow the pattern of our existing read-only scripts but have not run.</li>\n<li>The splat shows a real look only where the video was filmed.</li>\n</ul>\n<h2>Code</h2>\n<p>In the repository under <a href="https://github.com/wookkim1031/g1-stair-training/tree/main/selfview">selfview/</a>: the state server, the bridge and the page. The page needs a hall model file and the robot model, which are not in the repository.</p>\n<h2>Next</h2>\n<ol><li>Run server and bridge on the robot\'s control PC and check pose and joints against the real robot standing still.</li>\n<li>Show the splat in the page instead of the hand-built model.</li>\n<li>Feed people from the cameras.</li>\n<li>Use the calibrated head-camera values.</li></ol>\n'
page("selfview.html", "self view", selfp)

# ---------- overview page: one table per group ----------
_DESC = {
 "story.html": ("The first two days in pictures: the wrong success rate, the backward walker, the face-the-goal fix, the review teams", "Results, 10-11 Dec"),
 "sonic.html": ("What the pretrained walking model can do on steps, and why small adapters inside it did not help", "Results, negative"),
 "scratch.html": ("Every run trained from zero, with its numbers, up to the face-the-goal fix", "Results"),
 "log.html": ("Each question asked after the first good run, the test, and what came out", "Results, 11-12 Dec"),
 "loop.html": ("An AI agent changes the recipe one step at a time; a fixed script trains, tests and keeps only what improves the score", "Results, running since 14 Dec"),
 "search.html": ("Ten additions to the training recipe, each trained alone and tested the same way", "Results, updated 13 Dec"),
 "grail.html": ("Ready-made G1 motions with stair clips, tested on a copy of our stair", "Partly done"),
 "depth.html": ("The walking policy that sees with its head depth camera, V0 to V7: drawings, training curves and videos", "Results, 20 Dec"),
 "v8.html": ("The camera policy on real stair shapes, why it needs a memory, first sitting tests, and what two agent teams found", "Results, 20 Dec"),
 "plan.html": ("The setup, the two routes, and why three tests were chosen", "Background"),
 "method.html": ("The test cells, the old check and its faults, the strict check", "Background"),
 "techniques.html": ("Every training method in plain words, with the math and pictures", "Background"),
 "papers.html": ("Stair methods in the literature, as diagrams, with the source list", "Reading"),
 "papers2.html": ("How other groups command a stair policy: speed, goal point or waypoint", "Reading"),
 "papers3.html": ("Nine teams looked at the problem again from zero", "Reading"),
 "next.html": ("What to train if a lot of computing power were available", "Plan, nothing run"),
 "ideas.html": ("Ideas proposed by a team of language-model agents", "Ideas, nothing run"),
 "brain.html": ("How seeing, talking, deciding and moving could become one system on one graphics card", "Plan, parts built"),
 "camera.html": ("Can plain pictures replace the depth camera on a stair? Two checks on the real stair", "Results, 13 Dec"),
 "speech.html": ("The spoken conversation: how the parts fit together, the software for each job, and seven comparisons", "Running; switched off right now"),
 "selfview.html": ("The robot shown live inside a model of its surroundings: the page, the read-only bridge, and the pipeline that turns a phone video into an up-to-date 3D picture", "First version; not yet run with the robot"),
 "face.html": ("Greeting by name: detector, face print, naming rule, consent, and the options it was compared with", "Built; not yet on the robot"),
}
_GNOTE = {"Stairs: results": "What was trained and tested, in the order it happened.",
          "Stairs: method": "How the training works and how a result is judged.",
          "Stairs: reading": "What other groups do.",
          "Stairs: next": "Plans and ideas. Nothing on these pages has been run unless it says so.",
          "Brain and senses": "Beyond stairs: the larger system and one camera test.",
          "Speech and face": "What the robot hears, says and sees of people."}
_ov = ['<p class="sub">Unitree G1 humanoid &middot; reports from the lab &middot; updated 23 December 2026</p>',
       '<h1>Unitree G1: training and test reports</h1>',
       '<p>These pages report what was tried with a <b>Unitree G1</b> humanoid: teaching it to climb stairs in simulation, and the speech and face recognition built around it. Each page covers one topic and says at the top whether it is a result, a plan or reading.</p>',
       '<p><b>New here?</b> Start with <a href="summary.html">the project in brief</a>: results, simulation and software on one page.</p>',
       '<p>Every attempt in date order, failures included, is on one page: <a href="fulllog.html">the full log</a>.</p>',
       '<p>Results are reported as measured, including the ones that failed. How the tools are set up is on a second site: <a href="https://wookkim1031.github.io/g1-setup/">G1 setup notes</a>.</p>',
       '<h2>Where things stand</h2>',
       '<table><tr><th>Topic</th><th>State</th><th>Read</th></tr>',
       '<tr><td><b>Stairs, simulation</b></td><td>A policy trained from zero passes the strict check on 17.9 cm stairs: 96 to 99 % going up over three seeds, 66 to 85 % going down (12 Dec). It fails on models of our two real stairs and under robot-like sensing. Later clips showed hopping, which the check does not catch.</td><td><a href="log.html">Log</a>, <a href="search.html">Recipe search</a>, <a href="next.html">Next</a></td></tr>',
       '<tr><td><b>Stairs, pretrained model</b></td><td>Nothing built on the pretrained walking model climbs a 17.9 cm stair. The old "85 % success" did not measure climbing.</td><td><a href="sonic.html">Pretrained model</a></td></tr>',
       '<tr><td><b>Steps with the depth camera</b></td><td>The version without memory crosses 12 of 13 steps in simulation. V7 is the first version where a memory helps: 93 of 104 simulated walks with it, 73 with it erased. That is one training. A second one failed, and three steadier ones do not confirm it so far (95 of 120 against 87 in the dark). V8, trained on stairs, finished 638 of 775 new stair walks after a long training (round 6,000, 21 Dec). Penalties for touching the steps made going up cleaner, going down not yet (23 Dec). On the real robot (23 Dec) V7 with memory stopped more calmly than the same walker without memory, a first sign from few stops. V8 could not stand still in front of a low step and went down in the safety rope.</td><td><a href="depth.html">Depth camera policy</a>, <a href="v8.html">V8 on stairs</a>, <a href="robot.html">Real robot</a></td></tr>',
       '<tr><td><b>Stairs, real robot</b></td><td>No stair has been climbed on the robot.</td><td>&ndash;</td></tr>',
       '<tr><td><b>Speech</b></td><td>Runs on the real robot and has been shown to visitors. One turn takes 1.5 to 2 s on the server.</td><td><a href="speech.html">Speech</a></td></tr>',
       '<tr><td><b>Self view</b></td><td>A page shows the robot at its pose inside the hall model, with path, goal and people. Tested with made-up data only (14 Dec).</td><td><a href="selfview.html">Self view</a></td></tr>',
       '<tr><td><b>Face recognition</b></td><td>Built and tested on a sample picture only. Not yet tried with the robot\'s camera.</td><td><a href="face.html">Face recognition</a></td></tr></table>',
       '<h2>Pages</h2>']
for g, items in GROUPS[1:]:
    _ov.append(f"<h3>{g}</h3><p class=\"sub\">{_GNOTE[g]}</p><table><tr><th style=\"width:24%\">Page</th><th>What it covers</th><th style=\"width:22%\">Status</th></tr>")
    for f, t in items:
        d, s = _DESC[f]
        _ov.append(f'<tr><td><a href="{f}">{t}</a></td><td>{d}</td><td>{s}</td></tr>')
    _ov.append("</table>")
_ov.append("""<h2>Words used on every page</h2>
<table><tr><th style="width:24%">Word</th><th>Meaning</th></tr>
<tr><td><b>Policy</b></td><td>The small neural network that turns what the robot senses into target angles for its joints, 50 times per second.</td></tr>
<tr><td><b>Pretrained model</b></td><td>A published whole-body walking model for the G1 that we use as it is, without changing its weights.</td></tr>
<tr><td><b>From scratch</b></td><td>A policy trained from zero in our own stair task.</td></tr>
<tr><td><b>Seed</b></td><td>The random starting point of a training run. One recipe is trained with several seeds, because two seeds can end differently.</td></tr>
<tr><td><b>Strict check</b></td><td>A fixed test after training: reached the top, never fell, facing forward, upright, no hard knock of shin, knee or arm.</td></tr>
<tr><td><b>17.9 cm</b></td><td>The step height of the stair in our hall.</td></tr>
<tr><td><b>Client and server</b></td><td>For speech and faces: a small program at the robot (client) and a computer with a graphics card that runs the models (server).</td></tr></table>
<p>The pages are built by <a href="https://github.com/wookkim1031/g1-stair-training/blob/main/make_report.py">make_report.py</a> in the repository.</p>""")
import loop_page; loop_page.build(page)
import depth_page; depth_page.build(page)
import day_page; day_page.build(page)
import summary_page; summary_page.build(page)
import fulllog_page; fulllog_page.build(page)
page("index.html", "overview", "".join(_ov))
