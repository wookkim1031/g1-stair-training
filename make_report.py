# Builds report/index.html: stair tests of 10-11 Dec 2026, charts as inline SVG.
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
            o.append(f'<rect x="{x+1:.1f}" y="{T+ph-bh:.1f}" width="{bw-2:.1f}" height="{max(bh,1):.1f}" class="s{j}" rx="2"/>')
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

html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>G1 stair training: tests of 10-11 December 2026</title>
<style>
:root{{--bg:#fff;--fg:#1c1e21;--mut:#5c6370;--line:#d9dce1;--a:#8a93a3;--b:#1f6feb;--card:#f6f7f9;--bad:#b42318;--ok:#18794e}}
@media(prefers-color-scheme:dark){{:root{{--bg:#14161a;--fg:#e6e8eb;--mut:#9aa3af;--line:#30343b;--a:#6b7482;--b:#58a6ff;--card:#1c1f25;--bad:#ff8a80;--ok:#5fd39a}}}}
body{{background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;max-width:860px;margin:0 auto;padding:28px 18px 60px}}
h1{{font-size:1.7rem;line-height:1.25;margin:.2em 0}} h2{{font-size:1.25rem;margin-top:2.2em;border-top:1px solid var(--line);padding-top:1.1em}} h3{{font-size:1.02rem;margin-top:1.5em}}
.sub{{color:var(--mut)}} table{{border-collapse:collapse;width:100%;margin:.8em 0;font-size:.93rem}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}} th{{color:var(--mut);font-weight:600}}
td.n,th.n{{text-align:right;font-variant-numeric:tabular-nums}}
.box{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:1em 0}}
figure{{margin:1.2em 0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 10px 6px}} figcaption{{color:var(--mut);font-size:.88rem;padding:4px 6px}}
svg{{width:100%;height:auto;display:block}} .grid{{stroke:var(--line);stroke-width:1}} .ax{{fill:var(--mut);font-size:11.5px}} .val{{fill:var(--fg);font-size:11px}}
.s0{{fill:var(--a)}} .s1{{fill:var(--b)}} .bad{{color:var(--bad);font-weight:600}} .ok{{color:var(--ok);font-weight:600}} code{{background:var(--card);padding:1px 5px;border-radius:4px;font-size:.9em}}
.flow{{display:flex;flex-wrap:wrap;gap:8px;align-items:stretch;margin:1em 0}} .flow div{{flex:1 1 150px;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:.9rem}} .flow b{{display:block;margin-bottom:3px}}
</style></head><body>
<p class="sub">Unitree G1 humanoid &middot; simulation only &middot; 10-11 December 2026</p>
<h1>Teaching the G1 to climb stairs: what two days of tests showed</h1>
<p><b>Result in one line:</b> nothing we trained climbs a 17.9 cm stair, and the number we had been reporting as "85 % success" did not measure climbing at all.</p>
<div class="box"><b>The four findings</b>
<ol><li>The old success rate counted robots that finished the motion clip while stepping on the spot in front of the stairs. Counted honestly, 0 to 4 % climb.</li>
<li>SONIC alone climbs steps of 3 cm in 56 % of runs, 10 cm in 4 %, and 17.9 cm never.</li>
<li>Small adapters inside the frozen SONIC model (eight training segments) never beat SONIC alone. Whenever the adapter changed SONIC's output, the robot learned to take shorter steps everywhere.</li>
<li>Training a new policy from scratch with a stock task did not learn stairs either, but that task only had steps up to 10 cm. A task with our step heights and a goal-reaching reward is now being tested.</li></ol></div>

<h2>The setup</h2>
<div class="flow">
<div><b>Robot and target</b>Unitree G1, 29 joints. Target: a stair with 17.9 cm risers and 30 cm treads; a second test at 22 cm.</div>
<div><b>Route A: SONIC + add-on</b>SONIC is a pretrained whole-body motion-tracking model. It stays frozen; a small trained add-on gets a height scan of the ground (121 values) and corrects the 29 joint targets.</div>
<div><b>Route B: from scratch</b>A new policy trained with PPO on generated stair terrain, with a height scan as input and a velocity command.</div>
</div>
<p>All tests ran in simulation (Isaac Lab for route A, mjlab / MuJoCo-Warp for route B). No robot hardware was moved.</p>

<h2>What we are trying: all approaches</h2>
<table><tr><th>#</th><th>Approach</th><th>How it works</th><th>Simulator</th><th>State on 11 December</th></tr>
<tr><td>1</td><td>SONIC alone</td><td>Pretrained whole-body motion tracker follows a stair-climbing motion clip. No view of the ground.</td><td>Isaac Lab</td><td><span class="bad">Fails</span> above 6 cm steps</td></tr>
<tr><td>2</td><td>Add-on outside SONIC</td><td>SONIC stays frozen. A small network sees a height scan and corrects the 29 joint targets.</td><td>Isaac Lab</td><td><span class="bad">Fails</span>: finishes clips, 0 to 4 % climb</td></tr>
<tr><td>3</td><td>Adapters inside SONIC (LoRA)</td><td>Small trainable layers inside the frozen SONIC network, trained on stair clips.</td><td>Isaac Lab</td><td><span class="bad">Fails</span>: eight segments, robot learns shorter steps</td></tr>
<tr><td>4</td><td>New policy, speed command</td><td>Trained from scratch with PPO. Input: body state, height scan, wanted speed. Reward: match the wanted speed.</td><td>mjlab</td><td>Stock task: no stair progress. With our step heights: running, kept as the comparison</td></tr>
<tr><td>5</td><td>New policy, goal reward</td><td>Same network and input, but the command points at a goal behind the stairs. Reward: getting closer to the goal and standing at it.</td><td>mjlab and Isaac Lab</td><td>Running since 11 December</td></tr>
<tr><td>6</td><td>Goal reward with two critics</td><td>As 5, with two value networks: one judges the goal rewards, one judges the walking-style rewards. Their advantages are normalised separately and added.</td><td>mjlab</td><td>Load-tested, queued</td></tr>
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
<tr><td>1</td><td>Short tests of approaches 4, 5 and 6 (3000 iterations, about 2 hours each)</td><td>Stair level clearly above 1 and still rising; share of robots that reach the goal rises</td><td>Running</td></tr>
<tr><td>2</td><td>Long run of the best variant</td><td>Stair level reaches 7 or more (17.9 cm)</td><td>Open</td></tr>
<tr><td>3</td><td>Honest evaluation on fixed stairs of 17.9 cm and 22 cm, up and down, several seeds, with videos</td><td>"Climbed" counted by where the robot ends, not by a finished clip</td><td>Open</td></tr>
<tr><td>4</td><td>Check the same policy in a second physics engine</td><td>Climb rate does not collapse</td><td>Open</td></tr>
<tr><td>5</td><td>Match the robot model. The Isaac Lab run uses the stock G1 model with hands (37 joints); our robot has 29 joints.</td><td>Trained on the 29-joint model</td><td>Open</td></tr>
<tr><td>6</td><td>Drive the policy from the navigation planner in the simulated hall</td><td>Robot follows planner commands across a stair</td><td>Open</td></tr>
<tr><td>7</td><td>Hardware, only after steps 1 to 6 pass: a low two-step stair, robot secured on a gantry, started by a person</td><td>-</td><td>Not planned yet</td></tr></table>
<p>If step 1 fails for all three variants, the next thing to try is approach 7 (camera input and terrain decoder), not a longer run of the same setup.</p>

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
<p>Runs on 11 December, 3000 iterations each:</p>
<table><tr><th>Run</th><th>Reward</th><th>Critics</th><th>Where</th><th>State at 10:40</th></tr>
<tr><td>A</td><td>speed (approach 4), scan noise &plusmn;2 cm</td><td>1</td><td>Kaggle</td><td>running</td></tr>
<tr><td>B</td><td>speed (approach 4), scan noise &plusmn;10 cm</td><td>1</td><td>Kaggle</td><td>running</td></tr>
<tr><td>C</td><td>speed, second seed</td><td>1</td><td>Colab</td><td>stopped early to free the GPU for run D; not evaluated</td></tr>
<tr><td>D</td><td>goal (approach 5)</td><td>1</td><td>Colab</td><td>running</td></tr>
<tr><td>E</td><td>goal (approach 5)</td><td>1</td><td>Kaggle</td><td>queued behind A and B</td></tr>
<tr><td>F</td><td>goal (approach 6)</td><td>2</td><td>Kaggle</td><td>queued behind A and B</td></tr>
<tr><td>G</td><td>goal, Isaac Lab version</td><td>1</td><td>local workstation</td><td>running</td></tr></table>
<p>No results yet for any of these. A run passes if the stair level rises clearly above 1 and is still rising at the end. Only then does a long run follow.</p>

<h2>What we got wrong</h2>
<ul><li>The reward paid for matching a speed in the robot's own frame, which a robot can earn without getting anywhere. It took a day of failed runs to change it.</li><li>We reported a success rate for days without checking where the robots ended up.</li>
<li>An 8-hour run was started on a stock task without reading its terrain settings first.</li>
<li>A run was left on a machine that stops when the laptop sleeps.</li></ul>
<h2>Limits of this report</h2>
<ul><li>Everything is simulation. Nothing here says how any of these policies behave on the real robot.</li>
<li>"Climbed" depends on a step counter with fixed thresholds; no videos were reviewed for the tables.</li>
<li>The explanation for the short-step behaviour is a reading of the reward terms, not an experiment.</li>
<li>Most checks use 48 clips and one to three seeds; differences of a few percent are within the seed spread.</li></ul>
</body></html>"""
open("report/index.html", "w").write(html)
print(len(html))
