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

_CHK = json.load(open("loop/check.json"))

def _chk(prefix, key, fmt=None):
    """'a / b' over the seeds of one policy group (s1, s2) for score, sealed_mean or a part."""
    vals = []
    for s in (1, 2):
        r = _CHK.get(f"{prefix}_s{s}")
        if r is None: continue
        v = r[key] if key in ("score", "sealed_mean") else r["parts"][key]
        vals.append(fmt(v) if fmt else (f"{v:.1f}" if key == "score" else f"{v:.2f}" if key == "taps" else f"{100*v:.0f} %"))
    return " / ".join(vals) if vals else "&ndash;"

def _check_section():
    groups = [("NJALS", "Base policy (NJALS), as it is", "none"),
              ("FT_R0", "Base policy + 1,000 iterations, base recipe (control)", "fine-tune"),
              ("FT_R14", "Base policy + 1,000 iterations, round-14 recipe", "fine-tune"),
              ("FT2k", "Base policy + 2,000 iterations, round-14 recipe", "fine-tune"),
              ("FINAL", "Final recipe (round 16), new training", "from scratch, 4,000 iterations"),
              ("R14", "Round-14 recipe, new training", "from scratch, 4,000 iterations"),
              ("R14x6k", "Round-14 recipe, new training", "from scratch, 6,000 iterations")]
    t = ['<table><tr><th>Policy</th><th>Training</th><th>Score</th><th>Held-out mean</th><th>Clean</th><th>Stress</th><th>Slow</th><th>Touchdowns</th></tr>']
    for pre, nm, how in groups:
        b = "<b>" if pre in ("FT_R14", "FT2k") else ""; e = "</b>" if b else ""
        t.append(f'<tr><td>{b}{nm}{e}</td><td>{how}</td><td>{b}{_chk(pre, "score")}{e}</td><td>{_chk(pre, "sealed_mean")}</td><td>{_chk(pre, "clean")}</td>'
                 f'<td>{_chk(pre, "stress")}</td><td>{b}{_chk(pre, "slow")}{e}</td><td>{_chk(pre, "taps")}</td></tr>')
    t.append("</table>")
    return f'''<h2 id="check">Check after the loop</h2>
<p>15 December. The loop scored each change with one short fine-tune, mostly on one seed, and seed noise is as large as most gains. So the kept recipes were trained again on fresh seeds (1 / 2 in each cell) and run through the same visible tests and the 12 held-out cells.</p>
{"".join(t)}
<ul>
<li><b>The round-14 recipe is a real gain as a fine-tune.</b> Both seeds score clearly above the control, which gets the same 1,000 extra iterations with the base recipe. Almost all of it is the slow stair: the robot now takes the 17.9 cm stair at 0.3 m/s instead of standing in front of it. Held-out mean, clean stairs and stress stay at the base policy's level, and touchdowns drop a little.</li>
<li><b>The final recipe (round 16) does not hold up.</b> Trained from scratch it scores about the same as the base policy, but loses clean stairs and held-out cells; it gains only under stress and at slow speed. Its extra change, a blind strip in the map during training, probably makes the policy trust the map less.</li>
<li><b>From scratch, the round-14 recipe also loses clean stairs after 4,000 iterations.</b> These runs are still improving at the end (see the curves below), so part of the gap is training time. The loop never tested training from scratch, so it could not see this.</li>
<li>Jumping stays near zero in every row (both feet off the ground about 1 % of the time).</li>
</ul>
<h3>Which runs need more training time</h3>
<figure><img src="img/check_training_curves.png" style="width:100%" alt="Training curves of the retrained stair policies"><figcaption>Training curves, smoothed. Top: share of training episodes that end in a fall. Middle: share that reach the goal. Bottom: mean reward (each recipe has its own reward terms, so only the shape compares). Left: new trainings from scratch, 4,000 iterations and (purple) the round-14 recipe for 6,000; the grey band is the last 1,000 of 6,000. Right: fine-tunes of the base policy, +1,000 (green, grey control) and +2,000 iterations (purple). The jump of the base policy near 2,500 is where its training was resumed on another computer.</figcaption></figure>
<ul>
<li><b>Trainings from scratch are not finished at 4,000 iterations.</b> In the last 1,000 iterations falls still drop and goal reaching still rises for the base policy (falls &minus;0.10, goal +0.09 per 1,000 iterations), FINAL seed 2 and round-14 seed 2 (falls about &minus;0.04 to &minus;0.05, goal +0.04). Only round-14 seed 1 has flattened. These runs would gain from more iterations, so their weaker clean-stair results are partly a matter of training time.</li>
<li><b>The fine-tunes are nearly finished.</b> Falls and goal reaching are flat over the whole 1,000 iterations after the first 100. Their reward still rises, from the new reward terms (heading hold, pelvis pitch), not from more falls avoided.</li>
<li><b>In the second 1,000 fine-tune iterations</b> (purple, right) goal reaching stays flat at about 0.57 and falls drift down a little (about 0.27 &rarr; 0.23); the reward levels off near 46. So 2,000 is close to the end of what a longer fine-tune gives.</li>
<li><b>2,000 fine-tune iterations instead of 1,000</b> mainly lift the weaker seed: seed 1 goes from {_CHK["FT_R14_s1"]["score"]:.1f} to {_CHK["FT2k_s1"]["score"]:.1f} (held-out {100*_CHK["FT_R14_s1"]["sealed_mean"]:.0f} &rarr; {100*_CHK["FT2k_s1"]["sealed_mean"]:.0f} %, slow {100*_CHK["FT_R14_s1"]["parts"]["slow"]:.0f} &rarr; {100*_CHK["FT2k_s1"]["parts"]["slow"]:.0f} %), seed 2 from {_CHK["FT_R14_s2"]["score"]:.1f} to {_CHK["FT2k_s2"]["score"]:.1f}. Both seeds now end close together (about 78), so the longer fine-tune is more reliable, but it is not a big step.</li>
<li><b>6,000 iterations from scratch do not catch up with the fine-tune.</b> A fine-tune has 5,000 iterations in total, so the round-14 recipe was also trained from scratch for 6,000. Seed 1 improved ({_CHK["R14_s1"]["score"]:.1f} &rarr; {_CHK["R14x6k_s1"]["score"]:.1f}, held-out {100*_CHK["R14_s1"]["sealed_mean"]:.0f} &rarr; {100*_CHK["R14x6k_s1"]["sealed_mean"]:.0f} %), seed 2 got worse ({_CHK["R14_s2"]["score"]:.1f} &rarr; {_CHK["R14x6k_s2"]["score"]:.1f}, mostly the slow stair). Both stay below the fine-tune ({_chk("FT_R14", "score")}). Their training curves still improve a little (falls &minus;1 to &minus;3 points, goal reaching +3 to +4 points over the last 1,000 iterations), but the gain does not reliably reach the tests. Fine-tuning the base policy is the better route.</li>
</ul>
<p>New best stair policy: the base policy fine-tuned with the round-14 recipe, seed 2 (score {_CHK["FT_R14_s2"]["score"]:.1f}, held-out mean {100*_CHK["FT_R14_s2"]["sealed_mean"]:.0f} %, slow {100*_CHK["FT_R14_s2"]["parts"]["slow"]:.0f} %).</p>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJALS_vs_R14ft_slow_up.mp4"></video><figcaption>17.9 cm stair up at a constant 0.3 m/s command, one robot each. Left: the base policy stands in front of the stair for about 10 s before it climbs. Right: the round-14 fine-tune starts after about 5 s and is at the top after about 9 s.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/NJALS_vs_R14ft_slow_down.mp4"></video><figcaption>The same stair down at 0.3 m/s. Left: the base policy waits about 11 s and is only part of the way down when the 16 s clip ends. Right: the round-14 fine-tune is at the bottom after about 9 s.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_normal_up_down.mp4"></video><figcaption>The round-14 fine-tune at the normal goal speed (0.5 m/s): up (left) and down (right), 6 steps each, both done within about 6 s. Arms stay at the sides.</figcaption></figure>
<h3>Stand-still reward at the goal: first try</h3>
<p>The top-down videos show that the robot keeps stepping inside the goal circle after arriving. A new reward pays up to 2.0 per second while the robot is inside the goal circle and both the pelvis and the 12 leg joints are nearly still. First try: pelvis speed scale 0.1 m/s, leg joint speed scale 1 rad/s, 1,000 fine-tune iterations from the round-14 fine-tune.</p>
<table><tr><th>Policy</th><th>Score</th><th>Held-out</th><th>Clean</th><th>Stress</th><th>Slow</th><th>Taps</th></tr><tr><td>Round-14 fine-tune (start)</td><td>77.6</td><td>86 %</td><td>94 %</td><td>67 %</td><td>89 %</td><td>1.65</td></tr><tr><td>+ stand-still reward (0.1 m/s, 1 rad/s)</td><td>74.8</td><td>82 %</td><td>90 %</td><td>65 %</td><td>77 %</td><td>1.60</td></tr></table>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_still_topdown.mp4"></video><figcaption>Stand-still policy, top-down, 0.5 m/s, up (left) and down (right). It arrives after 5.7 s and 5.3 s, then still steps around inside the goal circle (distance to the centre between 0.18 and 0.45 m), like the policy it started from.</figcaption></figure>
<ul>
<li><b>Why it did not work:</b> the limits were too strict. Stepping in place earned almost nothing, so there was nothing to learn from: in training the reward averaged 0.003 per step, against 0.65 for being at the goal.</li>
<li><b>The lower score</b> is probably run-to-run noise, since the reward hardly ever fired.</li>
<li><b>Second try:</b> looser limits (0.3 m/s, 6 rad/s), so "almost still" is already paid and stiller is paid more. It runs inside a combined fine-tune together with the camera errors and the weak edge penalty; the reward now fires about 30 times as often.</li>
</ul>
<h3>Second try: edge penalty &minus;0.5 + looser stand-still reward</h3>
<p>Same start (round-14 fine-tune), 1,000 iterations, edge penalty &minus;0.5 and the stand-still reward with looser scales (pelvis 0.3 m/s, leg joints 6 rad/s), no camera errors. The reward now fires: 0.13 per step against 0.57 for being at the goal (first try: 0.003 against 0.65).</p>
<table><tr><th>Policy</th><th>Score</th><th>Held-out</th><th>Clean</th><th>Stress</th><th>Slow</th><th>Taps</th></tr><tr><td>Round-14 fine-tune (start)</td><td>77.6</td><td>86 %</td><td>94 %</td><td>67 %</td><td>89 %</td><td>1.65</td></tr><tr><td>+ edge &minus;0.5</td><td>79.7</td><td>86 %</td><td>96 %</td><td>70 %</td><td>83 %</td><td>1.57</td></tr><tr><td>+ stand-still, first try (strict scales)</td><td>74.8</td><td>82 %</td><td>90 %</td><td>65 %</td><td>77 %</td><td>1.60</td></tr><tr><td><b>+ edge &minus;0.5 + stand-still, looser scales</b></td><td><b>80.4</b></td><td>85 %</td><td>92 %</td><td>77 %</td><td>90 %</td><td>1.57</td></tr></table>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_edge_still_topdown.mp4"></video><figcaption>Edge &minus;0.5 + looser stand-still, top-down, 0.5 m/s, up (left) and down (right). It arrives after 5.7 s and 5.3 s. Afterwards it no longer steps around the circle; it drifts slowly (about 4 cm/s) from the centre toward the edge of the goal circle and stays near it. Better than before, but not yet a clean stop.</figcaption></figure>
<ul>
<li><b>Result:</b> the best score so far, mainly from slow walking (90 %) and the stress cells (77 %). The clean cells dropped a little (92 % against 96 %).</li>
<li><b>Still open:</b> a full stop. The reward is paid anywhere inside the 0.4 m circle, so drifting to its edge costs nothing; paying more near the centre is a possible next step.</li>
</ul>
<h3>Third try: pay most at the goal centre</h3>
<p>As the second try, but the stand-still pay also falls off with distance from the goal centre (full pay within about 15 cm, about one eighth at the 0.4 m circle edge).</p>
<table><tr><th>Policy</th><th>Score</th><th>Held-out</th><th>Clean</th><th>Stress</th><th>Slow</th><th>Distance to goal centre, 7&ndash;16 s</th></tr>
<tr><td>Edge &minus;0.5 + loose stand-still</td><td>80.4</td><td>85 %</td><td>92 %</td><td>77 %</td><td>90 %</td><td>0.07 &rarr; 0.34&ndash;0.44 m</td></tr>
<tr><td>+ pay most at the centre</td><td>79.4</td><td>84 %</td><td>95 %</td><td>72 %</td><td>86 %</td><td>0.06 &rarr; 0.33&ndash;0.44 m</td></tr></table>
<ul>
<li><b>No change at the goal:</b> it still drifts slowly from the centre to the circle edge within about 4 s, exactly like the second try. The score difference is within run-to-run noise.</li>
<li><b>Likely reason:</b> after arriving the command is zero, and this policy never learned to stand fully still on a zero command (it also steps in place on flat ground). A small reward late in each episode is not enough to change that.</li>
<li><b>Practical fix for the robot:</b> stop the stair policy at the goal and hand over to the standing controller, instead of asking the stair policy to stand.</li>
</ul>
<h3>Which change breaks the combination?</h3>
<p>All runs: 1,000 fine-tune iterations from the round-14 fine-tune, same sealed test. "Camera errors" means training with height-map errors like a live head-camera map: 60&ndash;140 ms late, shifted by up to 2 cm, 10 % of cells missing, sometimes a blind strip up to 30 cm before the feet. The errors are only in training; the test is the same for every row.</p>
<table><tr><th>Camera errors</th><th>Edge penalty</th><th>Stand-still</th><th>Score</th><th>Clean</th><th>Stress</th><th>Slow 0.3 m/s</th><th>Blind strip, up</th></tr><tr><td>&ndash;</td><td>&ndash;</td><td>&ndash;</td><td>77.6</td><td>94 %</td><td>67 %</td><td>89 %</td><td>0 %</td></tr><tr><td>&ndash;</td><td>&minus;0.5</td><td>&ndash;</td><td>79.7</td><td>96 %</td><td>70 %</td><td>83 %</td><td>0 %</td></tr><tr><td>&ndash;</td><td>&minus;0.5</td><td>loose</td><td><b>80.4</b></td><td>92 %</td><td>77 %</td><td>90 %</td><td>0 %</td></tr><tr><td>yes</td><td>&ndash;</td><td>&ndash;</td><td>72.3</td><td>83 %</td><td>82 %</td><td>56 %</td><td>&ndash;</td></tr><tr><td>yes</td><td>&minus;0.5</td><td>&ndash;</td><td>62.1</td><td>67 %</td><td>79 %</td><td>20 %</td><td>59 %</td></tr><tr><td>yes</td><td>&minus;0.5</td><td>loose</td><td>51.9</td><td>47 %</td><td>64 %</td><td>27 %</td><td>53 %</td></tr><tr><td>yes</td><td>&minus;0.5, clear overhangs only (about 6 cm of toe or heel over the edge)</td><td>&ndash;</td><td>68.0</td><td>79 %</td><td>81 %</td><td>21 %</td><td>&ndash;</td></tr>
<tr><td>yes, then edge added (two stages)</td><td>&minus;0.5</td><td>&ndash;</td><td>60.5</td><td>67 %</td><td>72 %</td><td>5 %</td><td>58 %</td></tr>
<tr><td>yes</td><td>&minus;1.5</td><td>&ndash;</td><td>38.4</td><td>33 %</td><td>47 %</td><td>1 %</td><td>&ndash;</td></tr></table>
<ul>
<li><b>The conflict is camera errors plus the edge penalty.</b> Each alone is fine; together the robot gets cautious and stops climbing at slow speed (0.3 m/s up: 9 % reach the top). The stronger the edge penalty, the worse. The stand-still reward costs a further 10 points on top.</li>
<li><b>Two stages do not help:</b> starting from the camera-error policy that already climbs and only then switching the edge penalty on gives 60.5, the same as both at once (62.1). At a constant 0.3 m/s it stops at the top edge going down (1 % reach the bottom, against 50 % before the edge penalty). Likely reason: the penalty is computed on the true ground, but the policy sees a noisy map, so it cannot tell where the edge is and learns to avoid stepping near any edge at all.</li>
<li><b>Without camera errors</b> the edge penalty and the stand-still reward help: 80.4 is the best score so far.</li>
<li><b>Camera errors still matter for the real robot:</b> with them the robot copes with a blind strip before its feet (about 55&ndash;60 % instead of 0 %), which is what the head camera cannot see. A likely fix: a camera-error run with a slower ramp-up of the edge penalty, or with the edge penalty switched on only after the robot already climbs well.</li>
</ul>
<h3>Next: a policy that sees the depth image</h3>
<p><b>Why.</b> All policies so far read a height map: ground heights around the feet. On the real robot that map has to be built from the head depth camera (D435i) through odometry, frame registration and a map, and every step adds lag, shift or gaps. When we train with those errors, the edge penalty makes the robot refuse to step: at a constant 0.3 m/s it stands at the first step, or at the top edge going down, for the whole run (see the table above). A policy that reads the camera's depth image directly skips that chain and learns for itself where the edge is.</p>
<p><b>Method.</b> SuperVisualMimic (<a href="https://supervisualmimic.github.io/">project page</a>, open code under Apache-2.0): a G1 policy that sees an 87 &times; 58 depth image at 50 Hz, the D435i's depth field of view in degrees. In training, a depth group and a motion-tracker group share one motor decoder, and the depth part also practises in a learned world model. The authors report 82 % on 99 unseen parkour courses in simulation, after a few GPU hours. They do not yet report real-robot results or stairs.</p>
<p><b>Real-robot evidence: Hiking in the Wild.</b> The G1 stair paper with the highest numbers on our paper pages (stairs up 100 %, down 99.95 % in simulation) also uses a head depth camera, not a height map. Its policy sees a small 32 &times; 18 depth image and the last 8 frames, and is trained with the errors a real depth camera makes: one frame delay, noise, holes and blur. On a real G1 it climbed stairs 10 of 10 times up and 10 of 10 down. This is the strongest evidence that a depth-image policy works on stairs on our robot type, and its small image, frame stack and noise list are what we copy into our training.</p>
<table><tr><th>Step</th><th>What</th><th>Status</th></tr><tr><td>1</td><td>Install the code and the motion clips on our training GPU (32 GB)</td><td>done</td></tr><tr><td>2</td><td>Clip set for stairs: walking plus stepping up onto a 35 cm box and back down (711 clips); the set has no stair clips</td><td>done</td></tr><tr><td>3</td><td>Short test run (3 iterations, 64 robots)</td><td>passed</td></tr><tr><td>4</td><td>Training: their real-robot recipe (pushes, varied motor strength, random action delay), our head-camera pose, 4,096 robots (about 26 GB), 30,000 iterations at about 3.5 s each, a checkpoint every 2,500</td><td>running (about 13 h)</td></tr><tr><td>5</td><td>Check in plain MuJoCo: our head-camera position and angle, D435i-like noise (holes, noisy edges, nothing closer than about 28 cm), low 5&ndash;10 cm steps and our 17.9 cm stair</td><td>next</td></tr><tr><td>6</td><td>Robot program: real D435i depth into the policy at 50 Hz, a small adapter from our speed command to their direction command (stand, walk, turn), the same safety checks as now</td><td>next</td></tr><tr><td>7</td><td>On the robot, standing in the gantry: real depth in, the policy's outputs watched, no motion from it</td><td>Thursday, if time allows</td></tr><tr><td>8</td><td>Record D435i depth while walking up to the step, as real noise for the next training</td><td>Thursday</td></tr></table>
<p><b>Camera pose fixed (16 Dec).</b> The code's default camera sits at the chest, tilted 27&deg; down (the camera of another paper's robot). Our G1 has the factory D435i in the head: 5.8 cm forward and 43.0 cm above the torso link, tilted 47.6&deg; down (from the manufacturer's robot model; Hiking in the Wild uses the same mount, 48&deg;). A policy trained with the wrong pose would see a different picture than our robot, so the first run was stopped after two minutes and restarted with our pose.</p>
<p><b>What the papers teach for the next training</b> (from Hiking in the Wild, its public code, and five other depth-camera robot papers):</p>
<table><tr><th>Lesson</th><th>Evidence</th><th>In our training now?</th></tr><tr><td>A &quot;don&#39;t wait&quot; penalty when the robot is slower than 0.15 m/s although told to walk faster than 0.3 m/s; goal-based commands</td><td>Hiking in the Wild: with plain speed commands the robot refused to climb or turned around</td><td>no; the clips drive the command. A candidate for the height-map policy too, whose edge penalty makes it stand still</td></tr><tr><td>A strong edge penalty checked with many points under each foot</td><td>Hiking in the Wild: weight &minus;4 with 100 points per foot; real stairs down 10/10 with it, 6/10 without</td><td>no; motion tracking sets the foot placement</td></tr><tr><td>Memory of the last frames for the blind strip under the feet</td><td>Hiking in the Wild: 8 frames over 0.7 s; another G1 depth paper: memory raised success from 52 % to 98 %</td><td>no; one image plus 10 steps of body history</td></tr><tr><td>Mild, realistic camera noise</td><td>Hiking in the Wild's public setup only blurs, clips to 2.5 m and delays up to one frame</td><td>yes: pixel noise 3 cm, offset 3 cm, holes, noisy edges, mount shifted &plusmn;2.5 cm and tilted &plusmn;2.5&ndash;3&deg;, 60&ndash;80 ms delay</td></tr><tr><td>A motion prior from recorded motions</td><td>Hiking in the Wild: without it, stairs up 0 % in simulation</td><td>yes: the method tracks recorded clips</td></tr><tr><td>Real image cleanup like in training</td><td>fill holes closer than 0.2 m, blur 3 &times; 3, clip, shrink to the training size</td><td>in the robot program (step 6)</td></tr><tr><td>Teacher-student training</td><td>most papers; without it success collapses (0 % vs 86 %, 5 % vs 100 %)</td><td>similar: a tracker and the depth policy share one motor part</td></tr></table>
<p><b>Isaac Lab next.</b> Hiking in the Wild trains in Isaac Lab, whose public code we could run after the MuJoCo run. Our container has Isaac Lab 2.3.2, their code needs version 3; first a check without GPU training whether it runs, then a stair training once the GPU is free. Their code licence is non-commercial, which fits research use.</p>
<ul>
<li><b>Thursday's main test stays with the height-map policy.</b> It has a tested runner, a runbook and 21 closed-loop simulation runs with 0 falls. The depth policy has none of that yet.</li>
<li><b>The errors do not disappear, they change form.</b> Real depth has holes on shiny or dark surfaces and noisy edges; simulated depth is clean. Training has to add that noise, and real recordings show how much.</li>
<li><b>Open risks:</b> the training steps are 35 cm, the test step only 5&ndash;10 cm; whether one policy handles both is checked in step 5.</li>
</ul>
<h3>How do we compare with the papers' 96&ndash;100 %?</h3>
<p>The G1 stair papers on the paper pages report very high success in simulation: Hiking in the Wild up 100 % and down 99.95 %, GuideWalk 96.8 % up and 98.5 % down, Gallant 96.2 % up and 97.9 % down, a generator plus tracker 98.6 % on 25 cm steps. Their success is in essence "reached the goal and did not fall". Our test records exactly that number for every cell, next to our strict rule, so we can apply their rule to our runs (256 robots per cell). Policy: the round-14 fine-tune with a weak edge penalty (&minus;0.5), the best so far (score 79.7).</p>
<figure><img src="img/paper_rule_vs_strict.png" style="width:100%;max-width:860px" alt="Blue: the papers' rule (reached the goal, did not fall). Orange: our strict rule. Above the dashed line the clean stairs, below it the stress cells."><figcaption>Blue: the papers' rule (reached the goal, did not fall). Orange: our strict rule. Above the dashed line the clean stairs, below it the stress cells.</figcaption></figure>
<figure><img src="img/policy_scores.png" style="width:100%;max-width:860px" alt="Score of every policy on the same sealed test. All rows except the from-scratch one start from the same base policy; 1k and 2k are the fine-tune iterations."><figcaption>Score of every policy on the same sealed test. All rows except the from-scratch one start from the same base policy; 1k and 2k are the fine-tune iterations.</figcaption></figure>
<table><tr><th>Our test cell</th><th>Papers' rule (reached, no fall)</th><th>Our strict rule</th></tr><tr><td>10 cm up / down, goal</td><td>99.6 % / 100 %</td><td>99.6 % / 100 %</td></tr><tr><td>17.9 cm up / down, goal</td><td>100 % / 100 %</td><td>98.8 % / 100 %</td></tr><tr><td>22 cm up / down, goal</td><td>100 % / 100 %</td><td>99.6 % / 100 %</td></tr><tr><td>21 cm solid stair up / down (held out)</td><td>100 % / 100 %</td><td>98 % / 100 %</td></tr><tr><td>22 cm solid stair up / down (held out)</td><td>99.2 % / 100 %</td><td>97 % / 99 %</td></tr></table>
<p>On clean stairs we are at the papers' level. Our overall numbers are lower for two reasons. First, the strict rule also fails a run when a knee or arm touches the stair, the torso leans more than 20&deg; or the robot does not face forward (17.9 cm down at a constant 0.5 m/s: 99.6 % by the papers' rule, 93 % strict). Second, our score includes stress cells that the papers mostly do not run. These are the real gaps:</p>
<table><tr><th>Hard cell</th><th>Papers' rule</th><th>Strict</th></tr><tr><td>Open-plate stair model, up / down</td><td>75 % / 87 %</td><td>62 % / 78 %</td></tr><tr><td>Map blind in the 30 cm before the feet, up</td><td>22 %</td><td>0 %</td></tr><tr><td>30 % of map cells dropped, up</td><td>92 %</td><td>56 %</td></tr><tr><td>Constant 0.3 m/s, up / down</td><td>97 % / 98 %</td><td>82 % / 84 %</td></tr><tr><td>22 cm, map 0.1 s late, up</td><td>98 %</td><td>41 % (mostly knee touches)</td></tr></table>
<ul>
<li><b>What this means:</b> pushing the clean-stair number further does not help; it is already at 100 %. The work left is in the stress cells, which are also what the real robot will meet.</li>
<li><b>Blind strip before the feet:</b> this is what the head camera cannot see (about 25 cm before the toes). The camera map fills it from memory, which worked in simulation; training with a blind strip would also make the policy itself tougher.</li>
<li><b>Next:</b> combine the camera-error training (stress 67 &rarr; 82 %), the weak edge penalty and a stand-still reward at the goal in one fine-tune.</li>
</ul>
<h3>Does it go to the goal? Top-down view</h3>
<p>A fixed camera from above, same 17.9 cm stair, round-14 fine-tune (seed 2). Yellow circle: the goal and its 0.4 m arrival radius. Pink: the pelvis path. White square: the start.</p>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_topdown_goal.mp4"></video><figcaption>Normal goal speed (0.5 m/s), up (left) and down (right). Top row: goal straight ahead; bottom row: goal up to 30&deg; to the side. It walks almost straight and arrives after 5.2&ndash;6.2 s in all four. After arriving it does not stand still: on top of the stair it keeps stepping inside the goal circle and drifts toward the next edge.</figcaption></figure>
<ul>
<li><b>Why it keeps moving:</b> the reward pays for being inside the goal circle, not for standing still there, so stepping in place earns the same. A fine-tune with an extra reward for standing still at the goal (pelvis and leg joints nearly still) is running.</li>
</ul>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_topdown_planner.mp4"></video><figcaption>0.3 m/s forward plus a turn command toward the goal, as a path planner sends it, up (left) and down (right). It walks straight to the goal and arrives after about 7.5 s. The forward command never stops, so it then walks on past the goal. (A first version of this clip had no turn command at all: the robot then simply kept the heading it started with, about 60&deg; off, and walked away from the goal. That is expected without steering; the real robot always gets turn commands from the planner.)</figcaption></figure>
<h3>2,000-iteration fine-tune on video</h3>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_1k_vs_2k_slow_up.mp4"></video><figcaption>17.9 cm stair up at a constant 0.3 m/s. Left: 1,000-iteration fine-tune (seed 2). Right: 2,000-iteration fine-tune (seed 2). Both climb the whole flight with the arms at the sides.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft_1k_vs_2k_slow_down.mp4"></video><figcaption>The same stair down at 0.3 m/s. Both reach the bottom within the 16 s clip.</figcaption></figure>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/R14ft2k_normal_up_down.mp4"></video><figcaption>The 2,000-iteration fine-tune at the normal goal speed (0.5 m/s): up (left) and down (right).</figcaption></figure>
{_robot_section()}'''

