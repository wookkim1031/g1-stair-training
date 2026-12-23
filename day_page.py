"""Day report of 20 December 2026: V8 on stairs, the memory, sitting, and what the two agent teams found."""

CSS = """<style>.dy img{width:100%;background:#fff;border-radius:6px} .dy video{width:100%;border-radius:6px} .dy .wide{overflow-x:auto} .dy .wide table{min-width:600px} .dy .dia{overflow-x:auto} .dy .dia svg{min-width:640px}
.dy details{border:1px solid var(--line);border-radius:8px;padding:8px 16px;margin:1em 0;background:var(--card)} .dy summary{cursor:pointer;font-weight:600}
.dy .b{fill:var(--bg);stroke:var(--mut);stroke-width:1.3} .dy .m{fill:var(--a);stroke:var(--a)} .dy .h{fill:var(--fg);font-size:14px;font-weight:600} .dy .t{fill:var(--mut);font-size:12.5px} .dy .w{fill:#fff} .dy .l{stroke:var(--mut);stroke-width:1.6;fill:none}</style>"""


def box(x, y, w, h, head, lines=(), main=False):
    n = len(lines) + 1; yy = y + h / 2 - 17 * (n - 1) / 2 + 5
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="b{" m" if main else ""}"/><text x="{x+w/2}" y="{yy}" class="h{" w" if main else ""}" text-anchor="middle">{head}</text>']
    for i, t in enumerate(lines, 1):
        o.append(f'<text x="{x+w/2}" y="{yy+17*i}" class="t{" w" if main else ""}" text-anchor="middle">{t}</text>')
    return "".join(o)


def arrow(d, text="", x=0, y=0):
    return f'<path d="{d}" class="l" marker-end="url(#dm)"/>' + (f'<text x="{x}" y="{y}" class="t" text-anchor="middle">{text}</text>' if text else "")


def svg(w, h, title, body, cap):
    return (f'<figure><div class="dia"><svg viewBox="0 0 {w} {h}" role="img" aria-label="{title}"><title>{title}</title><defs><marker id="dm" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>{body}</svg></div><figcaption>{cap}</figcaption></figure>')


def pic(name, alt, cap):
    return f'<figure><img src="img/day/{name}.png" alt="{alt}" loading="lazy"><figcaption>{cap}</figcaption></figure>'


def video(name, cap):
    return f'<figure><video controls muted playsinline preload="metadata" poster="img/day/{name}.jpg" src="img/day/{name}.mp4"></video><figcaption>{cap}</figcaption></figure>'


PARTS = svg(820, 300, "How teacher, walker, memory and robot fit together",
    box(10, 20, 150, 70, "Human motions", ["GRAIL data set"]) + box(220, 10, 180, 90, "Teacher", ["sees a perfect stair", "map and the plan"])
    + box(460, 10, 170, 90, "V8 camera walker", ["sees only the", "depth camera"]) + box(460, 180, 170, 90, "V8 memory", ["keeps what left", "the picture"], True)
    + box(690, 190, 120, 70, "Real robot", ["the judge"]) + box(220, 180, 180, 90, "Sitting teacher", ["continues from the", "stair teacher"])
    + arrow("M160,55 H216") + arrow("M400,55 H456", "lessons", 428, 46) + arrow("M545,100 V176", "then frozen", 586, 143) + arrow("M630,225 H686") + arrow("M310,100 V176", "start weights", 355, 143),
    "The teacher cannot run on the robot, because it needs a perfect map. V8 learns the same walks with only the camera. The memory (blue) is the main research question.")

EXAM = svg(820, 190, "The memory exam",
    box(10, 40, 120, 60, "Camera") + box(170, 40, 120, 60, "Memory", main=True) + box(330, 40, 140, 60, "Map", ["drawn by memory"]) + box(510, 40, 130, 60, "Teacher", ["walks on it"])
    + box(690, 5, 120, 60, "Arrives", ["memory is good"]) + box(690, 95, 120, 60, "Fails", ["map too wrong"])
    + arrow("M130,70 H166") + arrow("M290,70 H326") + arrow("M470,70 H506") + arrow("M640,60 L686,38") + arrow("M640,80 L686,120"),
    "A planned test. The teacher walks well when the map is right, so its success is a grade for the memory alone.")

