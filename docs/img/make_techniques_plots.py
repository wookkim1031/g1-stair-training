"""Charts for techniques.html. Run inside docs/img:  python3 make_techniques_plots.py
Numbers in the stress and results charts are copied from the log page; the schedule and range charts are illustrations."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, ORANGE, GREEN, PURPLE, GREY, INK, MUT = "#257de0", "#f47230", "#00a37f", "#7a52c7", "#b9bec7", "#1c1e21", "#5c6370"
plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUT,
                     "axes.labelcolor": INK, "xtick.color": MUT, "ytick.color": MUT, "axes.titlesize": 14,
                     "axes.titleweight": "bold", "axes.titlelocation": "left", "font.family": "DejaVu Sans",
                     "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.facecolor": "white"})


def grid(ax, axis="y"):
    ax.grid(axis=axis, color="#e3e5e9", lw=1); ax.set_axisbelow(True)


# 1 ---- bell-shaped reward kernels
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
x = np.linspace(-1.2, 1.2, 400)
for s, c, ls, lab in ((0.15, ORANGE, "-", "σ = 0.15  (hip roll: tight)"), (0.4, GREEN, "--", "σ = 0.4  (ankle pitch)"), (0.7, BLUE, "-", "σ = 0.7  (knee: loose)")):
    ax[0].plot(x, np.exp(-(x / s) ** 2), color=c, lw=2.5, ls=ls, label=lab)
ax[0].set_title("New pose reward: one joint"); ax[0].set_xlabel("joint angle minus normal angle (rad)"); ax[0].set_ylabel("reward for this joint")
ax[0].legend(frameon=False, fontsize=11, loc="upper left", bbox_to_anchor=(0.0, -0.22), ncol=1); grid(ax[0])
ax[0].set_ylim(0, 1.05)
e = np.linspace(0, 0.5, 400)
ax[1].plot(e, np.exp(-(e / 0.05) ** 2), color=ORANGE, lw=2.5, label="stock pose term, σ = 0.05 (standing)")
ax[1].plot(e, np.exp(-(e / 0.7) ** 2), color=BLUE, lw=2.5, label="new term, knee, σ = 0.7")
ax[1].plot([0.1], [np.exp(-4)], "o", ms=9, color=ORANGE, mec="white", mew=2, zorder=5)
ax[1].annotate("0.1 rad off (about 6°):\nstock term pays 0.02", (0.1, np.exp(-4)), (0.17, 0.25), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=MUT))
ax[1].set_title("Why the stock pose term was dead"); ax[1].set_xlabel("joint error (rad), same for all joints"); ax[1].set_ylim(0, 1.05)
ax[1].legend(frameon=False, fontsize=11, loc="upper left", bbox_to_anchor=(0.0, -0.22)); grid(ax[1])
fig.tight_layout(); fig.savefig("tech_kernels.png"); plt.close(fig)

# 2 ---- stand tall (one-sided)
fig, ax = plt.subplots(figsize=(8, 3.9))
h = np.linspace(0.3, 0.9, 400)
ax.plot(h, np.exp(-(np.clip(0.73 - h, 0, None) / 0.10) ** 2), color=BLUE, lw=2.8)
for hv, t, dy in ((0.40, "deep crouch of run F4\n0.40 m", 0.16), (0.68, "normal height on stairs\nabout 0.68 m", -0.42), (0.73, "H = 0.73 m\nflat walking", 0.0)):
    v = float(np.exp(-(max(0.73 - hv, 0) / 0.10) ** 2))
    ax.plot([hv], [v], "o", ms=9, color=ORANGE, mec="white", mew=2, zorder=5)
ax.annotate("deep crouch of run F4: 0.40 m", (0.40, 0.0), (0.31, 0.30), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=MUT))
ax.annotate("normal on stairs: about 0.68 m", (0.68, 0.78), (0.37, 0.72), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=MUT))
ax.annotate("H = 0.73 m: flat walking.\nTaller is never punished.", (0.73, 1.0), (0.75, 0.62), color=INK, fontsize=11.5, arrowprops=dict(arrowstyle="-", color=MUT))
ax.set_title("Stand-tall reward: full pay at 0.73 m or higher"); ax.set_xlabel("h = pelvis height above the standing feet (m)"); ax.set_ylabel("reward")
ax.set_ylim(-0.03, 1.1); grid(ax)
fig.tight_layout(); fig.savefig("tech_stand_tall.png"); plt.close(fig)

# 3 ---- stress table
rows = [("Reference, nothing changed", 95, 86), ("Motor command 20 ms late", 49, 47), ("Motor command 40 ms late", 0, 1),
        ("Height grid 100 ms old", 41, 57), ("No view of 30 cm in front of feet", 0, 57), ("30 % of grid cells missing", 32, 35),
        ("Body speed input set to zero", 0, 0), ("Stage stair model (2 steps)", 66, 40), ("Long stair model (narrow)", 0, 4),
        ("Long stair made wide", 92, 48)]
fig, ax = plt.subplots(figsize=(9, 7.4))
y = np.arange(len(rows))[::-1] * 1.0
bh = 0.36
for i, (lab, u, d) in enumerate(rows):
    ax.barh(y[i] + bh / 2 + 0.02, u, bh, color=BLUE, label="up" if i == 0 else None)
    ax.barh(y[i] - bh / 2 - 0.02, d, bh, color=ORANGE, label="down" if i == 0 else None)
    for v, yy in ((u, y[i] + bh / 2 + 0.02), (d, y[i] - bh / 2 - 0.02)):
        txt = f"{v} %" if lab != "Body speed input set to zero" else "all fall"
        ax.text(v + 1.5, yy, txt, va="center", fontsize=11.5, color=INK)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows], color=INK); ax.set_xlim(0, 108); ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xlabel("strict pass rate (%), 17.9 cm stairs unless a stair model is named")
ax.set_title("Stress test of reference policy V: one change at a time", pad=28)
ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-0.01, 1.0), fontsize=12, handlelength=1.2)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0); grid(ax, "x")
fig.tight_layout(); fig.savefig("tech_stress.png"); plt.close(fig)

# 4 ---- results by run
runs = [("V, seed 1", 96, 85), ("V, seed 2", 98, 66), ("V, seed 3", 99, 74), ("X2: real stair\nshapes added", 100, 73),
        ("X1: fewer robot\nerrors at once", 84, 75), ("X3: all robot\nerrors at once", 6, 43)]
fig, ax = plt.subplots(figsize=(9.5, 4.6))
xx = np.arange(len(runs)); bw = 0.36
for i, (lab, u, d) in enumerate(runs):
    ax.bar(xx[i] - bw / 2 - 0.015, u, bw, color=BLUE, label="up 17.9 cm" if i == 0 else None)
    ax.bar(xx[i] + bw / 2 + 0.015, d, bw, color=ORANGE, label="down 17.9 cm" if i == 0 else None)
    ax.text(xx[i] - bw / 2 - 0.015, u + 1.5, str(u), ha="center", fontsize=11.5, color=INK)
    ax.text(xx[i] + bw / 2 + 0.015, d + 1.5, str(d), ha="center", fontsize=11.5, color=INK)
ax.set_xticks(xx); ax.set_xticklabels([r[0] for r in runs], color=INK, fontsize=11); ax.set_ylim(0, 112); ax.set_yticks([0, 25, 50, 75, 100])
ax.set_ylabel("strict pass rate (%)"); ax.set_title("Strict pass rate by run", pad=28)
ax.legend(frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-0.01, 1.0), fontsize=12, handlelength=1.2); grid(ax)
fig.tight_layout(); fig.savefig("tech_runs.png"); plt.close(fig)

# 5 ---- schedules (illustration)
rng = np.random.default_rng(3)
it = np.arange(0, 6001)
ramp = np.clip((it - 1000) / 3000, 0, 1)
gate = np.zeros_like(ramp); g = 0.0
f = np.where(it < 1000, 0.9, 0.9)   # made-up flat success: dips when errors grow too fast
succ = np.zeros_like(ramp)
for k in range(1, len(it)):
    s_prev = gate[k - 1]
    # made-up response: success falls when the errors grew quickly in the last 300 iterations
    growth = s_prev - gate[max(k - 300, 0)]
    succ[k] = 0.93 - 1.1 * growth - 0.1 * (1500 < it[k] < 2100) - 0.14 * (3300 < it[k] < 3900)
    g += 0.004 if succ[k] >= 0.85 else (-0.004 if succ[k] < 0.75 else 0.0)
    g = min(max(g, 0.0), ramp[k]); gate[k] = g
def adr(up_every, stalls):
    out = np.zeros_like(ramp); p = 0.0
    for k in range(1000, len(it)):
        if (k - 1000) % up_every == 0 and not any(a < k < b for a, b in stalls):
            p = min(1.0, p + 0.05)
        for a, b in stalls:
            if k == (a + b) // 2:
                p = max(0.0, p - 0.05)
        out[k] = p
    return out
fig, ax = plt.subplots(figsize=(9.5, 5))
a1 = adr(150, [(2500, 3400)]); a2 = adr(420, [(4200, 5200)])
ax.plot(it, np.ones_like(ramp), color=ORANGE, lw=2.6, label="all at once (runs X3, X4)")
ax.plot(it, ramp, color=BLUE, lw=2.6, label="linear ramp")
ax.plot(it, gate, color=GREEN, lw=2.6, ls="--", label="success gate: waits when flat-ground success drops")
ax.plot(it, a1, color=PURPLE, lw=2, drawstyle="steps-post", label="ADR, an easy error: widens quickly")
ax.plot(it, a2, color=PURPLE, lw=2, ls=":", drawstyle="steps-post", label="ADR, a hard error: widens slowly, steps back")
ax.text(60, 1.035, "all at once: full strength from the first step", color=INK, fontsize=11.5)
ax.legend(frameon=False, fontsize=11.5, loc="upper left", bbox_to_anchor=(0.0, -0.17), ncol=1)
ax.set_xlabel("training iteration"); ax.set_ylabel("error strength\n(0 = none, 1 = full)")
ax.set_title("Four ways to switch the robot errors on", pad=12); ax.set_ylim(-0.03, 1.12); ax.set_xlim(0, 6000); grid(ax)
ax.text(1.0, -0.2, "Illustration, not measured data", transform=ax.transAxes, ha="right", color=MUT, fontsize=11, style="italic")
fig.tight_layout(); fig.savefig("tech_schedules.png"); plt.close(fig)

# 6 ---- ADR ranges (illustration)
errs = [("Motor command delay", "40 ms", 0.60), ("Age of the height grid", "100 ms", 0.45), ("Missing grid cells", "30 %", 0.80),
        ("Blind strip in front of feet", "0.3 m", 0.15), ("Grid placement error", "2 cm, 2°, 1 cm", 1.00)]
fig, ax = plt.subplots(figsize=(9, 4.3))
yy = np.arange(len(errs))[::-1]
for i, (lab, full, phi) in enumerate(errs):
    ax.barh(yy[i], 1.0, 0.5, color="#e6e8ec")
    ax.barh(yy[i], phi, 0.5, color=BLUE)
    ax.plot([phi], [yy[i]], "D", color=ORANGE, ms=9, mec="white", mew=1.5, zorder=5)
    ax.text(1.02, yy[i], "full: " + full, va="center", fontsize=11.5, color=INK)
    ax.text(max(phi - 0.02, 0.02) if phi > 0.3 else phi + 0.035, yy[i], f"φ = {phi:.2f}", va="center", ha="right" if phi > 0.3 else "left",
            fontsize=11.5, color="white" if phi > 0.3 else INK)
ax.set_yticks(yy); ax.set_yticklabels([e[0] for e in errs], color=INK); ax.set_xlim(0, 1.32); ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
ax.set_xlabel("φ = share of the full error that training uses now")
ax.set_title("ADR keeps one range per error", pad=30)
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
ax.legend(handles=[Patch(color=BLUE, label="normal robots draw from 0 to φ"), Line2D([], [], marker="D", color="w", mfc=ORANGE, ms=9, label="edge testers sit exactly at φ")],
          frameon=False, ncol=2, loc="lower left", bbox_to_anchor=(-0.01, 0.99), fontsize=11.5)
ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
ax.text(1.0, -0.3, "Illustration, not measured data", transform=ax.transAxes, ha="right", color=MUT, fontsize=11, style="italic")
fig.tight_layout(); fig.savefig("tech_adr_ranges.png"); plt.close(fig)
print("ok")
