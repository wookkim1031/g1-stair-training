"""Depth policy page: the walking policy that sees with the head depth camera, versions V0 to V7."""

CSS = """<style>.dp img{width:100%;background:#fff;border:1px solid var(--line);border-radius:6px} .dp .draw{max-width:720px} .dp video{width:100%;border-radius:6px} .dp .wide{overflow-x:auto} .dp .wide table{min-width:680px}</style>"""


def fig(name, text, draw=True):
    return (f'<figure{" class=draw" if draw else ""}><img src="img/depth/{name}" alt="{text}" loading="lazy">'
            f'<figcaption>{text}</figcaption></figure>')


def video(name, text):
    return (f'<figure><video controls preload="metadata" poster="img/depth/{name}.jpg" src="img/depth/{name}.mp4"></video>'
            f'<figcaption>{text}</figcaption></figure>')


ROWS = [
    ("V0", "Depth camera, no memory, motor delay up to 20 ms", "nothing", "8 of 13", "398", "Stood for 1.5 minutes, wobbled when stopping after a short walk"),
    ("V1", "Body sensors 0 to 100 ms late, stronger pushes, motor strength 0.75 to 1.25", "V0", "8 of 13", "378", "<b>Motors buzzed, could not stand</b>"),
    ("<b>V1-smooth</b>", "10 times stronger penalty on fast action changes, sensors 0 to 60 ms late", "V0", "<b>12 of 13</b>", "363", "Not tested"),
    ("V2-smooth", "A memory that must also guess the ground", "V0", "11 of 13", "217", "Not tested"),
    ("V3-smooth", "V2, and the memory must also guess friction, motor strength and delay", "V0", "11 of 13", "224", "Not tested"),
    ("V3b", "V3 with another start", "V1-smooth", "5 of 13", "245", "Not tested"),
    ("V3c", "V3b, guessing the ground counts five times less", "V1-smooth", "Not tested", "249", "Not tested"),
    ("V4", "The memory goes into the planner; trained on long recordings; also guesses the speed", "V1-smooth", "<b>0 of 13</b>", "29", "No"),
    ("V5", "Two memories (body and world), surprise, trust gate", "V1-smooth", "<b>0 of 13</b>", "13", "No"),
    ("V6", "V5 with touch and a judge (\"Whose mistake?\")", "&ndash;", "Never trained to walk, only tested as a memory", "&ndash;", "No"),
    ("<b>V7</b>", "The walker is frozen, the memory sits beside it with its own image network", "V1-smooth", "Other test, see <a href=\"#memory\">below</a>", "291; a second training was stopped at 244", "Not tested"),
    ("V7 steadier", "V7 with a limit on how far the memory may push, and gentler learning", "V1-smooth", "In training", "&ndash;", "No"),
]