def _robot_section():
    return '''<h2 id="robot">Toward the real robot</h2>
<p>15 December. Getting the best policy (round-14 fine-tune, seed 2) ready for a first test on the real G1, in a gantry, on a low 5&ndash;10 cm step. Everything below is simulation.</p>
<ul>
<li><b>Export.</b> The policy runs without the training framework (plain numpy). Its inputs and outputs match the training setup to about one millionth, and it runs in plain MuJoCo, the simulator the robot program is tested in.</li>
<li><b>In plain MuJoCo</b> with a perfect height map it climbs a single 5, 8 and 10 cm step 5 of 5 up and down, and a 2-step 10 cm stair 10 of 10 steps, with no falls and both feet off the ground at most 1.4 % of the time.</li>
<li><b>What the real robot must provide.</b> The policy reads its own forward speed; with that input set to zero it runs away and falls every time, an estimate from leg motion is enough. The height map must be within about &plusmn;3 cm in height (5 cm too low: falls; 5 cm too high: fails to climb); position errors up to 10 cm, 130 ms delay and 15 map updates per second are fine.</li>
<li><b>Height map from the head camera.</b> The map is built live from the head depth camera, remembered while walking, and lined up with each new frame. In simulation, with camera noise, missing pixels, 60&ndash;130 ms delay and a 1.4&deg; mount error, the policy walked on its own camera map in 21 runs (5, 8, 10 cm steps and the 2-step stair) with no falls; height error 0.1 cm on average, 95 % within 2.6 cm. The camera cannot see the 25 cm in front of the toes, so the robot has to start about 1 m before the step.</li>
<li><b>Open problem: stepping down onto an edge.</b> Going down, the foot often lands with part of the sole hanging over the box edge (5&ndash;9 cm over on the 5 and 8 cm steps and the 2-step stair; clean on the 10 cm step). It does not fall in simulation, but on a real box this can slip. A fine-tune with a penalty for landing over an edge, together with camera-like map errors, is running.</li>
</ul>
<figure><video controls preload="metadata" style="width:100%;border-radius:6px" src="img/sim2sim_camera_steps.mp4"></video><figcaption>The round-14 fine-tune in plain MuJoCo, walking at 0.3 m/s on the height map from its simulated head camera: a single 5, 8 and 10 cm step, then a 2-step 10 cm stair, up and down. Watch the step down: the feet often land half on the edge.</figcaption></figure>'''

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
<li><b>Check on 15 December:</b> the round-14 recipe, used the way the loop used it (the base policy fine-tuned for 1,000 iterations), holds up on two fresh seeds: score {_chk("FT_R14", "score")} against {_chk("FT_R0", "score")} for the same fine-tune with the base recipe. The gain is slow stairs; held-out and clean stairs stay at the base policy's level. Trained from scratch for 4,000 iterations, both the final and the round-14 recipe lose clean stairs, but those runs are still improving at the end. See <a href="#check">Check after the loop</a>.</li>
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
{_check_section()}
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
