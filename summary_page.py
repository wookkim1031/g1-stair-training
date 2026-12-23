"""Short summary page: what was done, the results, the simulation and the software. Only facts that are on the other pages."""
from day_page import CSS, box, arrow, svg

EXTRA = """<style>.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:10px;margin:1.2em 0} .tiles div{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;font-size:.9rem;color:var(--mut)} .tiles b{display:block;font-size:1.55rem;line-height:1.25;color:var(--fg)} .tiles i{font-style:normal;font-weight:600;color:var(--fg);display:block} .dy td:first-child{font-weight:600} .dy .wide table{min-width:0}</style>"""

SYSTEM = svg(820, 262, "What was built, from senses to movement",
    box(10, 30, 180, 60, "Depth camera", ["in the head"]) + box(10, 110, 180, 60, "LiDAR", ["in the head"]) + box(10, 190, 180, 60, "Microphone", ["voice"])
    + box(310, 30, 210, 60, "Walking policy", ["with a memory, V0 to V8"], True) + box(310, 110, 210, 60, "Navigation", ["map, position, path"]) + box(310, 190, 210, 60, "Speech", ["listens, answers in German"])
    + box(640, 30, 170, 60, "Steps and stairs", ["simulation"]) + box(640, 110, 170, 60, "Walk to a goal", ["still being built"]) + box(640, 190, 170, 60, "Talk and wave", ["real robot"])
    + "".join(arrow(f"M190,{y} H306") + arrow(f"M520,{y} H636") for y in (60, 140, 220)),
    "Three parts, from the sense on the left to what the robot does on the right. Blue: the main topic.")

LEARN = svg(820, 130, "How the walking policy learns",
    box(10, 25, 170, 80, "1. Motions", ["recorded G1 walks", "on steps and stairs"]) + box(220, 25, 170, 80, "2. Teacher", ["sees a perfect map", "and the planned walk"])
    + box(430, 25, 170, 80, "3. Camera walker", ["sees only its", "depth camera"], True) + box(640, 25, 170, 80, "4. Memory", ["keeps what left", "the picture"], True)
    + arrow("M180,65 H216") + arrow("M390,65 H426") + arrow("M600,65 H636"),
    "The teacher only works in simulation, because it needs a perfect map. The camera walker (blue) learns from it and needs only what the real robot has.")


def video(src, poster, cap):
    return f'<figure><video controls muted playsinline preload="none" poster="img/{poster}" src="img/{src}"></video><figcaption>{cap}</figcaption></figure>'


def table(head, rows):
    return ('<div class="wide"><table><tr>' + "".join(f"<th>{h}</th>" for h in head) + "</tr>"
            + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows) + "</table></div>")


SETUP = "https://wookkim1031.github.io/g1-setup/"
RESULTS = [
    ("Stairs without a camera", "A policy trained from zero, with a perfect height map, passes the strict check on 17.9 cm stairs: 96 to 99 % going up, 66 to 85 % going down.", "It hops, and it fails on models of two real stairs.", '<a href="log.html">Log</a>'),
    ("Steps with the depth camera", "V1-smooth crosses 12 of 13 test steps without a memory.", "On the real robot it often kept stepping after a stop.", '<a href="depth.html">V0 to V7</a>'),
    ("Stairs with the depth camera", "V8 finished 638 of 775 new stair walks after a long training (round 6,000, the chosen version). After the short training it was 517.", "Going up very deep steps (92 of 158), and the feet touch the steps. With penalties for this, walks up with a touch fell from 89 to 49 %, but going down is not solved.", '<a href="v8.html">V8</a>'),
    ("Memory", "The first V7 passed 93 of 104 walks with its memory and 73 with the memory erased.", "Three later trainings do not confirm it so far: 95 against 87 of 120 in the dark.", '<a href="v8.html">Memory tests</a>'),
    ("Sitting down, standing up", "80 of 184 new motions after 7 minutes of training, 12 before.", "The score does not check that the robot sits on the chair.", '<a href="v8.html">Sitting</a>'),
    ("Speech", "Runs on the real robot and was shown to visitors. The server needs 1.5 to 2 s per answer.", "It only talks and waves. It cannot send the robot somewhere.", '<a href="speech.html">Speech</a>'),
    ("Model of the hall", "A 3D model built from a LiDAR scan and photos, for the simulator and for the browser.", "The robot in the browser is an animation.", f'<a href="{SETUP}hall-twin.html">Hall model</a>'),
]
STACK = [
    ("Robot", "Unitree G1 with 29 body joints, a depth camera and a LiDAR in the head"),
    ("Simulators", "mjlab with MuJoCo-Warp, Isaac Lab and Isaac Sim, MuJoCo as a second opinion"),
    ("Training of the camera walker", 'Super Visual Mimic (<a href="https://arxiv.org/abs/2612.23596">arXiv 2612.23596</a>), changed for the head camera; teacher trained with SuperMimic'),
    ("Training from zero", "PPO, a standard method of reinforcement learning (learning by reward)"),
    ("Motion data", '<a href="grail.html">GRAIL</a> from NVIDIA: 24,700 stair motions and 1,748 sitting motions for the G1'),
    ("Memory", 'A recurrent network with SRU cells (<a href="https://arxiv.org/abs/2506.05997">arXiv 2506.05997</a>)'),
    ("Navigation", f'ROS 2 Humble, DLIO for map and odometry, Nav2 for paths (<a href="{SETUP}navigation.html">setup page</a>)'),
    ("Speech", "Silero VAD, Whisper large-v3-turbo, Gemma 3 (12B) on Ollama, Nemotron Content Safety, Piper"),
    ("Faces", '<a href="face.html">InsightFace</a> on ONNX Runtime; tested on a sample picture only'),
    ("Hall model", "Blender, OpenCV, USD for Isaac Sim, three.js for the browser"),
    ("Packaging", "Docker, Python"),
]


