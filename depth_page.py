"""Depth policy page: the walking policy that sees with the head depth camera, versions V0 to V3."""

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
]


def build(page):
    table = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in ROWS)
    page("depth.html", "depth camera policy", CSS + f"""<div class="dp">
<p class="sub">Unitree G1 humanoid &middot; simulation, two versions also on the real robot &middot; 16 to 19 December 2026</p>
<h1>Depth camera policy: versions V0 to V3</h1>
<p>This policy walks the G1 over steps and sees only with the depth camera in its head. The base network and the training method come from Super Visual Mimic (<a href="https://arxiv.org/abs/2612.23596">arXiv 2612.23596</a>), changed for our head camera.</p>
<ul><li><b>The version without memory is the best in simulation so far.</b> V1-smooth crosses 12 of 13 steps.</li>
<li><b>Every memory version got worse during training.</b> The walks are longest early on, then they get shorter. The cause is open.</li>
<li><b>Simulation does not decide which version is best.</b> V1 looked fine in training, and on the real robot its motors buzzed. V1-smooth has not been on the robot yet.</li></ul>
<h2>All versions</h2>
<div class="wide"><table><tr><th>Version</th><th>What is new</th><th>Starts from</th><th>Steps crossed, simulation</th><th>Walk length at the end of training (max. 500)</th><th>Real robot</th></tr>{table}</table></div>
<p class="sub">"Crossed" means the robot is over the step and on its feet at the end. All rows use the same 13 test clips. 13 is few: a difference of about 21 percentage points can stay hidden. V0 was trained twice with the same settings; the curve and the videos show one run, the step score and the later versions use the other. Walk lengths of V0, V1 and the rest are not strictly comparable, because the disturbances in training differ.</p>
<p>V1-smooth changed the penalty and the delay range at the same time, so it is not known which of the two removed the buzzing.</p>
<h2>Videos</h2>
<p>Each version gets the same two test clips. The small picture shows what the depth camera sees. Two clips are examples, not a score.</p>
{video("all_low_step", "Low step, walking. V0, V1, V1-smooth and V2-smooth cross it. V3-smooth falls. V3b stays up but does not cross.")}
{video("all_high_step", "High step, running. V1-smooth, V2-smooth and V3-smooth cross it. V0 and V1 stay up but do not cross. V3b falls.")}
<h2>Training curves</h2>
{fig("curves.png", "Steps the robot walks in the training simulator before it fails, average of 50 rounds. 3,000 rounds each.", False)}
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
<h3>How all versions are trained</h3>
{fig("training.svg", "The policy improves inside a learned world model and copies a teacher that sees the future motion.")}
<h2>Did the memory help?</h2>
<p>Not yet. With body sensors 40 ms late, V3-smooth crossed 24 of 52 steps with its memory, and <b>37 of 52 when the memory was wiped at every step</b> (13 clips, 4 noise settings each).</p>
<h2>Limits</h2>
<ul><li>Step scores, curves and videos are from simulation. Only V0 and V1 were on the real robot, and only for standing and a short walk.</li>
<li>One training run per version, so small differences can be luck.</li>
<li>On a smaller test with 4 step clips, every version tested fails when the body sensors are 60 ms late or more.</li></ul>
<h2>Next</h2>
<p>V1-smooth on the real robot: hanging, then standing, then flat walking. Real delay, motor response and camera error should be measured and put into the simulator.</p>
</div>""")