def build(page):
    table = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in ROWS)
    page("depth.html", "depth camera policy", CSS + f"""<div class="dp">
<p class="sub">Unitree G1 humanoid &middot; simulation, two versions also on the real robot &middot; 16 to 20 December 2026</p>
<h1>Depth camera policy: versions V0 to V7</h1>
<p>This policy walks the G1 over steps and sees only with the depth camera in its head. The base network and the training method come from Super Visual Mimic (<a href="https://arxiv.org/abs/2612.23596">arXiv 2612.23596</a>), changed for our head camera.</p>
<ul><li><b>V7 is the first version where the memory helps.</b> In simulated walking tests it passed 93 of 104 walks. With its memory erased it passed 73, and V1-smooth, which has no memory, also 73.</li>
<li><b>It is not proven yet.</b> That is one training. A second V7 training with another random start got worse and was stopped.</li>
<li><b>A steadier V7 is in training</b>, with three different random starts.</li>
<li><b>The earlier memory versions V2 to V5 did not help.</b> V4 and V5 forgot how to walk during training.</li>
<li><b>Simulation does not decide which version is best.</b> V1 looked fine in training, and on the real robot its motors buzzed. V1-smooth has not been on the robot yet.</li></ul>
<h2>All versions</h2>
<div class="wide"><table><tr><th>Version</th><th>What is new</th><th>Starts from</th><th>Steps crossed, simulation</th><th>Walk length at the end of training (max. 500)</th><th>Real robot</th></tr>{table}</table></div>
<p class="sub">"Crossed" means the robot is over the step and on its feet at the end. All rows use the same 13 test clips. 13 is few: a difference of about 21 percentage points can stay hidden. V0 was trained twice with the same settings; the curve and the videos show one run, the step score and the later versions use the other. Walk lengths of V0, V1 and the rest are not strictly comparable, because the disturbances in training differ.</p>
<p>V1-smooth changed the penalty and the delay range at the same time, so it is not known which of the two removed the buzzing.</p>
<h2 id="memory">Does the memory help?</h2>
<p>This test uses walking commands only, no running. The robot walks over a 35 cm step or over uneven tiles up to 9 cm high. In half of the walks the camera goes black for one second.</p>
{fig("v7_memory.png", "Walks passed. Every version walks the same 52 walks with the normal and with the black camera: 14 different motions, each on several variants of the ground.", False)}
<ul><li><b>The memory helps most when the robot cannot see the step:</b> 12 of 12 walks with the memory, 5 of 12 with the memory erased.</li>
<li>In the same walk compared one to one, 27 walks pass only with the memory and 7 pass only without it.</li>
<li><b>Limits:</b> one training, 14 motions, simulation only.</li></ul>
{video("v7_black_camera", "Three example walks from this test, chosen because the versions differ. In walk 1 V1-smooth also passes, and in walk 3 V7 passes even with its memory erased.")}
<h3>The second training failed</h3>
{fig("v7_curves.png", "The same V7 trained twice. Only the random start differs.", False)}
<p>In the second training the robot walked shorter and shorter, and it was stopped at round 1,037. At round 1,000 the robot walked worse than V1-smooth, and the memory pushed about twice as hard on the plan as in the finished good training. The steadier V7 therefore limits this push and learns in smaller steps. Two of its three trainings use walking motions only, the third uses all motions.</p>
<h2>Videos of V0 to V5</h2>
<p>Each version gets the same two test clips. The small picture shows what the depth camera sees. Two clips are examples, not a score.</p>
{video("all_low_step", "Low step, walking. V0, V1, V1-smooth and V2-smooth cross it. V3-smooth falls. V3b stays up but does not cross. V4 and V5 fall at the start.")}
{video("all_high_step", "High step, running. V1-smooth, V2-smooth and V3-smooth cross it. V0 and V1 stay up but do not cross. V3b falls. V4 and V5 fall at the start.")}
<h2>Training curves</h2>
{fig("curves.png", "Steps the robot walks in the training simulator before it fails, average of 50 rounds. 3,000 rounds each. Grey: V1-smooth, to compare.", False)}
<p><b>"Finished without an error" says nothing.</b> V4 and V5 ended normally although they had forgotten how to walk. Only the walk length showed it.</p>
<p><b>The curve does not show vibration.</b> V1 looks healthy here. In a second simulator its leg targets jumped 19.7 units while standing, against 2.6 for V0 and 1.2 to 1.4 for V1-smooth. That check now comes before every real run.</p>
<h2>Architecture</h2>
<h3>V0, V1, V1-smooth: no memory</h3>
{fig("v0_v1_v1smooth.svg", "The three versions have the same network. Only the training differs.")}
<p>The robot reacts to the current depth picture and the last 0.2 s of its body sensors. It forgets everything else, for example a step that has left the picture.</p>
<h3>V2: a memory, added at the end</h3>
{fig("v2.svg", "Green: new. Dashed: used only during training.")}
<p>The memory carries 128 numbers from step to step. So that it remembers the ground, it must guess 289 ground heights around the robot during training. Its output is added to the finished plan, so the planner itself cannot use it.</p>
<h3>V3, V3b, V3c: the memory also learns the robot</h3>
{fig("v3.svg", "Same wiring as V2. The memory must also guess friction, centre of mass, motor strength and delay.")}
<h3>V4: the memory goes into the planner</h3>
{fig("v4.svg", "The planner reads the memory together with the picture, the sensors and the command.")}
<p>The memory is also trained on recordings of 160 steps (3.2 s), its state is stored with the recordings, and it guesses the robot's speed.</p>
<h3>V4 fix: the memory learns facts only</h3>
{fig("v4_fix.svg", "Same network. The planner may read the memory but no longer change it.")}
<h3>V5: body memory, world memory and surprise</h3>
{fig("v5.svg", "Two memories with separate jobs, and a gate between the world memory and the planner.")}
<ul><li><b>Surprise:</b> the measured body sensors minus what the robot expected from its last reading, its action and its memories.</li>
<li><b>Body memory:</b> how the body behaves: speed, friction, motor strength, delay. It gets no picture. It also reads the command, which the drawing leaves out.</li>
<li><b>World memory:</b> the ground. It reads the picture, the command, the sensors, the surprise and the guessed speed. The cell type is SRU (<a href="https://arxiv.org/abs/2506.05997">arXiv 2506.05997</a>).</li>
<li><b>Trust gate:</b> sets how much of the world memory reaches the planner.</li></ul>
<h3>V6 "Whose mistake?": touch and a judge</h3>
{fig("v6.svg", "When a foot stands, the felt ground height is compared with the remembered one.")}
<p>The judge splits the difference into body (wrong joint or tilt reading), eye (wrong remembered map) and world (the ground changed), and sends each part to the right memory.</p>
<h3>V7: the memory beside a frozen walker</h3>
{fig("v7.svg", "Grey: V1-smooth, frozen. Green: new, learns.")}
<p>The walker itself cannot forget how to walk, because it does not change. A memory that pushes too hard can still disturb it, as in the second training. The memory has its own copy of the image network and adds its output to the plan through a gate. When the memory is silent, V7 is exactly V1-smooth. About 1.1 of 18.5 million numbers learn.</p>
<h3>How all versions are trained</h3>
{fig("training.svg", "The policy improves inside a learned world model and copies a teacher that sees the future motion.")}
<h2>Did the memory help in V3?</h2>
<p>No. With body sensors 40 ms late, V3-smooth crossed 24 of 52 steps with its memory, and <b>37 of 52 when the memory was wiped at every step</b> (13 clips, 4 noise settings each).</p>
<h2>Why did V4 collapse?</h2>
{fig("why_v4.png", "The first 150 rounds. Each test changes one part of V4.", False)}
<ul><li>V3b walks 350 steps on average in rounds 126 to 150, V4 269. Without the long recordings it is 298, without the stored memory state 264.</li>
<li><b>Where the memory enters makes the difference.</b> With the memory added at the end of the plan, as in V3, V4 walks 358 steps. Going into the planner, it drops.</li>
<li>With the memory going into the planner, learning is about twice as rough (right chart).</li>
<li><b>First idea, now weaker:</b> the planner pushes its own wishes back into the memory, and the memory loses the facts it should hold. The V4 fix blocks that, but early in its training it walks like the old V4 (251 against 247 steps in rounds 101 to 125). It was stopped after about 275 rounds. Two trainings with the memory added at the end also got worse and were stopped.</li>
<li><b>V7 is the answer to this:</b> the walker is frozen, so training the memory cannot change it.</li>
<li>150 healthy rounds are not the end. V3b also adds its memory at the end, and it slowly dropped later.</li></ul>
<h2>"Whose mistake?" did not pass its test</h2>
<p>The camera was covered and the network had to predict the height of the next landing. Two trainings, 31 motion clips not used in training. The rule was saved before the results were opened: touch must give at least 30 % fewer wrong landings than V5.</p>
<div class="wide"><table><tr><th>Method</th><th>Next landing wrong by more than 2 cm</th></tr>
<tr><td>V5 memory with touch</td><td>45.5 %</td></tr><tr><td>V5 memory, no touch</td><td>46.4 %</td></tr>
<tr><td>V5 map moved to the height of the standing foot</td><td>47.5 %</td></tr><tr><td>No map: same height as the last foot</td><td>55.1 %</td></tr></table></div>
<ul><li><b>Touch gave 1.8 % fewer wrong landings</b> (95 % interval &minus;2.9 to +5.8 %). That is not enough.</li>
<li><b>The judge named the right cause in about 40 % of cases.</b> Guessing gives 33 %, the goal was 80 %.</li>
<li><b>The weak spot is height changes:</b> about 69 % of landings on a new level were wrong even without any added fault (one training).</li></ul>
<p>Related work that this builds on: shifting a height map to the standing foot (<a href="https://arxiv.org/abs/2309.07993">arXiv 2309.07993</a>) and a recurrent memory that corrects the terrain at contact (<a href="https://arxiv.org/abs/2201.08117">arXiv 2201.08117</a>).</p>
<h2>Limits</h2>
<ul><li>Step scores, curves and videos are from simulation. Only V0 and V1 were on the real robot, and only for standing and a short walk.</li>
<li>One training run per version and per cause test, except V0 and V7 with two. Small differences can be luck.</li>
<li>On a smaller test with 4 step clips, every version tested fails when the body sensors are 60 ms late or more.</li></ul>
<h2>Next</h2>
<p><b>Update, 20 December, evening:</b> the first tests of the three trainings and the new version V8 are on the page <a href="v8.html">V8 on stairs, memory</a>.</p>
<p>First the three trainings of the steadier V7: does the memory help in all of them? Then V1-smooth and V7 on the real robot: hanging, then standing, then flat walking, then the same step with the camera covered for a moment. The robot should only walk, so run commands stay switched off. Real delay, motor response and camera error should be measured and put into the simulator.</p>
</div>""")