def build(page):
    page("summary.html", "project in brief", CSS + EXTRA + f"""<div class="dy">
<p class="sub">Unitree G1 humanoid &middot; short summary &middot; results as of 23 December 2026</p>
<h1>The project in brief</h1>
<p>I teach a <b>Unitree G1</b> humanoid to walk over steps and stairs using the depth camera in its head. The main question: <b>does a memory help when the camera can no longer see the step?</b> Around this I built speech, navigation and a 3D model of the hall.</p>
<div class="tiles">
<div><b>638 of 775</b><i>new stair walks finished</i>V8 with the depth camera, round 6,000, simulation</div>
<div><b>93 against 73</b><i>of 104 walks: memory on, erased</i>First V7 training, simulation, not confirmed yet</div>
<div><b>1.5 to 2 s</b><i>for one spoken answer</i>Measured on the server; speech runs on the real robot</div></div>
{video("day/v8_stairs.mp4", "day/v8_stairs.jpg", "V8 on new stairs in simulation, after the short training. Green: the lesson. White: the robot. Small picture: what the depth camera sees.")}
<h2>What I built</h2>
{SYSTEM}
<h2>Results</h2>
{table(("Topic", "Result", "More"), [(a, f'{b}<br><span class="sub">Limit: {c}</span>', d) for a, b, c, d in RESULTS])}
<div class="box"><b>On the real robot</b>
<p>Two camera walkers were tried first. V0 stood for 1.5 minutes and wobbled when it stopped after a short walk. V1 looked fine in simulation, but its motors buzzed and it could not stand. On 23 December V7, V1-smooth and V8 followed. V7 with memory stopped more calmly than V1-smooth, the same walker without memory. That is a first sign from few stops. V8 could not stand still in front of a low step and went down in the safety rope: <a href="robot.html">the runs</a>. <b>No stair has been climbed on the real robot yet.</b></p></div>
<h2>The simulation</h2>
<p>The robot practises in a simulator first, because a fall there costs nothing. About 4,000 copies of the robot train at the same time on one graphics card.</p>
{LEARN}
<ul><li><b>Made harder on purpose:</b> pushes, late sensors and weaker or stronger motors, so that the policy does not depend on a perfect robot.</li>
<li><b>Tested on new stairs:</b> the 775 test walks were not used in training.</li>
<li><b>Memory test:</b> the camera goes black for a second. Then the same walk is repeated with the memory erased.</li></ul>
{video("depth/v7_black_camera.mp4", "depth/v7_black_camera.jpg", "Three example walks from the memory test. They were chosen because the versions differ.")}
{video("day/sitting.mp4", "day/sitting.jpg", "First sitting tests on two new chairs. This policy still sees the planned motion and has no camera.")}
<h2>The whole architecture of V8</h2>
<figure><div class="wide"><a href="img/day/v8_architecture.png"><img src="img/day/v8_architecture.png" style="min-width:760px" loading="lazy" alt="Architecture of V8: depth camera, body sensors and command go to a frozen walker and to a memory; a gate decides how much of the memory is added to the plan; the motor part moves 29 joints. Teacher, world model and the guessing tasks exist only in training."></a></div><figcaption>Blue: the walker. Orange: the memory. Follow the numbers: see, plan, remember, trust, move. V8 has run only in simulation so far. Tap the picture to open it in full size.</figcaption></figure>
<h2>The stack</h2>
{table(("Job", "What I used"), STACK)}
<p>AI agents helped with reading papers, writing code and checking results.</p>
<h2>What I learned</h2>
<ul><li><b>A good curve is not a good robot.</b> V1 looked healthy in training and buzzed on the real robot. A 10 times stronger penalty on fast action changes and a smaller range of sensor delays, tried together, removed the shaking in simulation.</li>
<li><b>Watch the videos, not only the score.</b> One early policy passed the check but hopped up the stairs.</li>
<li><b>Going down needs a memory most.</b> The place where the foot lands is out of the picture at that moment.</li></ul>
<h2>Next</h2>
<p>Teach the walker to stand still for a long time, then fix the foot touches going down and test the trained memory. After that the real robot again.</p>
<p>All details, including what failed: <a href="index.html">overview of all pages</a> and <a href="fulllog.html">full log</a>. How the tools are set up: <a href="{SETUP}">G1 setup notes</a>.</p>
</div>""")