TEAMS = svg(820, 110, "How the agent teams worked",
    box(10, 20, 170, 70, "Planner", ["splits the questions"]) + box(220, 20, 170, 70, "Workers", ["attack and build"]) + box(430, 20, 170, 70, "Checkers", ["run every proof again"]) + box(640, 20, 170, 70, "Decision", ["what to change first"])
    + arrow("M180,55 H216") + arrow("M390,55 H426") + arrow("M600,55 H636"),
    "Both teams are AI agents. The checkers corrected several claims that were too strong. This page uses the corrected numbers.")


def build(page):
    page("v8.html", "V8 on stairs and the memory", CSS + f"""<div class="dy">
<p class="sub">Unitree G1 humanoid &middot; simulation only &middot; 20 December 2026, updates of 21 and 23 December</p>
<h1>V8 on stairs, the memory, and first sitting tests</h1>
<p>V8 is a new version of the <a href="depth.html">walking policy that sees with the head depth camera</a>. It learns stairs from a teacher. <b>Everything here is simulation.</b> The real robot is the judge, so no version is called "best".</p>
<div class="box"><b>In one minute</b>
<ol><li><b>V8 can walk stairs with the camera.</b> After a short training it finished 517 of 775 new stair walks. <b>After the long training: 629 to 680</b>, see <a href="#long">the update of 21 December</a>.</li>
<li><b>New on 23 December:</b> with penalties for touching the steps, walks up with a touch fell from 89 % to 49 %. Going down is not solved. See <a href="#feet">the update of 23 December</a>.</li>
<li><b>V8 is often not stuck, but late.</b> Most missed walks up are on very deep steps, where the test ends while the robot is still climbing.</li>
<li><b>The memory is needed most for going down.</b> There the landing place is never in the picture when the foot lands. The robot must remember about 2 seconds.</li>
<li><b>The memory has not proven a benefit in three new trainings.</b> In the dark: 95 of 120 walks with it, 87 of 120 with it erased. That is too close to decide.</li>
<li><b>A fault in the memory training was found.</b> Half of the practice starts with an empty memory. The fix is built in for the next training. Its effect on walking is not known yet.</li>
<li><b>Sitting works a little after 7 minutes of training:</b> 80 of 184 new motions, against 12 before.</li></ol></div>
{video("v8_stairs", "V8 on new stairs after the short training. Green: the lesson. White: the robot. Small picture: what the depth camera sees.")}
<h2 id="feet">Update of 23 December: keeping the feet off the steps</h2>
<p>V8 touches the steps with its feet, and so does its teacher. So V8 was trained further from round 6,000 with two penalties: one when a leg <b>hits</b> a step, one when a foot stands too far over the <b>edge</b>. First five short tests, then the chosen mix for 3,000 more rounds.</p>
<div class="wide"><table><tr><th>Version</th><th class="n">Finished, of 775</th><th class="n">Falls or lost</th><th class="n">Touches a step, up</th><th class="n">Touches a step, down</th><th class="n">Foot far over the edge, down</th></tr>
<tr><td>Round 6,000, before</td><td class="n">637</td><td class="n">8</td><td class="n">89 %</td><td class="n">49 %</td><td class="n">not measured</td></tr>
<tr><td colspan="6"><i>Short tests, 200 more rounds</i></td></tr>
<tr><td>No penalty (control)</td><td class="n">635</td><td class="n">12</td><td class="n">89 %</td><td class="n">47 %</td><td class="n">4 %</td></tr>
<tr><td>Hit penalty</td><td class="n">617</td><td class="n">23</td><td class="n">70 %</td><td class="n">12 %</td><td class="n">8 %</td></tr>
<tr><td>Hit penalty, 3 times stronger</td><td class="n">560</td><td class="n">30</td><td class="n">64 %</td><td class="n">17 %</td><td class="n">15 %</td></tr>
<tr><td>Hit + edge penalty</td><td class="n">692</td><td class="n">18</td><td class="n">89 %</td><td class="n">25 %</td><td class="n">6 %</td></tr>
<tr><td>Hit + edge, legs copy the teacher less</td><td class="n">530</td><td class="n">10</td><td class="n">71 %</td><td class="n">40 %</td><td class="n">2 %</td></tr>
<tr><td colspan="6"><i>Long training with hit + edge penalty</i></td></tr>
<tr><td>1,000 more rounds</td><td class="n">697</td><td class="n">11</td><td class="n">59 %</td><td class="n">38 %</td><td class="n">3 %</td></tr>
<tr><td>2,000 more rounds</td><td class="n">619</td><td class="n">17</td><td class="n">64 %</td><td class="n">25 %</td><td class="n">4 %</td></tr>
<tr><td>3,000 more rounds</td><td class="n">623</td><td class="n">6</td><td class="n">49 %</td><td class="n">55 %</td><td class="n">1 %</td></tr></table></div>
<ul><li><b>Going up got cleaner:</b> walks with a touch fell from 89 % to 49 %.</li>
<li><b>Going down is not solved.</b> Touches fell to 25 % and then came back to 55 %.</li>
<li><b>A hit penalty alone moves the problem.</b> The robot touches less, but stands further over the edge.</li>
<li><b>More rounds did not mean more finished walks:</b> 697, then 619 and 623. This is one training, so the difference can be luck.</li>
<li><b>In the five example walks the old version still finishes more:</b> 4, against 2 and 2.</li></ul>
{video("v8_edge", "The same five walks. From left: the teacher, round 6,000, then 1,000 and 3,000 more rounds with both penalties. Green: the lesson.")}
<details><summary>Technical details: touches and edges</summary>
<ul><li><b>Touches a step:</b> share of walks (321 up, 454 down) in which shin, ankle, heel or toe comes within 3 mm of the front or edge of a step, or goes into it. Measured with the real shape of the leg. The teacher does it in 96 % of the walks up.</li>
<li><b>Foot far over the edge:</b> share of the standing time on a step with more than a third of the sole in the air.</li>
<li><b>Going up</b>, the foot stands far over the edge 3 to 5 % of the time in the long training.</li>
<li>Round 6,000 was tested again here, so its numbers differ a little from the table of 21 December (637 against 638 finished).</li>
<li>Penalty weights: hit 1, edge 3.</li></ul></details>
<h3>The memory of V8 is now trained</h3>
<p>The memory guesses the height of the ground around the robot. Three trainings of 3,000 rounds are done:</p>
<div class="wide"><table><tr><th>Walker below the memory</th><th class="n">Random start</th><th class="n">Error of the ground guess</th></tr>
<tr><td>Round 3,000</td><td class="n">1</td><td class="n">7.6 cm</td></tr>
<tr><td>Round 3,000</td><td class="n">2</td><td class="n">about 8.4 cm</td></tr>
<tr><td>Round 5,000</td><td class="n">1</td><td class="n">8.5 cm</td></tr></table></div>
<p>After 30 rounds it was 17.5 cm, and guessing "flat ground" gives 26.1 cm. <b>This shows that the memory learns the ground. It does not show yet that the robot walks better with it.</b> That test, memory on against memory erased, is still open. Two more memories are training on the new walkers with both penalties.</p>
<h3>A second stair teacher</h3>
<p>The first teacher learned from 240 motions. The second one learned from 9,561 motions on 2,827 staircases, without sideways or backwards walking, in 12.5 hours on one GPU.</p>
<div class="wide"><table><tr><th>Unseen walks</th><th class="n">First teacher</th><th class="n">Second teacher</th></tr>
<tr><td>New stairs (1,190 walks)</td><td class="n">1,188</td><td class="n">1,190</td></tr>
<tr><td>Older test (165 walks, half of them up, turn and down)</td><td class="n">163</td><td class="n">160</td></tr></table></div>
<p>Both nearly solve clean stairs, so 40 times more motions brought little. On the older test the second teacher is a bit worse, probably because its lessons contain only 3 walks that go up, turn and come down. Both teachers need a perfect map and the planned motion, so they cannot run on the robot.</p>
<h2 id="long">Update of 21 December: the long training</h2>
<p>V8 was trained for 6,000 rounds. Four versions walked the same 775 new stair walks.</p>
<div class="wide"><table><tr><th>Round</th><th class="n">Finished</th><th class="n">Falls</th><th class="n">Down (454)</th><th class="n">Up, normal steps (163)</th><th class="n">Up, deep steps (158)</th><th class="n">Body pose, error</th></tr>
<tr><td>3,000</td><td class="n">629</td><td class="n">10</td><td class="n">380</td><td class="n">154</td><td class="n">95</td><td class="n">9.3 cm</td></tr>
<tr><td>4,000</td><td class="n">680</td><td class="n">14</td><td class="n">418</td><td class="n">148</td><td class="n">114</td><td class="n">9.1 cm</td></tr>
<tr><td>5,000</td><td class="n">667</td><td class="n">9</td><td class="n">411</td><td class="n">155</td><td class="n">101</td><td class="n">9.0 cm</td></tr>
<tr><td><b>6,000, chosen</b></td><td class="n">638</td><td class="n">11</td><td class="n">391</td><td class="n">155</td><td class="n">92</td><td class="n">8.6 cm</td></tr></table></div>
<ul><li><b>Round 6,000 was chosen from the videos</b>, not from the score. Its body stays closest to the teacher.</li>
<li><b>The feet touch the step edges.</b> Going up, the toes of round 6,000 touch or nearly touch an edge (within 3 mm) in 88 % of the walks. The teacher does it in 96 %, so V8 has probably learned it from the teacher.</li>
<li>Normal and deep steps are split a little differently here than in the short test below, so compare only the totals.</li>
<li>One training. A second one with another random start finished 534 walks at round 3,000, against 629.</li></ul>
{video("v8_long", "Five example walks. Left: the teacher. Middle: round 5,000. Right: round 6,000. Four go up, one goes down.")}
<h2>How the parts fit together</h2>
{PARTS}
<h2>The whole architecture of V8</h2>
<figure><div class="wide"><a href="img/day/v8_architecture.png"><img src="img/day/v8_architecture.png" style="min-width:760px" loading="lazy" alt="Architecture of V8: depth camera, body sensors and command go to a frozen walker and to a memory; a gate decides how much of the memory is added to the plan; the motor part moves 29 joints. Teacher, world model and the guessing tasks exist only in training."></a></div><figcaption>Blue: the walker. Orange: the memory. Follow the numbers: see, plan, remember, trust, move. V8 has run only in simulation so far. Tap the picture to open it in full size.</figcaption></figure>
<h2>V8 on new stairs: the short training</h2>
{pic("v8_short_tests", "Finished walks: down 366 of 454, up normal steps 125 of 174, up deep steps 26 of 147", "Two short trainings of 200 rounds, tested on stairs that were not used in training.")}
<ul><li>Starting from the older step walker (V1-smooth) works much better than starting from zero: 517 against 21 of 775.</li>
<li>Normal steps up (125 of 174) are close to walking down (366 of 454). The weak group is steps deeper than 40 cm: 26 of 147.</li>
<li><b>Why deep steps fail:</b> the robot climbs at about 0.3 m/s, but the lesson moves faster. In a local test with 11 such walks, 1 robot was at the goal when the lesson ended, and 9 when they got 1.5 times the time.</li>
<li>On normal steps the robot more often drifts to the side or falls.</li></ul>
{pic("v8_training", "Training curve of V8, rising to about 400 of 500 steps at round 1,583", "The long training. The curve shows the state of 20 December.")}
<details><summary>Technical details: V8</summary>
<ul><li>4,096 robots in parallel. One round is 10 iterations. Training and network as on the <a href="depth.html">depth camera page</a>.</li>
<li><b>Lessons:</b> 1,053 stair clips on 871 staircases (about 75 % of the time) and 119 older step and walking clips, counted three times. They are recorded walks of a teacher trained on <a href="grail.html">GRAIL</a> motions.</li>
<li><b>Teacher:</b> passed 1,138 of 1,142 new walks in clean simulation, with a perfect map and the planned motion.</li>
<li><b>Test:</b> 775 clips, 321 up and 454 down. 108 clips are in it twice, so there are 667 different walks on 292 staircases.</li>
<li><b>Finished</b> means: within 0.5 m of the lesson's end, right height, upright.</li>
<li><b>The scoring rule was changed after a result was seen.</b> The first rule asked for 0.5 m of walking beyond the stair, but the lessons end on it. It gave 12 of 775. The lesson itself, played perfectly, passes that rule in only 169 of 775 walks.</li>
<li><b>Steering:</b> slow forward, left and right do almost the same after the short training. The lessons contain very few real turns.</li>
<li><b>Not in the test:</b> late body sensors, motor delay, pushes and changed friction. Only camera noise and camera delay are included.</li></ul></details>
<h2>Why the robot needs a memory</h2>
{pic("why_memory", "Wrong map points: going down 38, 22, 13, 8 percent; going up 27, 11, 4, 1 percent", "Measured with geometry and a perfect memory. It shows what a memory could give, not what V8 has learned.")}
<div class="wide"><table><tr><th>When the foot lands on a step</th><th>Going up</th><th>Going down</th></tr>
<tr><td>Landing place visible</td><td>2 % of steps</td><td><b>0 % of steps</b></td></tr>
<tr><td>Last seen before landing (middle value)</td><td>0.22 s</td><td><b>1.10 s</b></td></tr>
<tr><td>Never seen</td><td>0 %</td><td>20 %</td></tr></table></div>
<ul><li><b>Going down is the natural test for the memory.</b> Going up, it matters mostly when the camera goes dark.</li>
<li>More than about 2 seconds adds little.</li>
<li><b>Sitting needs it too:</b> in 92 of 92 planned motions the seat left the picture before the hips arrived, about 1.2 s earlier.</li></ul>
<details><summary>Technical details: how this was measured</summary>
<ul><li>6,316 landings in the 775 test clips. The table shows the 1,575 steps up and 2,395 steps down.</li>
<li>Going up, the place is often hidden by the robot's own leg. Without the robot in the picture, it would be visible in 49 % of these steps.</li>
<li>The chart uses 97 walks and 65 map points around the robot. "Going down" leaves out the first 3 seconds, because many lessons start right at the edge.</li>
<li>88 % of the <i>first</i> steps down are never seen, because the clips start at the edge. No memory can help there.</li></ul></details>
<h2>The memory today: open</h2>
{pic("memory_dark_uneven", "Memory on against erased: 31 and 32, 34 and 29, 30 and 26 of 40", "Three trainings of the steadier V7 at round 1,000. V1-smooth has no memory.")}
<ul><li>With the camera dark, trainings B and C did better with memory. Training A did not.</li>
<li>All three passed more walks than V1-smooth here, <b>but also with the memory erased</b>. So this gain does not come from the stored memory alone.</li>
<li>The <a href="depth.html">first V7 training</a> had shown a clear benefit. These three, at an earlier point of training, do not confirm it yet. Their final tests are still to come.</li></ul>
<details><summary>Technical details: all memory tests</summary>
<p>Walks passed, memory on / memory erased:</p>
<div class="wide"><table><tr><th>Test</th><th>V1-smooth</th><th>A</th><th>B</th><th>C</th></tr>
<tr><td>Steps, camera on (of 12)</td><td>11</td><td>12 / 12</td><td>12 / 12</td><td>12 / 12</td></tr>
<tr><td>Steps, camera dark (of 12)</td><td>7</td><td>8 / 7</td><td>7 / 8</td><td>11 / 10</td></tr>
<tr><td>Uneven ground, camera on (of 40)</td><td>31</td><td>34 / 32</td><td>34 / 36</td><td>34 / 37</td></tr>
<tr><td>Uneven ground, camera dark (of 40)</td><td>24</td><td>31 / 32</td><td>34 / 29</td><td>30 / 26</td></tr></table></div>
<p>Larger exam, 122 runs per cell, walks passed in percent:</p>
<div class="wide"><table><tr><th>Situation</th><th>V1-smooth</th><th>A</th><th>B</th><th>C</th></tr>
<tr><td>Normal</td><td>68</td><td>71 / 65</td><td>66 / 75</td><td>73 / 72</td></tr>
<tr><td>With robot-like errors</td><td>48</td><td>40 / 45</td><td>42 / 38</td><td>45 / 50</td></tr>
<tr><td>Camera dark</td><td>50</td><td>48 / 48</td><td>49 / 57</td><td>66 / 55</td></tr></table></div>
<p>V8's own memory is trained since 21 December, see <a href="#feet">the update of 23 December</a>. Its walking test is still open.</p></details>
<h2>Sitting down and standing up</h2>
{pic("sitting", "80 passed, 80 stayed up but missed the place, 23 fell", "This policy still sees the planned motion and has no camera.")}
{video("sitting", "Two new chairs, both passed.")}
<ul><li>The data set has no standing-up motions, so sitting down is played backwards. A check says this is mostly possible: 12 to 16 of the 184 motions need a short push that the robot does not have.</li>
<li><b>The test has a gap:</b> it never checks the chair, so a squat in the air would also pass. A better score is written and will be used next to the old one.</li></ul>
<h2>What two agent teams found</h2>
{TEAMS}
<h3>Team 1: V8, memory, sitting and the real robot</h3>
<div class="wide"><table><tr><th>Topic</th><th>Finding</th><th>Checked</th></tr>
<tr><td><b>Memory training</b></td><td>Half of the practice starts with an empty memory, because robots without a memory are mixed in. The ground error is then about 24 % higher.</td><td>Proven</td></tr>
<tr><td><b>Going up</b></td><td>Mostly late, not stuck.</td><td>Proven on deep steps</td></tr>
<tr><td><b>Need for memory</b></td><td>Strong going down, small going up.</td><td>Proven</td></tr>
<tr><td><b>Memory test</b></td><td>On stairs down, the old test goes dark at the first moment. The memory then has nothing to remember. It should go dark later.</td><td>Partly</td></tr>
<tr><td><b>Commands</b></td><td>Slow forward, left and right do almost the same.</td><td>Proven</td></tr>
<tr><td><b>Real robot</b></td><td>If the setting that limits the memory is forgotten, the limit disappears without a warning. The program should refuse to start.</td><td>Proven</td></tr>
<tr><td><b>Sitting</b></td><td>The score never checks the chair.</td><td>Proven</td></tr>
<tr><td><b>New idea</b></td><td>A memory slot for "the chair behind you" that only ages when the robot moves. In a toy test the place error was 10.3 cm, against 14.9 cm without memory. No robot sits in this test.</td><td>Trained again: 10.4 against 14.8 cm</td></tr></table></div>
<p><b>Decision of team 1:</b> start the memory training only after the fix, so that practice starts from robots that have a memory. Empty starts fall from 50 % to 1 % in an offline test. Sitting goes on as planned, with a second score that also checks the chair. A second memory training should follow, because one training can only show that <i>this</i> memory helps.</p>
<h3>Team 2: what else the teacher can do</h3>
<ol><li><b>Make lessons.</b> Today no lesson going up starts from standing still. The real robot will often stand in front of the stairs.</li>
<li><b>Examine the memory.</b> The teacher walks on the map that the memory draws. We compare it with the memory erased and with the newest picture only.</li>
<li><b>Coach.</b> Later it could correct the camera walker live.</li></ol>
{EXAM}
{pic("teacher_correction", "Walks finished: 5 alone, 8 with another walk's correction, 9 without place, 16 with the right correction", "V8 has a small inner teacher that knows the planned motion. It exists only in training.")}
<p>In this small test a quarter of the inner teacher's correction was enough, but only when the place on the stairs was known. "How far have I come?" is something a memory could hold. That is an idea, not a result.</p>
<details><summary>Technical details: the teacher and the memory</summary>
<ul><li><b>The inner teacher's advice never reaches the memory.</b> In the memory stage the pull towards it is computed without the memory, so the gradient in all memory parts is 0. A two-line change fixes this. On one batch the loss fell from 0.0315 to 0.0174. It is not tested in a training.</li>
<li>The memory still learns from the walking reward and from guessing ground, robot properties and speed.</li>
<li><b>A negative result:</b> a first try to teach the correction to the memory with 56 walks failed. It learned them by heart and did not help on new walks.</li>
<li>The stair teacher never trained with pushes, delays or map errors. Its weights cannot be copied into V8, because the networks are built differently.</li>
<li><b>Pass rule for the memory exam, written before the run:</b> 100 new walks, 50 up and 50 down. The perfect map must reach at least 90. The memory's map must beat both the erased memory and the newest picture by at least 15 walks.</li></ul></details>
<h2>Limits</h2>
<ul><li>All results are from simulation. V7, V8 and sitting have not been on the real robot.</li>
<li>The tests of the two teams used small samples and a simple stand-in simulation.</li>
<li>One training run per variant. Small differences can be luck.</li></ul>
<h2>Next</h2>
<p>Fix the touches going down. Test the trained memories, on against erased, mainly on stairs going down. Then the real robot.</p>
</div>""")
